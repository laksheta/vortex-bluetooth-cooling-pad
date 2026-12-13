# Milestone 1 · Bluetooth fan control

[Project README](../../README.md#first-milestone--bluetooth-fan-control) · [Build and test plan](../../tests/README.md)

**Status** · Awaiting a bench test on the Vortex pad. The firmware compiles, and the Windows app has passed simulated Bluetooth checks.

## Test sequence

1. Bring up the reversible driver and confirm Off and High over USB serial. Use the [wiring diagram](../../schematic/README.md), [firmware setup](../../firmware/README.md), and [driver bring-up procedure](../../tests/README.md#1-driver-bring-up-and-low-calibration).
2. Connect the [Windows app](../../app/README.md) and exercise Off, Low, and High. Record what the fan does and what applied duty the app displays for each button.
3. Use the [Low calibration procedure](../../tests/README.md#1-driver-bring-up-and-low-calibration) to determine the lowest duty that sustains rotation and a separate duty that starts the fan reliably. Select Low with startup margin, then verify ten consecutive starts at that duty. Wait until the fan has stopped completely before each Low command.

## Bench record

| Setup | Record |
| --- | --- |
| Date and firmware revision | |
| Fan model and rated current | |
| Supply voltage, running current and startup peak | |
| PWM frequency | |
| Lowest duty that sustained rotation | |
| Selected Low duty | |
| Consecutive starts from a complete stop | |
| Startup noise, buzzing or stalls | |

| App button | Expected duty | Acknowledged duty | Actual fan response |
| --- | --- | --- | --- |
| Off | 0% | | |
| Low | Selected Low duty | | |
| High | 100% | | |

Mark the checklist in the main README once all three controls work on the pad, the app shows the acknowledged duty for each, and Low has passed the complete-stop trials.
