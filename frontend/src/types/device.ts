export interface Device {
  id: string;
  name: string;
  device_type: string;
  status: string;
  mac_address: string;
  firmware_version: string;
  location_city: string;
  location_country: string;
  location_lat: number;
  location_lon: number;
  connection_type: string;
  created_at: string;
  last_seen: string;
  owner_email: string;
}

export interface Sensor {
  id: string;
  device_id: string;
  sensor_name: string;
  sensor_type: string;
  unit: string;
  min_value: number;
  max_value: number;
  publish_interval: number;
  calibration_data: Record<string, unknown>;
}

export interface ApiResponse<T> {
  success: boolean;
  data: T;
  message: string;
  pagination?: { page: number; per_page: number; total: number };
}
