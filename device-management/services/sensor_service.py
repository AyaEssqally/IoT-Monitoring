from uuid import UUID

from sqlalchemy.orm import Session

from helpers.exceptions import DeviceNotFoundError, SensorNotFoundError
from models.device_model import Device, SensorConfig
from services.device_service import get_device, invalidate_cache


def list_sensors(session: Session, device_id: UUID) -> list[SensorConfig]:
    get_device(session, device_id)
    return session.query(SensorConfig).filter(SensorConfig.device_id == device_id).all()


def create_sensor(session: Session, device_id: UUID, data: dict) -> SensorConfig:
    get_device(session, device_id)
    sensor = SensorConfig(device_id=device_id, **data)
    session.add(sensor)
    session.commit()
    session.refresh(sensor)
    invalidate_cache(device_id)
    return sensor


def update_sensor(session: Session, device_id: UUID, sensor_id: UUID, data: dict) -> SensorConfig:
    sensor = (
        session.query(SensorConfig)
        .filter(SensorConfig.id == sensor_id, SensorConfig.device_id == device_id)
        .one_or_none()
    )
    if not sensor:
        raise SensorNotFoundError(str(sensor_id))
    for key, value in data.items():
        if value is not None:
            setattr(sensor, key, value)
    session.commit()
    session.refresh(sensor)
    invalidate_cache(device_id)
    return sensor


def delete_sensor(session: Session, device_id: UUID, sensor_id: UUID) -> None:
    sensor = (
        session.query(SensorConfig)
        .filter(SensorConfig.id == sensor_id, SensorConfig.device_id == device_id)
        .one_or_none()
    )
    if not sensor:
        raise SensorNotFoundError(str(sensor_id))
    session.delete(sensor)
    session.commit()
    invalidate_cache(device_id)
