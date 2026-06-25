from datetime import datetime
from typing import Any, Generic, Optional, TypeVar
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    data: Optional[T] = None
    message: str = ""
    pagination: Optional[dict] = None


class ErrorDetail(BaseModel):
    code: str
    message: str


class ApiErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail


class DeviceCreate(BaseModel):
    name: str
    device_type: str
    status: str = "OFFLINE"
    mac_address: str
    firmware_version: str
    location_city: str
    location_country: str
    location_lat: float
    location_lon: float
    connection_type: str


class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    device_type: Optional[str] = None
    status: Optional[str] = None
    mac_address: Optional[str] = None
    firmware_version: Optional[str] = None
    location_city: Optional[str] = None
    location_country: Optional[str] = None
    location_lat: Optional[float] = None
    location_lon: Optional[float] = None
    connection_type: Optional[str] = None


class DeviceStatusUpdate(BaseModel):
    status: str


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    device_type: str
    status: str
    mac_address: str
    firmware_version: str
    location_city: str
    location_country: str
    location_lat: float
    location_lon: float
    connection_type: str
    created_at: datetime
    last_seen: datetime
    owner_email: str


class SensorCreate(BaseModel):
    sensor_name: str
    sensor_type: str
    unit: str
    min_value: float
    max_value: float
    publish_interval: int = 60
    calibration_data: dict[str, Any] = Field(default_factory=dict)


class SensorUpdate(BaseModel):
    sensor_name: Optional[str] = None
    sensor_type: Optional[str] = None
    unit: Optional[str] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    publish_interval: Optional[int] = None
    calibration_data: Optional[dict[str, Any]] = None


class SensorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    device_id: UUID
    sensor_name: str
    sensor_type: str
    unit: str
    min_value: float
    max_value: float
    publish_interval: int
    calibration_data: dict[str, Any] = Field(default_factory=dict)


class TelemetryInput(BaseModel):
    sensor_name: str
    sensor_type: str
    value: float
    unit: str
