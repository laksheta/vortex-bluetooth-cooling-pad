# Build and test plan

[Project overview](../README.md) · [Wiring schematic](../schematic/README.md) · [Windows app](../app/README.md)

## 1. Driver bring-up and Low calibration

1. Record the fan and supply labels, connector pinout, polarity, measured adapter output, and what the original knob board does. With the original controller and fan connected, use a scope at the fan to distinguish steady voltage from PWM. Identify grounded probe points before connecting a scope.
2. Measure steady fan current and capture startup current with suitable current-measurement bandwidth. Use these readings to confirm Q1, D1, F1, connector, wiring and supply selection. Power the driver with a current-limited bench supply for first bring-up.
3. Before attaching the fan, confirm the gate is low at boot and that USB serial commands `FAN 0` and `FAN 100` give the expected gate output. With the fan attached, confirm the polarity and normal full-speed behavior.
4. At the firmware's starting frequency of 250 Hz, test successive candidate duties. Send `FAN 0` and wait for a full stop before each start attempt. Separately start at 100% and step down until the fan can no longer sustain rotation. Record both results and listen for buzzing, failed starts and stalls.
5. Choose Low with margin above the observed reliable-start threshold. Test at least ten complete-stop starts at the selected duty and record the supply conditions, including any variation tested. If supply PWM causes repeated failures or objectionable noise, return to the original board and evaluate adjustable DC voltage control as a separate driver revision.

| Date / fan / supply | PWM Hz | Duty | Starts / attempts | Sustains from High | Sound / current / observations |
| --- | ---: | ---: | --- | --- | --- |
| | | | | | |

## 2. Manual Bluetooth milestone

- From a complete stop, connect from Windows and verify that the app confirms Off. Click Low, verify that the fan starts, and compare the applied duty in the app with the Low setting and scoped gate PWM. Repeat with High and Off.
- Check application acknowledgment with `FAN 40` over a BLE test client. Try `FAN 101` and verify that an out-of-range command leaves the prior duty in place. Verify that the app clears the displayed duty when it loses confirmation.
- Interrupt Bluetooth or close the app during Low or High. Verify switch-off on recognized disconnect or on the firmware command timeout. Reconnect and confirm the fan starts Off. Check that USB control works again after disconnect.

| Date / firmware | Action | Expected | App reply | Observed fan / gate behavior | Pass |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

## 3. Automatic mode and cooling

- Verify the CPU or GPU sensor name against the Libre Hardware Monitor interface. Use a repeatable ramp around both thresholds and confirm the hysteresis in the CSV log.
- Stop the sensor provider or select a sensor that disappears. Check the stale-data High policy. Disconnect BLE and check the firmware timeout and manual reconnection behavior.
- On the ASUS TUF Gaming A16 FA608UH, check pad alignment with the underside air intakes. Compare pad Off and pad High using the same workload, run length, laptop power and internal fan settings, intake clearance and similar room temperature. Stabilize at a similar idle temperature between runs, record both warm-up and sustained readings, and compare sustained averages and peaks. Record CPU/GPU power or performance if the workload produces it. Keep the pad in place for both runs.

| Run | Pad mode / duty | Workload and duration | Room / start °C | CPU sustained / peak °C | GPU sustained / peak °C | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

## 4. Layout and optional RPM

Document one placement or routing change per comparison. Record scope probe setup, PWM settings, fan and supply for each trace.

| Build / change | Drain peak | Ringing duration | +12 V dip | Q1 temperature | ESP32 resets |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

A reflective optical sensor with one mark on the hub can be added later. Cross-check one pulse per revolution at multiple speeds before using the signal for RPM or stall detection.
