import asyncio
import csv
import os
import time
import tkinter as tk
from datetime import datetime, timezone
from pathlib import Path
from tkinter import ttk

from pad_link import PadLink
from temperature import (
    HYSTERESIS_C, HIGH_THRESHOLD_C, LOW_THRESHOLD_C, SENSOR_STALE_SECONDS,
    next_speed, temperature_sensors,
)

LOG_PATH = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "VortexPad" / "fan-log.csv"
REFRESH_SECONDS = 3


class VortexApp:
    def __init__(self, root, loop):
        self.root = root
        self.loop = loop
        self.wake = asyncio.Event()
        self.link_task = None
        self.discovery_task = None
        self.connected = False
        self.closing = False
        self.automatic = False
        self.manual_duty = 0
        self.low_duty = 60
        self.speed = "Off"
        self.sensor_id = ""
        self.sensors = {}
        self.sample = None
        self.checked_log = False

        self.connection_text = tk.StringVar(value="Disconnected")
        self.applied_text = tk.StringVar(value="—")
        self.mode_text = tk.StringVar(value="Manual · Off")
        self.low_text = tk.StringVar(value=str(self.low_duty))
        self.sensor_text = tk.StringVar()
        self.temperature_text = tk.StringVar(value="Choose a CPU or GPU sensor to enable automatic mode.")
        self.log_text = tk.StringVar(value="CSV log · %LOCALAPPDATA%\\VortexPad\\fan-log.csv")

        self.build_window()
        self.sensor_task = loop.create_task(self.sample_sensor())
        root.protocol("WM_DELETE_WINDOW", self.shutdown)
        root.after(20, self.pump)

    def build_window(self):
        root = self.root
        root.title("Vortex Pad")
        root.resizable(False, False)
        root.configure(background="#eff4f8")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("Page.TFrame", background="#eff4f8")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Page.TLabel", background="#eff4f8", foreground="#284359",
                        font=("Segoe UI", 10))
        style.configure("Title.TLabel", background="#eff4f8", foreground="#142f45",
                        font=("Segoe UI Semibold", 24))
        style.configure("Card.TLabel", background="#ffffff", foreground="#284359",
                        font=("Segoe UI", 10))
        style.configure("Section.TLabel", background="#ffffff", foreground="#142f45",
                        font=("Segoe UI Semibold", 13))
        style.configure("Duty.TLabel", background="#ffffff", foreground="#126375",
                        font=("Segoe UI Semibold", 30))
        style.configure("TButton", padding=(12, 6))
        style.configure("Primary.TButton", background="#126375", foreground="#ffffff")
        style.map("Primary.TButton", background=[("active", "#194b5c"), ("disabled", "#627685")])

        page = ttk.Frame(root, style="Page.TFrame", padding=24)
        page.grid(sticky="nsew")
        page.columnconfigure(0, weight=1)
        ttk.Label(page, text="Vortex Pad", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        self.connect_button = ttk.Button(
            page, text="Connect", style="Primary.TButton", command=self.toggle_connection
        )
        self.connect_button.grid(row=0, column=1, sticky="e")
        ttk.Label(page, textvariable=self.connection_text, style="Page.TLabel", wraplength=450).grid(
            row=1, column=0, columnspan=2, pady=(3, 15), sticky="w"
        )

        controls = ttk.Frame(page, style="Card.TFrame", padding=17)
        controls.grid(row=2, column=0, columnspan=2, sticky="ew")
        ttk.Label(controls, text="Applied duty", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(controls, textvariable=self.applied_text, style="Duty.TLabel").grid(
            row=1, column=0, columnspan=3, sticky="w"
        )
        ttk.Label(controls, textvariable=self.mode_text, style="Card.TLabel").grid(
            row=1, column=3, columnspan=2, sticky="e"
        )
        self.manual_buttons = []
        for index, speed in enumerate(("Off", "Low", "High")):
            button = ttk.Button(controls, text=speed, command=lambda name=speed: self.manual(name))
            button.grid(row=2, column=index, padx=(0, 8), pady=(4, 0), sticky="ew")
            self.manual_buttons.append(button)
        ttk.Label(controls, text="Low duty (%)", style="Card.TLabel").grid(
            row=2, column=3, sticky="e", padx=(16, 8)
        )
        self.low_entry = ttk.Entry(controls, width=5, textvariable=self.low_text)
        self.low_entry.grid(row=2, column=4, sticky="e")

        auto = ttk.Frame(page, style="Card.TFrame", padding=17)
        auto.grid(row=3, column=0, columnspan=2, pady=(12, 12), sticky="ew")
        auto.columnconfigure(0, weight=1)
        ttk.Label(auto, text="Temperature control", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.auto_button = ttk.Button(auto, text="Start auto", command=self.enable_auto)
        self.auto_button.grid(row=0, column=1, sticky="e")
        self.sensor_box = ttk.Combobox(auto, state="readonly", textvariable=self.sensor_text, width=42)
        self.sensor_box.grid(row=1, column=0, pady=(9, 5), padx=(0, 10), sticky="ew")
        self.sensor_box.bind("<<ComboboxSelected>>", self.select_sensor)
        self.scan_button = ttk.Button(auto, text="Find sensors", command=self.find_sensors)
        self.scan_button.grid(row=1, column=1, sticky="e")
        ttk.Label(auto, textvariable=self.temperature_text, style="Card.TLabel", wraplength=395).grid(
            row=2, column=0, columnspan=2, sticky="w"
        )
        ttk.Label(
            auto, text=f"Low at {LOW_THRESHOLD_C} °C · High at {HIGH_THRESHOLD_C} °C · "
            f"{HYSTERESIS_C} °C hysteresis", style="Card.TLabel"
        ).grid(row=3, column=0, columnspan=2, pady=(6, 0), sticky="w")
        ttk.Label(page, textvariable=self.log_text, style="Page.TLabel").grid(row=4, column=0, sticky="w")
        self.update_controls()

    def update_controls(self):
        manual_state = "normal" if self.connected else "disabled"
        for button in self.manual_buttons:
            button.configure(state=manual_state)
        auto_ready = self.connected and self.sensor_id and not self.automatic
        self.auto_button.configure(state="normal" if auto_ready else "disabled")

    def pump(self):
        self.loop.call_soon(self.loop.stop)
        self.loop.run_forever()
        if self.root.winfo_exists():
            self.root.after(20, self.pump)

    def toggle_connection(self):
        if self.link_task:
            self.connect_button.configure(state="disabled")
            self.link_task.cancel()
            return
        self.connect_button.configure(text="Cancel")
        self.connection_text.set("Looking for Vortex Pad…")
        self.link_task = self.loop.create_task(self.session())

    async def session(self):
        link = PadLink(self.wake)
        status = "Disconnected"
        self.automatic = False
        self.manual_duty = 0
        self.mode_text.set("Manual · Off")
        try:
            await link.connect()
            await link.apply(0)
            self.applied_text.set("0%")
            self.connected = True
            self.connect_button.configure(text="Disconnect")
            self.connection_text.set("Connected · Vortex Pad")
            self.update_controls()

            while not link.lost:
                self.wake.clear()
                duty = self.desired_duty()
                applied = await link.apply(duty)
                self.applied_text.set(f"{applied}%")
                self.log("applied", duty, applied)
                try:
                    await asyncio.wait_for(self.wake.wait(), timeout=REFRESH_SECONDS)
                except TimeoutError:
                    pass
            status = "Bluetooth disconnected."
        except asyncio.CancelledError:
            status = "Disconnected"
        except TimeoutError:
            status = "Bluetooth timed out. Reconnect to retry."
        except Exception as error:
            status = str(error) or type(error).__name__
        finally:
            self.connected = False
            self.applied_text.set("—")
            self.connection_text.set(status)
            self.log("disconnected")
            self.automatic = False
            self.mode_text.set("Manual · Off")
            self.update_controls()
            try:
                await link.close()
            except Exception:
                pass
            self.link_task = None
            self.connect_button.configure(text="Connect", state="normal")

    def checked_low(self):
        value = self.low_text.get().strip()
        if value.isascii() and value.isdecimal() and len(value) <= 2 and 1 <= int(value) <= 99:
            self.low_duty = int(value)
            self.connection_text.set("Connected · Vortex Pad")
            return True
        self.connection_text.set("Enter a Low duty from 1 to 99.")
        self.low_entry.focus_set()
        return False

    def manual(self, speed):
        if speed == "Low" and not self.checked_low():
            return
        self.automatic = False
        self.manual_duty = {"Off": 0, "Low": self.low_duty, "High": 100}[speed]
        self.mode_text.set(f"Manual · {speed}")
        self.update_controls()
        self.wake.set()

    def enable_auto(self):
        if not self.checked_low():
            return
        self.automatic = True
        self.speed = "Off"
        self.update_controls()
        self.wake.set()

    def current_temperature(self):
        if self.sample and time.monotonic() - self.sample[0] < SENSOR_STALE_SECONDS:
            return self.sample[1]
        return None

    def desired_duty(self):
        if not self.automatic:
            return self.manual_duty
        temperature = self.current_temperature()
        if temperature is None:
            self.mode_text.set("Auto · sensor stale · High")
            return 100
        self.speed = next_speed(temperature, self.speed)
        self.mode_text.set(f"Auto · {self.speed}")
        return {"Off": 0, "Low": self.low_duty, "High": 100}[self.speed]

    def find_sensors(self):
        self.scan_button.configure(state="disabled")
        self.discovery_task = self.loop.create_task(self.discover())

    async def discover(self):
        selected = self.sensor_id
        try:
            readings = await asyncio.to_thread(temperature_sensors)
            self.sensors = {
                f"{label} · {identifier}": identifier
                for identifier, (label, _) in sorted(readings.items())
            }
            self.sensor_box.configure(values=list(self.sensors))
            display = next((name for name, value in self.sensors.items() if value == selected), "")
            if not display and not self.automatic:
                display = next(iter(self.sensors), "")
            if display:
                self.sensor_text.set(display)
                self.select_sensor()
            elif not self.automatic:
                self.sensor_text.set("")
                self.select_sensor()
                self.temperature_text.set("No CPU or GPU temperature sensors found.")
            else:
                self.temperature_text.set("Selected sensor unavailable.")
        except (OSError, ValueError):
            self.temperature_text.set("Libre Hardware Monitor is unavailable on port 8085.")
        finally:
            self.scan_button.configure(state="normal")

    def select_sensor(self, _event=None):
        selected = self.sensors.get(self.sensor_text.get(), "")
        if selected != self.sensor_id:
            self.sensor_id = selected
            self.sample = None
            self.speed = "Off"
            self.temperature_text.set("Waiting for a reading…" if selected else "Choose a sensor.")
            self.wake.set()
        self.update_controls()

    async def sample_sensor(self):
        while True:
            sensor = self.sensor_id
            if sensor:
                try:
                    readings = await asyncio.to_thread(temperature_sensors)
                    if sensor == self.sensor_id and sensor in readings:
                        temperature = readings[sensor][1]
                        first_reading = self.current_temperature() is None
                        self.sample = (time.monotonic(), temperature)
                        self.temperature_text.set(f"{temperature:.1f} °C")
                        if self.automatic and (first_reading or next_speed(temperature, self.speed) != self.speed):
                            self.wake.set()
                    elif sensor == self.sensor_id:
                        self.temperature_text.set("Waiting for the selected sensor…")
                except (OSError, ValueError):
                    if sensor == self.sensor_id:
                        self.temperature_text.set("Waiting for Libre Hardware Monitor…")
            await asyncio.sleep(2)

    def log(self, event, requested="", applied=""):
        temperature = self.current_temperature()
        try:
            if not self.checked_log:
                LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
            with LOG_PATH.open("a", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                if file.tell() == 0:
                    writer.writerow(("utc_time", "event", "mode", "sensor_id", "temperature_c",
                                     "requested_duty_pct", "applied_duty_pct"))
                writer.writerow((
                    datetime.now(timezone.utc).isoformat(timespec="seconds"), event,
                    "auto" if self.automatic else "manual", self.sensor_id,
                    "" if temperature is None else f"{temperature:.2f}", requested, applied,
                ))
            self.checked_log = True
        except OSError:
            self.checked_log = False
            self.log_text.set("CSV log unavailable.")

    def shutdown(self):
        if self.closing:
            return
        self.closing = True
        self.loop.create_task(self.finish_shutdown())

    async def finish_shutdown(self):
        tasks = [task for task in (self.link_task, self.sensor_task, self.discovery_task) if task]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        self.root.quit()


def main():
    root = tk.Tk()
    loop = asyncio.new_event_loop()
    VortexApp(root, loop)
    try:
        root.mainloop()
    finally:
        loop.run_until_complete(loop.shutdown_default_executor())
        loop.close()
        root.destroy()


if __name__ == "__main__":
    main()
