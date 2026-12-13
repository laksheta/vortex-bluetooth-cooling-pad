# Windows app

[Project overview](../README.md) · [ESP32 setup and BLE protocol](../firmware/README.md)

On Windows with Bluetooth LE and Python 3.11 or later, run these commands from the repository root. Use a Python installation that includes Tcl/Tk.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r app\requirements.txt
.\.venv\Scripts\python.exe app\main.py
```

## Manual control

Turn on Bluetooth, power the flashed ESP32, and click **Connect**. Try **Off**, **Low**, and **High**. The display changes when the firmware acknowledges the new duty. Low starts with a 60% trial setting. Set it to the value validated for your fan. The setting applies for the current app session.

The app refreshes the setpoint while connected. The display clears when the link is lost, and reconnecting starts with Off. The firmware switches off when the disconnect is recognized or when its command lease expires.

## Temperature control

Open [Libre Hardware Monitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases), enable its web server under **Options → Remote Web Server → Run**, and use the default port **8085**. The app reads the service over loopback. Keep the monitor running, restrict server access to this PC, and allow any privileges needed by your selected sensor. The app uses the default unauthenticated endpoint on localhost.

Click **Find sensors**, pick a live CPU or GPU reading such as CPU Package or GPU Core, then click **Start auto**. The starting curve changes to Low at 52 °C and High at 68 °C. The fan steps down 4 °C below each threshold. Click any manual button to exit automatic mode.

When the selected sensor provides no valid reading for eight seconds, the app requests High on the next control refresh. If Bluetooth is lost, the firmware's Off policy applies. The app checks the age of its latest successful read. A provider that keeps serving a frozen value is indistinguishable from a steady temperature through this endpoint.

The CSV at `%LOCALAPPDATA%\VortexPad\fan-log.csv` records UTC time, selected sensor, fresh temperature when available, requested duty, and acknowledged applied duty. Select a sensor in manual mode to capture the pad-off and pad-on test runs.
