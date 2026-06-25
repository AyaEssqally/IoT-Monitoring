from fastapi import HTTPException


class DeviceNotFoundError(HTTPException):
    def __init__(self, device_id: str):
        super().__init__(status_code=404, detail=f"Device {device_id} not found")


class SensorNotFoundError(HTTPException):
    def __init__(self, sensor_id: str):
        super().__init__(status_code=404, detail=f"Sensor {sensor_id} not found")


class UnauthorizedError(HTTPException):
    def __init__(self):
        super().__init__(status_code=401, detail="Invalid or expired token")
