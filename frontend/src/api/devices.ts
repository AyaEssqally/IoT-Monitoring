import { api } from "./client";
import type { ApiResponse, Device, Sensor } from "../types/device";

export async function fetchDevices(params?: {
  page?: number;
  per_page?: number;
  status?: string;
  device_type?: string;
}) {
  const res = await api.get<ApiResponse<Device[]>>("/devices/", { params });
  return res.data;
}

export async function fetchDevice(id: string) {
  const res = await api.get<ApiResponse<Device>>(`/devices/${id}`);
  return res.data;
}

export async function createDevice(data: Partial<Device>) {
  const res = await api.post<ApiResponse<Device>>("/devices/", data);
  return res.data;
}

export async function updateDevice(id: string, data: Partial<Device>) {
  const res = await api.put<ApiResponse<Device>>(`/devices/${id}`, data);
  return res.data;
}

export async function deleteDevice(id: string) {
  const res = await api.delete<ApiResponse<{ id: string }>>(`/devices/${id}`);
  return res.data;
}

export async function updateDeviceStatus(id: string, status: string) {
  const res = await api.patch<ApiResponse<Device>>(`/devices/${id}/status`, { status });
  return res.data;
}

export async function fetchDeviceStats() {
  const res = await api.get<ApiResponse<{ total: number; by_status: Record<string, number>; by_type: Record<string, number> }>>(
    "/devices/stats/summary",
  );
  return res.data;
}

export async function fetchSensors(deviceId: string) {
  const res = await api.get<ApiResponse<Sensor[]>>(`/devices/${deviceId}/sensors`);
  return res.data;
}

export async function createSensor(deviceId: string, data: Partial<Sensor>) {
  const res = await api.post<ApiResponse<Sensor>>(`/devices/${deviceId}/sensors`, data);
  return res.data;
}
