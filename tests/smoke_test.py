"""Smoke tests for all microservices."""

import sys

import requests

BASE = os.getenv("API_BASE_URL", "http://localhost:8080")
EMAIL = "smoke@test.com"
PASSWORD = "smoke123"


def test_health_endpoints() -> None:
    for port, service in [(8000, "signing"), (8001, "device-management"), (8002, "monitoring")]:
        r = requests.get(f"http://localhost:{port}/health", timeout=5)
        assert r.status_code == 200, f"{service} health failed"
        assert r.json()["status"] == "ok"


def test_auth_flow() -> str:
    requests.post(f"{BASE}/auth/register", json={"email": EMAIL, "password": PASSWORD}, timeout=10)
    r = requests.post(f"{BASE}/auth/login", json={"email": EMAIL, "password": PASSWORD}, timeout=10)
    assert r.status_code == 200, r.text
    return r.json()["token"]


def test_device_flow(token: str) -> str:
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "name": "Smoke Device",
        "device_type": "TEMPERATURE",
        "status": "OFFLINE",
        "mac_address": "AA:BB:CC:DD:EE:FF",
        "firmware_version": "1.0.0",
        "location_city": "Casablanca",
        "location_country": "Morocco",
        "location_lat": 33.57,
        "location_lon": -7.59,
        "connection_type": "MQTT",
    }
    r = requests.post(f"{BASE}/devices/", json=payload, headers=headers, timeout=10)
    assert r.status_code == 200, r.text
    device_id = r.json()["data"]["id"]
    r = requests.get(f"{BASE}/devices/{device_id}", headers=headers, timeout=10)
    assert r.status_code == 200
    return device_id


def test_monitoring(token: str) -> None:
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(f"{BASE}/monitoring/dashboard/summary", headers=headers, timeout=10)
    assert r.status_code == 200, r.text


def main() -> int:
    try:
        test_health_endpoints()
        token = test_auth_flow()
        device_id = test_device_flow(token)
        headers = {"Authorization": f"Bearer {token}"}
        requests.post(
            f"{BASE}/devices/{device_id}/telemetry",
            json={"sensor_name": "t1", "sensor_type": "TEMPERATURE", "value": 22.5, "unit": "°C"},
            headers=headers,
            timeout=10,
        )
        test_monitoring(token)
        print("All smoke tests passed")
        return 0
    except Exception as exc:
        print(f"Smoke tests failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
