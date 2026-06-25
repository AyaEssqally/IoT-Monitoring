from datetime import datetime
from typing import Any, Optional

from helpers.config import db


async def list_telemetry(
    page: int = 1,
    per_page: int = 20,
    device_id: Optional[str] = None,
    sensor_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> tuple[list[dict], int]:
    query: dict[str, Any] = {}
    if device_id:
        query["device_id"] = device_id
    if sensor_type:
        query["sensor_type"] = sensor_type
    if start_date or end_date:
        query["timestamp"] = {}
        if start_date:
            query["timestamp"]["$gte"] = start_date
        if end_date:
            query["timestamp"]["$lte"] = end_date

    total = await db.telemetry.count_documents(query)
    cursor = (
        db.telemetry.find(query)
        .sort("timestamp", -1)
        .skip((page - 1) * per_page)
        .limit(per_page)
    )
    items = await cursor.to_list(length=per_page)
    for item in items:
        item["_id"] = str(item["_id"])
    return items, total


async def device_history(device_id: str, limit: int = 100) -> list[dict]:
    cursor = db.telemetry.find({"device_id": device_id}).sort("timestamp", -1).limit(limit)
    items = await cursor.to_list(length=limit)
    for item in items:
        item["_id"] = str(item["_id"])
    return items


async def latest_telemetry(device_id: str) -> Optional[dict]:
    item = await db.telemetry.find_one({"device_id": device_id}, sort=[("timestamp", -1)])
    if item:
        item["_id"] = str(item["_id"])
    return item


async def list_events(page: int = 1, per_page: int = 20) -> tuple[list[dict], int]:
    total = await db.device_events.count_documents({})
    cursor = (
        db.device_events.find()
        .sort("timestamp", -1)
        .skip((page - 1) * per_page)
        .limit(per_page)
    )
    items = await cursor.to_list(length=per_page)
    for item in items:
        item["_id"] = str(item["_id"])
    return items, total
