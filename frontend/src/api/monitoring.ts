import { api } from "./client";
import type { ApiResponse } from "../types/device";
import type { DeviceEvent, Telemetry } from "../types/telemetry";

export async function fetchTelemetry(params?: Record<string, string | number | undefined>) {
  const res = await api.get<ApiResponse<Telemetry[]>>("/monitoring/telemetry", { params });
  return res.data;
}

export async function fetchDeviceTelemetry(deviceId: string, limit = 100) {
  const res = await api.get<ApiResponse<Telemetry[]>>(`/monitoring/telemetry/${deviceId}`, {
    params: { limit },
  });
  return res.data;
}

export async function fetchLatestTelemetry(deviceId: string) {
  const res = await api.get<ApiResponse<Telemetry>>(`/monitoring/telemetry/${deviceId}/latest`);
  return res.data;
}

export async function fetchAggregatedStats(params?: Record<string, string | undefined>) {
  const res = await api.get<ApiResponse<Record<string, unknown>[]>>(
    "/monitoring/telemetry/stats/aggregated",
    { params },
  );
  return res.data;
}

export async function fetchEvents(page = 1, per_page = 20) {
  const res = await api.get<ApiResponse<DeviceEvent[]>>("/monitoring/events", {
    params: { page, per_page },
  });
  return res.data;
}

export async function fetchDashboardSummary() {
  const res = await api.get<ApiResponse<Record<string, unknown>>>("/monitoring/dashboard/summary");
  return res.data;
}
