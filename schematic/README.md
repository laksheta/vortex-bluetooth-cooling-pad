# Fan driver wiring

[Project overview](../README.md) · [Bill of materials](../bom/README.md) · [LTspice model](ltspice/README.md)

[![Wiring diagram with a low-side MOSFET, Schottky clamp, gate resistors, supply bypass capacitors and common ground](wiring.svg)](wiring.svg)

## Connections

| From | To |
| --- | --- |
| J1 supply + | F1, then the +12 V rail |
| +12 V rail | J2 fan +, D1 cathode (striped end), C1 + and C2 |
| J2 fan − | Q1 drain and D1 anode at `SW` |
| ESP32 GPIO25 | R1, then Q1 gate |
| Q1 gate | R2 to Q1 source |
| J1 supply − | Power return, Q1 source, C1 −, C2 and ESP32 GND |
| ESP32 USB | Laptop USB for prototype power and serial bring-up |

Power down both supplies before changing connections. Verify connector pinout with a meter and use reversible adapters. Disconnect the knob board from the fan and supply before connecting the prototype. The 12 V rail goes to the driver and fan only.

## Why each part is here

- **Q1** carries the fan current. GPIO25 controls the gate voltage relative to Q1 source. Compare the MOSFET's on-resistance at 2.5 V gate drive, measured peak current, drain-voltage margin, package heating and adapter copper.
- **R1** limits the GPIO current while the MOSFET gate charges and discharges. It also helps damp gate ringing. Locate it at Q1's gate. If changing it, compare gate and drain edges and check MOSFET temperature at the same duty.
- **R2** discharges the gate and holds it near source potential during reset and while GPIO25 is high impedance. Place it from gate to source close to Q1.
- **D1** gives wiring and load inductance a local current path when Q1 opens. Connect its striped cathode to +12 V and its anode to `SW`. Keep the clamp wiring short and check the drain peak on the prototype.
- **C1 and C2** provide local charge for load transients. Place C2 close to the driver power connections and C1 nearby. The locally bypassed rail should be probed across the capacitor pads.
- **F1** protects the 12 V wiring from sustained overcurrent. Select it against the startup surge and the current limits of the wire, connector and source.

## Placement and routing after prototype validation

Put the fan and supply connectors, Q1, D1 and the bypass capacitors close enough to keep the high-current paths short. Trace the on-state current from the local bypass and supply through the fan and Q1 back to the supply return. Trace the turn-off loop from `SW` through D1 and back to the fan. Keep the exposed copper area at `SW` small and route the gate and ESP32 ground reference away from shared high-current return segments. Give the ESP32 antenna the clearance required by the chosen module and enclosure.

Probe `SW` to Q1 source, gate to source, and +12 V across C2. Use a short probe ground spring and connect the scope ground to circuit ground only. Before and after a placement change, keep duty, PWM frequency, fan, cable and supply fixed. Record drain peak, ringing duration, rail dip, reset behavior and Q1 temperature. See the [test record](../tests/README.md).
