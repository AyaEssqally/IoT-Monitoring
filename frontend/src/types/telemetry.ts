export interface Telemetry {
  _id?: string;
  device_id: string;
  device_name: string;
  sensor_name: string;
  sensor_type: string;
  value: number;
  unit: string;
  status: string;
  location: {
    city?: string;
    country?: string;
    lat?: number;
    lon?: number;
  };
  timestamp: string;
  metadata?: Record<string, unknown>;
}

export interface DeviceEvent {
  _id?: string;
  event_type: string;
  device_id: string;
  device_name: string;
  old_status?: string;
  new_status?: string;
  timestamp: string;
}
