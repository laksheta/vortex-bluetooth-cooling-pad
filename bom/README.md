# Preliminary bill of materials

[Project overview](../README.md) · [Wiring schematic](../schematic/README.md)

Check the fan label, supply polarity and rating, running current, and startup current before ordering the driver parts. The candidates below are for a low-current 12 V bench prototype. Confirm part ratings and thermal margin for the measured load, including the board or adapter used to mount Q1.

| Ref. | Part | Qty | Selection and sourcing |
| --- | --- | ---: | --- |
| M1 | Existing Vortex 120 × 120 mm, 12 V two-wire fan | 1 | Reuse. Record the model, polarity and connector. |
| PS1 | Existing pad supply or current-limited 12 V bench supply | 1 | Verify output and rating first. |
| U1 | ESP32-WROOM-32 DevKit board | 1 | GPIO25 PWM and USB power/data. [Shopee search](https://shopee.co.id/search?keyword=ESP32%20DevKit%20WROOM%2032) |
| Q1 | AO3400A N-channel MOSFET, SOT-23 | 1 | Candidate, 30 V, 48 mΩ max at 2.5 V gate drive. Confirm the exact device, pinout and adapter copper. [AOS datasheet](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf) |
| R1 | 150 Ω resistor, ¼ W | 1 | Series gate resistor. |
| R2 | 10 kΩ resistor, ¼ W | 1 | Gate-to-source pull-down. |
| D1 | SS34 Schottky diode, 40 V / 3 A class | 1 | Candidate clamp. Check the selected vendor's pulse and thermal ratings against measured current and duty. [Vishay datasheet](https://www.vishay.com/docs/88751/ss32.pdf) |
| C1 | 100 µF electrolytic, 25 V or higher | 1 | Bulk decoupling. Match polarity. |
| C2 | 100 nF ceramic, 50 V | 1 | High-frequency decoupling. |
| F1 | Inline fuse and holder | 1 | Choose after measuring startup current. Coordinate with wire, connector and supply limits. A limited bench supply is useful during first power-up. |
| J1, J2 | Mating keyed connectors or removable adapter leads | 2 pairs | Match the original hardware so the knob board can be swapped back. Verify the pins electrically. |
| — | SOT-23 adapter or small soldered prototype board, insulated wire, USB data cable | 1 set | Keep the fan current off loose solderless breadboard contacts. Size the wire and connectors for the measured load. |
