# Bluetooth Vortex Cooling Pad

A Windows laptop controls the existing 120 mm, two-wire Vortex cooling-pad fan over Bluetooth Low Energy. One USB-powered ESP32 switches the fan's separate 12 V supply through a MOSFET. The original knob board can be plugged back in.

[![Windows laptop sending BLE commands to an ESP32 that switches a 12 V Vortex cooling-pad fan](visuals/overview.svg)](visuals/README.md)

## Status

The prototype design targets an ESP32-WROOM-32 DevKit and an ASUS TUF Gaming A16 FA608UH. The firmware accepts a duty command and reports the duty it applied. The Windows app has **Off, Low, High** and an optional temperature mode. Low is adjustable and needs calibration on the actual fan. Reliable startup and cooling benefit are bench results to record.

## Project files

- [Visual overview](visuals/README.md)
- [Wiring schematic and component roles](schematic/README.md)
- [Editable LTspice driver model](schematic/ltspice/README.md)
- [Preliminary bill of materials](bom/README.md)
- [ESP32 firmware and BLE protocol](firmware/README.md)
- [Windows app](app/README.md)
- [Build stages and test records](tests/README.md)

## First milestone

Bring up the driver over USB serial, then connect the app and verify **Off, Low, and High** end to end. Record the applied duty, measure whether Low starts from a complete stop on repeated attempts, and keep the original controller available for comparison. PCB layout follows prototype validation.
