from datetime import datetime
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    data: Optional[T] = None
    message: str = ""
    pagination: Optional[dict] = None


class TelemetryResponse(BaseModel):
    device_id: str
    device_name: str
    sensor_name: str
    sensor_type: str
    value: float
    unit: str
    status: str
    location: dict[str, Any]
    timestamp: datetime
    metadata: dict[str, Any] = {}


class EventResponse(BaseModel):
    event_type: str
    device_id: str
    device_name: str
    old_status: Optional[str] = None
    new_status: Optional[str] = None
    timestamp: datetime
