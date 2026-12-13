import json
import math
import re
from urllib.request import ProxyHandler, build_opener

SENSOR_URL = "http://127.0.0.1:8085/data.json"
HARDWARE = ("/amdcpu/", "/intelcpu/", "/gpu-amd/", "/gpu-nvidia/", "/gpu-intel/")
STATIC_NAMES = ("distance to", "tjmax", "limit", "threshold", "resolution", "critical")
CELSIUS = re.compile(r"^(-?\d+(?:[.,]\d+)?)\s*°?\s*C$", re.IGNORECASE)
SENSOR_STALE_SECONDS = 8
LOW_THRESHOLD_C = 52
HIGH_THRESHOLD_C = 68
HYSTERESIS_C = 4


def temperature_sensors():
    opener = build_opener(ProxyHandler({}))
    with opener.open(SENSOR_URL, timeout=1.5) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Temperature response is too large.")

    pending = [json.loads(raw)]
    readings = {}
    while pending:
        node = pending.pop()
        if not isinstance(node, dict):
            continue
        pending.extend(node.get("Children") or [])
        identifier, label = node.get("SensorId"), node.get("Text", "")
        if (
            node.get("Type") != "Temperature"
            or not isinstance(identifier, str)
            or not identifier.startswith(HARDWARE)
            or not isinstance(label, str)
            or any(word in label.lower() for word in STATIC_NAMES)
        ):
            continue

        value = node.get("RawValue")
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            match = CELSIUS.fullmatch(str(node.get("Value", "")).strip())
            value = float(match[1].replace(",", ".")) if match else None
        if value is not None and math.isfinite(value) and -20 <= value <= 130:
            readings[identifier] = (label, float(value))
    return readings


def next_speed(temperature, previous):
    if temperature >= HIGH_THRESHOLD_C:
        return "High"
    if previous == "High" and temperature >= HIGH_THRESHOLD_C - HYSTERESIS_C:
        return "High"
    if temperature >= LOW_THRESHOLD_C:
        return "Low"
    if previous in ("Low", "High") and temperature >= LOW_THRESHOLD_C - HYSTERESIS_C:
        return "Low"
    return "Off"
