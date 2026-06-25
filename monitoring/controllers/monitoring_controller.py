from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query

from helpers.jwt_helper import get_current_user
from schemas.telemetry_schema import ApiResponse
from services.telemetry_service import (
    list_telemetry,
    device_history,
    latest_telemetry,
    list_events,
)
from services.aggregation_service import aggregated_stats, dashboard_summary

router = APIRouter(prefix="/monitoring", tags=["monitoring"])


@router.get("/telemetry", response_model=ApiResponse[list])
async def get_telemetry(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    device_id: Optional[str] = None,
    sensor_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    user: dict = Depends(get_current_user),
):
    items, total = await list_telemetry(
        page, per_page, device_id, sensor_type, start_date, end_date
    )
    return ApiResponse(
        data=items,
        message="Telemetry retrieved",
        pagination={"page": page, "per_page": per_page, "total": total},
    )


@router.get("/telemetry/stats/aggregated", response_model=ApiResponse[list])
async def get_aggregated(
    device_id: Optional[str] = None,
    sensor_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    user: dict = Depends(get_current_user),
):
    stats = await aggregated_stats(device_id, sensor_type, start_date, end_date)
    return ApiResponse(data=stats, message="Aggregated stats retrieved")


@router.get("/telemetry/{device_id}/latest", response_model=ApiResponse[dict])
async def get_latest(device_id: str, user: dict = Depends(get_current_user)):
    item = await latest_telemetry(device_id)
    return ApiResponse(data=item or {}, message="Latest telemetry retrieved")


@router.get("/telemetry/{device_id}", response_model=ApiResponse[list])
async def get_device_telemetry(
    device_id: str,
    limit: int = Query(100, ge=1, le=1000),
    user: dict = Depends(get_current_user),
):
    items = await device_history(device_id, limit)
    return ApiResponse(data=items, message="Device telemetry retrieved")


@router.get("/events", response_model=ApiResponse[list])
async def get_events(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    user: dict = Depends(get_current_user),
):
    items, total = await list_events(page, per_page)
    return ApiResponse(
        data=items,
        message="Events retrieved",
        pagination={"page": page, "per_page": per_page, "total": total},
    )


@router.get("/dashboard/summary", response_model=ApiResponse[dict])
async def get_dashboard(user: dict = Depends(get_current_user)):
    summary = await dashboard_summary()
    return ApiResponse(data=summary, message="Dashboard summary retrieved")
