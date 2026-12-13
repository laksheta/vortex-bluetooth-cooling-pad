# Visual overview

[Project overview](../README.md) · [Wiring schematic](../schematic/README.md)

[![System diagram showing the laptop, USB-powered ESP32, 12 V MOSFET driver and Vortex cooling pad](overview.svg)](overview.svg)

The laptop sends a requested duty over Bluetooth and receives the applied duty back. The ESP32 drives the MOSFET gate and shares a ground reference with the 12 V supply. The 12 V supply provides fan current through the driver. The cooling pad and its two-wire fan stay in their original enclosure.
