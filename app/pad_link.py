import asyncio

from bleak import BleakClient, BleakScanner

SERVICE = "8c817f1c-f367-4e2e-90d4-b7cd63a14994"
COMMAND = "8c817f1d-f367-4e2e-90d4-b7cd63a14994"
ACK = "8c817f1e-f367-4e2e-90d4-b7cd63a14994"


class PadLink:
    def __init__(self, wake):
        self.wake = wake
        self.client = None
        self.lost = False
        self.sequence = 0
        self.pending = None

    async def connect(self):
        device = await BleakScanner.find_device_by_filter(
            lambda _, advertisement: SERVICE in advertisement.service_uuids,
            timeout=8,
        )
        if device is None:
            raise ConnectionError("Vortex Pad was not found.")

        self.client = BleakClient(device, disconnected_callback=self.disconnected)
        await asyncio.wait_for(self.client.connect(), timeout=12)
        await asyncio.wait_for(self.client.start_notify(ACK, self.notify), timeout=4)

    def disconnected(self, _client):
        self.lost = True
        if self.pending and not self.pending[1].done():
            self.pending[1].set_exception(ConnectionError("Bluetooth disconnected."))
        self.wake.set()

    def notify(self, _characteristic, data):
        if self.pending is None:
            return
        tag, future = self.pending
        parts = bytes(data).decode("ascii", errors="replace").split()
        if future.done() or len(parts) != 3 or parts[2] != tag:
            return
        if parts[0] == "ERR":
            future.set_exception(RuntimeError(f"ESP32 rejected the command ({parts[1]})."))
        elif parts[0] == "OK" and parts[1].isascii() and parts[1].isdecimal():
            duty = int(parts[1])
            if 0 <= duty <= 100:
                future.set_result(duty)

    async def apply(self, duty):
        if self.lost or self.client is None:
            raise ConnectionError("Bluetooth disconnected.")
        self.sequence = (self.sequence + 1) % 65536
        tag = f"{self.sequence:04X}"
        future = asyncio.get_running_loop().create_future()
        self.pending = (tag, future)
        try:
            payload = f"FAN {duty} {tag}".encode("ascii")
            await asyncio.wait_for(
                self.client.write_gatt_char(COMMAND, payload, response=True), timeout=3
            )
            applied = await asyncio.wait_for(future, timeout=2)
            if applied != duty:
                raise RuntimeError(f"ESP32 reported {applied}% for a {duty}% request.")
            return applied
        finally:
            self.pending = None
            if future.done() and not future.cancelled():
                future.exception()
            else:
                future.cancel()

    async def close(self):
        if self.client is not None:
            await asyncio.wait_for(self.client.disconnect(), timeout=4)
