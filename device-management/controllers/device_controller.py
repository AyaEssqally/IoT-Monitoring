from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from helpers.config import session_factory, logger
from helpers.jwt_helper import get_current_user
from schemas.device_schema import (
    ApiResponse,
    DeviceCreate,
    DeviceUpdate,
    DeviceStatusUpdate,
    DeviceResponse,
    SensorCreate,
    SensorUpdate,
    SensorResponse,
    TelemetryInput,
)
from services.device_service import (
    list_devices,
    create_device,
    get_device,
    update_device,
    delete_device,
    update_status,
    get_stats,
    publish_telemetry,
)
from services.sensor_service import (
    list_sensors,
    create_sensor,
    update_sensor,
    delete_sensor,
)

router = APIRouter(prefix="/devices", tags=["devices"])


@router.post("/", response_model=ApiResponse[DeviceResponse])
def create_device_endpoint(
    body: DeviceCreate,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    try:
        device = create_device(session, body.model_dump(), user.get("sub", ""))
        return ApiResponse(data=DeviceResponse.model_validate(device), message="Device created")
    except Exception as exc:
        logger.error("device registration failed for %s", body.name)
        raise exc


@router.get("/", response_model=ApiResponse[list[DeviceResponse]])
def list_devices_endpoint(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: str | None = None,
    device_type: str | None = None,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    devices, total = list_devices(session, page, per_page, status, device_type)
    return ApiResponse(
        data=[DeviceResponse.model_validate(d) for d in devices],
        message="Devices retrieved",
        pagination={"page": page, "per_page": per_page, "total": total},
    )


@router.get("/stats/summary", response_model=ApiResponse[dict])
def stats_summary(
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    return ApiResponse(data=get_stats(session), message="Stats retrieved")


@router.get("/{device_id}", response_model=ApiResponse[DeviceResponse])
def get_device_endpoint(
    device_id: UUID,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    device = get_device(session, device_id)
    return ApiResponse(data=DeviceResponse.model_validate(device), message="Device retrieved")


@router.put("/{device_id}", response_model=ApiResponse[DeviceResponse])
def update_device_endpoint(
    device_id: UUID,
    body: DeviceUpdate,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    device = update_device(session, device_id, body.model_dump(exclude_unset=True))
    return ApiResponse(data=DeviceResponse.model_validate(device), message="Device updated")


@router.delete("/{device_id}", response_model=ApiResponse[dict])
def delete_device_endpoint(
    device_id: UUID,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    delete_device(session, device_id)
    return ApiResponse(data={"id": str(device_id)}, message="Device deleted")


@router.patch("/{device_id}/status", response_model=ApiResponse[DeviceResponse])
def patch_status(
    device_id: UUID,
    body: DeviceStatusUpdate,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    device = update_status(session, device_id, body.status)
    return ApiResponse(data=DeviceResponse.model_validate(device), message="Status updated")


@router.get("/{device_id}/sensors", response_model=ApiResponse[list[SensorResponse]])
def get_sensors(
    device_id: UUID,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    sensors = list_sensors(session, device_id)
    return ApiResponse(
        data=[SensorResponse.model_validate(s) for s in sensors],
        message="Sensors retrieved",
    )


@router.post("/{device_id}/sensors", response_model=ApiResponse[SensorResponse])
def add_sensor(
    device_id: UUID,
    body: SensorCreate,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    sensor = create_sensor(session, device_id, body.model_dump())
    return ApiResponse(data=SensorResponse.model_validate(sensor), message="Sensor created")


@router.put("/{device_id}/sensors/{sensor_id}", response_model=ApiResponse[SensorResponse])
def edit_sensor(
    device_id: UUID,
    sensor_id: UUID,
    body: SensorUpdate,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    sensor = update_sensor(session, device_id, sensor_id, body.model_dump(exclude_unset=True))
    return ApiResponse(data=SensorResponse.model_validate(sensor), message="Sensor updated")


@router.delete("/{device_id}/sensors/{sensor_id}", response_model=ApiResponse[dict])
def remove_sensor(
    device_id: UUID,
    sensor_id: UUID,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    delete_sensor(session, device_id, sensor_id)
    return ApiResponse(data={"id": str(sensor_id)}, message="Sensor deleted")


@router.post("/{device_id}/telemetry", response_model=ApiResponse[dict])
def receive_telemetry(
    device_id: UUID,
    body: TelemetryInput,
    session: Session = Depends(session_factory),
    user: dict = Depends(get_current_user),
):
    publish_telemetry(session, device_id, body.model_dump())
    return ApiResponse(data=body.model_dump(), message="Telemetry published")
