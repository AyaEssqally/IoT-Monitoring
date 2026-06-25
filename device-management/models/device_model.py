import uuid
from datetime import datetime

from sqlalchemy import Column, String, Float, Integer, DateTime, ForeignKey, JSON, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from helpers.config import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, nullable=False, index=True)
    device_type = Column(String, nullable=False)
    status = Column(String, nullable=False, default="OFFLINE")
    mac_address = Column(String, unique=True, nullable=False)
    firmware_version = Column(String, nullable=False)
    location_city = Column(String, nullable=False)
    location_country = Column(String, nullable=False)
    location_lat = Column(Float, nullable=False)
    location_lon = Column(Float, nullable=False)
    connection_type = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    last_seen = Column(DateTime, server_default=func.now(), onupdate=func.now())
    owner_email = Column(String, nullable=False, index=True)

    sensors = relationship("SensorConfig", back_populates="device", cascade="all, delete-orphan")


class SensorConfig(Base):
    __tablename__ = "sensor_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id"), nullable=False, index=True)
    sensor_name = Column(String, nullable=False)
    sensor_type = Column(String, nullable=False)
    unit = Column(String, nullable=False)
    min_value = Column(Float, nullable=False)
    max_value = Column(Float, nullable=False)
    publish_interval = Column(Integer, nullable=False, default=60)
    calibration_data = Column(JSON, nullable=True, default=dict)

    device = relationship("Device", back_populates="sensors")
