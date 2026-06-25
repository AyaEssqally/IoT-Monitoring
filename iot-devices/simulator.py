#!/usr/bin/env python3
"""IoT device simulator — sends telemetry to device-management API."""

import json
import logging
import random
import time
from pathlib import Path

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s-%(levelname)s-%(message)s",
)
logger = logging.getLogger("iot-simulator")

API_BASE = "http://localhost"
CONFIG_PATH = Path(__file__).parent / "devices_config.json"

SENSOR_RANGES = {
    "TEMPERATURE": (18, 35),
    "HUMIDITY": (30, 80),
    "PRESSURE": (980, 1020),
    "AIR_QUALITY": (0, 500),
}


def load_config() -> list[dict]:
    with open(CONFIG_PATH) as f:
        return json.load(f)


def get_token(email: str, password: str) -> str:
    res = requests.post(
        f"{API_BASE}/auth/login",
        json={"email": email, "password": password},
        timeout=10,
    )
    res.raise_for_status()
    return res.json()["token"]


def random_value(sensor_type: str, min_v: float, max_v: float) -> float:
    if sensor_type in SENSOR_RANGES:
        lo, hi = SENSOR_RANGES[sensor_type]
        return round(random.uniform(lo, hi), 2)
    return round(random.uniform(min_v, max_v), 2)


def simulate_device(device: dict, token: str) -> None:
    device_id = device["id"]
    headers = {"Authorization": f"Bearer {token}"}
    interval = device.get("interval_seconds", 5)
    offline_chance = 0.02

    while True:
        try:
            if random.random() < offline_chance:
                requests.patch(
                    f"{API_BASE}/devices/{device_id}/status",
                    json={"status": "OFFLINE"},
                    headers=headers,
                    timeout=10,
                )
                logger.info("Simulated OFFLINE for %s", device["name"])
                time.sleep(interval * 2)
                requests.patch(
                    f"{API_BASE}/devices/{device_id}/status",
                    json={"status": "ONLINE"},
                    headers=headers,
                    timeout=10,
                )
                continue

            for sensor in device.get("sensors", []):
                value = random_value(
                    sensor["type"],
                    sensor.get("min", 0),
                    sensor.get("max", 100),
                )
                payload = {
                    "sensor_name": sensor["name"],
                    "sensor_type": sensor["type"],
                    "value": value,
                    "unit": sensor["unit"],
                }
                res = requests.post(
                    f"{API_BASE}/devices/{device_id}/telemetry",
                    json=payload,
                    headers=headers,
                    timeout=10,
                )
                if res.ok:
                    logger.info(
                        "Telemetry sent %s %s=%s%s",
                        device["name"],
                        sensor["name"],
                        value,
                        sensor["unit"],
                    )
                else:
                    logger.error("Failed telemetry for %s: %s", device_id, res.text)
        except Exception as exc:
            logger.error("Simulator error for %s: %s", device["name"], exc)

        time.sleep(interval)


def main() -> None:
    devices = load_config()
    token = get_token("simulator@app.com", "simulator123")
    logger.info("Simulator started with %d devices", len(devices))

    import threading

    for device in devices:
        t = threading.Thread(target=simulate_device, args=(device, token), daemon=True)
        t.start()

    while True:
        time.sleep(60)


if __name__ == "__main__":
    main()
