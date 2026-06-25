import json
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from helpers.config import redis_client, logger
from helpers.exceptions import DeviceNotFoundError
from helpers.rabbitmq import build_event, publish_event
from models.device_model import Device


CACHE_ALL = "devices:all"
CACHE_PREFIX = "device:"


def invalidate_cache(device_id: Optional[UUID] = None) -> None:
    redis_client.delete(CACHE_ALL)
    if device_id:
        redis_client.delete(f"{CACHE_PREFIX}{device_id}")


def get_device(session: Session, device_id: UUID) -> Device:
    device = session.query(Device).filter(Device.id == device_id).one_or_none()
    if not device:
        raise DeviceNotFoundError(str(device_id))
    return device


def list_devices(
    session: Session,
    page: int = 1,
    per_page: int = 20,
    status: Optional[str] = None,
    device_type: Optional[str] = None,
) -> tuple[list[Device], int]:
    query = session.query(Device)
    if status:
        query = query.filter(Device.status == status)
    if device_type:
        query = query.filter(Device.device_type == device_type)
    total = query.count()
    devices = (
        query.order_by(Device.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    return devices, total


def create_device(session: Session, data: dict, owner_email: str) -> Device:
    device = Device(**data, owner_email=owner_email)
    session.add(device)
    session.commit()
    session.refresh(device)
    invalidate_cache()
    publish_event(
        "device.registered",
        build_event(
            "device.registered",
            str(device.id),
            device.name,
            {"device_type": device.device_type, "status": device.status},
        ),
    )
    logger.info("device registered ok %s", device.name)
    return device


def update_device(session: Session, device_id: UUID, data: dict) -> Device:
    device = get_device(session, device_id)
    for key, value in data.items():
        if value is not None:
            setattr(device, key, value)
    session.commit()
    session.refresh(device)
    invalidate_cache(device_id)
    return device


def delete_device(session: Session, device_id: UUID) -> None:
    device = get_device(session, device_id)
    name = device.name
    session.delete(device)
    session.commit()
    invalidate_cache(device_id)
    publish_event(
        "device.deleted",
        build_event("device.deleted", str(device_id), name, {}),
    )
    logger.info("device deleted %s", device_id)


def update_status(session: Session, device_id: UUID, new_status: str) -> Device:
    device = get_device(session, device_id)
    old_status = device.status
    device.status = new_status
    session.commit()
    session.refresh(device)
    invalidate_cache(device_id)
    publish_event(
        "device.status",
        {
            "event_type": "device.status",
            "device_id": str(device_id),
            "device_name": device.name,
            "timestamp": build_event("device.status", str(device_id), device.name, {})["timestamp"],
            "payload": {"old_status": old_status, "new_status": new_status},
        },
    )
    logger.info("status updated %s → %s", device_id, new_status)
    return device


def get_stats(session: Session) -> dict:
    devices = session.query(Device).all()
    by_status: dict[str, int] = {}
    by_type: dict[str, int] = {}
    for d in devices:
        by_status[d.status] = by_status.get(d.status, 0) + 1
        by_type[d.device_type] = by_type.get(d.device_type, 0) + 1
    return {
        "total": len(devices),
        "by_status": by_status,
        "by_type": by_type,
    }


def get_cached_all(session: Session) -> Optional[list[Device]]:
    cached = redis_client.get(CACHE_ALL)
    if cached:
        data = json.loads(cached)
        return data
    return None


def cache_devices(devices: list[Device]) -> None:
    data = [
        {
            "id": str(d.id),
            "name": d.name,
            "device_type": d.device_type,
            "status": d.status,
            "mac_address": d.mac_address,
            "firmware_version": d.firmware_version,
            "location_city": d.location_city,
            "location_country": d.location_country,
            "location_lat": d.location_lat,
            "location_lon": d.location_lon,
            "connection_type": d.connection_type,
            "created_at": str(d.created_at),
            "last_seen": str(d.last_seen),
            "owner_email": d.owner_email,
        }
        for d in devices
    ]
    redis_client.setex(CACHE_ALL, 60, json.dumps(data))


def publish_telemetry(session: Session, device_id: UUID, telemetry: dict) -> None:
    device = get_device(session, device_id)
    payload = {
        "sensor_name": telemetry["sensor_name"],
        "sensor_type": telemetry["sensor_type"],
        "value": telemetry["value"],
        "unit": telemetry["unit"],
        "location": {
            "city": device.location_city,
            "country": device.location_country,
            "lat": device.location_lat,
            "lon": device.location_lon,
        },
    }
    publish_event(
        "device.telemetry",
        build_event("device.telemetry", str(device_id), device.name, payload),
    )
    if device.status != "ONLINE":
        device.status = "ONLINE"
        session.commit()
    logger.info("telemetry published for %s", device.name)
