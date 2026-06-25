from datetime import datetime
from typing import Any, Optional

from helpers.config import db


async def aggregated_stats(
    device_id: Optional[str] = None,
    sensor_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> list[dict]:
    match: dict[str, Any] = {}
    if device_id:
        match["device_id"] = device_id
    if sensor_type:
        match["sensor_type"] = sensor_type
    if start_date or end_date:
        match["timestamp"] = {}
        if start_date:
            match["timestamp"]["$gte"] = start_date
        if end_date:
            match["timestamp"]["$lte"] = end_date

    pipeline = [
        {"$match": match},
        {
            "$group": {
                "_id": {"device_id": "$device_id", "sensor_type": "$sensor_type"},
                "avg": {"$avg": "$value"},
                "min": {"$min": "$value"},
                "max": {"$max": "$value"},
                "count": {"$sum": 1},
            }
        },
    ]
    results = await db.telemetry.aggregate(pipeline).to_list(length=1000)
    formatted = []
    for r in results:
        formatted.append(
            {
                "device_id": r["_id"]["device_id"],
                "sensor_type": r["_id"]["sensor_type"],
                "avg": r["avg"],
                "min": r["min"],
                "max": r["max"],
                "count": r["count"],
            }
        )
    return formatted


async def dashboard_summary() -> dict:
    telemetry_count = await db.telemetry.count_documents({})
    events_count = await db.device_events.count_documents({})
    devices = await db.telemetry.distinct("device_id")
    sensor_types = await db.telemetry.distinct("sensor_type")
    recent_events = await db.device_events.find().sort("timestamp", -1).limit(10).to_list(10)
    for e in recent_events:
        e["_id"] = str(e["_id"])
    return {
        "telemetry_count": telemetry_count,
        "events_count": events_count,
        "active_devices": len(devices),
        "sensor_types": sensor_types,
        "recent_events": recent_events,
    }
