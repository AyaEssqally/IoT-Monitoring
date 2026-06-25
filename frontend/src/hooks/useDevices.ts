import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  fetchDevices,
  fetchDevice,
  createDevice,
  updateDevice,
  deleteDevice,
  updateDeviceStatus,
  fetchDeviceStats,
  fetchSensors,
} from "../api/devices";

export function useDevices(params?: { status?: string; device_type?: string; page?: number }) {
  return useQuery({
    queryKey: ["devices", params],
    queryFn: () => fetchDevices(params),
  });
}

export function useDevice(id: string) {
  return useQuery({
    queryKey: ["device", id],
    queryFn: () => fetchDevice(id),
    enabled: !!id,
  });
}

export function useDeviceStats() {
  return useQuery({
    queryKey: ["device-stats"],
    queryFn: fetchDeviceStats,
  });
}

export function useSensors(deviceId: string) {
  return useQuery({
    queryKey: ["sensors", deviceId],
    queryFn: () => fetchSensors(deviceId),
    enabled: !!deviceId,
  });
}

export function useDeviceMutations() {
  const queryClient = useQueryClient();

  const invalidate = () => {
    queryClient.invalidateQueries({ queryKey: ["devices"] });
    queryClient.invalidateQueries({ queryKey: ["device-stats"] });
  };

  const create = useMutation({
    mutationFn: createDevice,
    onSuccess: invalidate,
  });

  const update = useMutation({
    mutationFn: ({ id, data }: { id: string; data: Record<string, unknown> }) =>
      updateDevice(id, data),
    onSuccess: invalidate,
  });

  const remove = useMutation({
    mutationFn: deleteDevice,
    onSuccess: invalidate,
  });

  const patchStatus = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) =>
      updateDeviceStatus(id, status),
    onSuccess: invalidate,
  });

  return { create, update, remove, patchStatus };
}
