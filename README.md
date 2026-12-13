# Bluetooth Vortex Cooling Pad

A Windows laptop controls the existing 120 mm, two-wire Vortex cooling-pad fan over Bluetooth Low Energy. One USB-powered ESP32 switches the fan's separate 12 V supply through a MOSFET. The original knob board can be plugged back in.

Standalone Windows temperature monitoring is being developed in [Temperature Logger](https://github.com/laksheta/temperature-logger). The first milestone is live CPU and GPU readings, followed by CSV logging and fan integration.

## First milestone · Bluetooth fan control

- [ ] Use **Off, Low, and High** in the Windows app and verify the physical fan responds to each command.
- [ ] Confirm that the app shows the duty cycle acknowledged by the ESP32 for each setting.
- [ ] Calibrate **Low** on the actual fan and record at least ten consecutive successful starts from a complete stop at the selected duty. The app's initial 60% setting is a trial value.

Use the [Milestone 1 bench sheet](milestones/01-bluetooth-fan-control/README.md) for the test sequence and to record the results.

[![Windows laptop sending BLE commands to an ESP32 that switches a 12 V Vortex cooling-pad fan](visuals/overview.svg)](visuals/README.md)

## Status

The prototype targets an ESP32-WROOM-32 DevKit and an ASUS TUF Gaming A16 FA608UH. The ESP32 firmware compiles, the LTspice model runs, and the Windows app has passed simulated Bluetooth and temperature-control checks. Physical fan testing is pending. PCB layout follows prototype validation.

## Project files

- [Visual overview](visuals/README.md)
- [Wiring schematic and component roles](schematic/README.md)
- [Editable LTspice driver model](schematic/ltspice/README.md)
- [Preliminary bill of materials](bom/README.md)
- [ESP32 firmware and BLE protocol](firmware/README.md)
- [Windows app](app/README.md)
- [Build stages and test records](tests/README.md)
