# LTspice fan-driver model

[Wiring schematic](../README.md) · [Editable LTspice schematic](fan-driver.asc)

![LTspice switch-node traces comparing 30 nH and 300 nH of clamp-loop inductance](drain-transient.svg)

Open `fan-driver.asc` in LTspice and click **Run**. Probe `V(SW)`, `V(GATE)`, `V(V12)` and `I(LFan)`. View **SPICE Error Log** for the built-in measurements.

The model drives 60% PWM at 250 Hz. It represents the fan as 30 Ω in series with 1 mH, with approximately 0.4 A in steady conduction. The MOSFET, clamp diode, parasitic inductance, supply impedance and capacitor ESR are illustrative parameters. The run steps the clamp-loop inductance through 30 nH and 300 nH. Zoom in around 7.4 ms to see the turn-off transient shown above.

## LTspice 26.2.1 reference run

| Clamp-loop inductance | Peak drain voltage | Minimum +12 V rail | Peak surrogate fan current | Peak diode current |
| ---: | ---: | ---: | ---: | ---: |
| 30 nH | 13.115 V | 11.921 V | 0.396 A | 0.409 A |
| 300 nH | 16.955 V | 11.921 V | 0.396 A | 0.442 A |

The higher modeled clamp-loop inductance raises the drain peak by about 3.84 V with these inputs. Confirm switching peaks on the bench with the installed fan and wiring. Startup torque, internal fan electronics, minimum duty, noise, RPM and cooling performance require physical measurements.
