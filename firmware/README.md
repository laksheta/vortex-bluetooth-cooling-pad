# ESP32 firmware

[Project overview](../README.md) · [Wiring schematic](../schematic/README.md) · [Windows app](../app/README.md)

Open `vortex_pad/vortex_pad.ino` in Arduino IDE. Install Espressif's Arduino-ESP32 3.x board package (target version 3.3.7), select **ESP32 Dev Module** for the ESP32-WROOM-32 DevKit, select its USB port and upload. The sketch uses GPIO25, 10-bit LEDC and a trial PWM frequency of 250 Hz. Change `kPwmHz` only for deliberate frequency tests and record the setting.

[Espressif board package instructions](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) · [LEDC API](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/ledc.html)

To compile with Arduino CLI after installing the board package:

```powershell
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/vortex_pad
```

For USB-only bring-up, use a 115200-baud serial monitor with newline enabled. Try `FAN 0`, `FAN 100` and then intermediate duties once the bench setup is ready. The fan stays at the last serial setpoint while Bluetooth is disconnected. BLE takes control and switches the output Off on connect. Serial writes then return `ERR BUSY` until disconnect.

## BLE protocol

The board advertises as `Vortex Pad` and includes the service UUID. Connect and subscribe to the acknowledgment characteristic before writing commands.

| GATT item | UUID | Operation |
| --- | --- | --- |
| Service | `8c817f1c-f367-4e2e-90d4-b7cd63a14994` | Advertised |
| Command | `8c817f1d-f367-4e2e-90d4-b7cd63a14994` | Write with response |
| Acknowledgment | `8c817f1e-f367-4e2e-90d4-b7cd63a14994` | Notify |

- Send an ASCII payload such as `FAN 40`. The firmware returns `OK 40` after the PWM update. Values from 0 to 100 are accepted.
- An optional four-digit uppercase hexadecimal transaction ID is echoed, for example `FAN 40 000A` returns `OK 40 000A`. The app uses this field to match each notification to its command.
- Invalid duty returns `ERR RANGE`. Invalid syntax returns `ERR FORMAT`. A PWM failure returns `ERR PWM`. A valid transaction ID is echoed on errors as well.
- Boot, BLE connect, BLE disconnect and ten seconds without a valid BLE command switch the output Off. The Windows app refreshes the selected duty approximately every three seconds.
- The prototype BLE service accepts a nearby client without pairing. Use it in the bench environment. The application acknowledgment reports the programmed duty percentage; fan speed is open loop.
