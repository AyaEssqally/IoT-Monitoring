import { useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { PageWrapper } from "../components/layout/PageWrapper";
import { Navbar } from "../components/layout/Navbar";
import { Card } from "../components/ui/primitives";
import { DeviceStatusBadge } from "../components/devices/DeviceStatusBadge";
import { LiveIndicator } from "../components/monitoring/LiveIndicator";
import { TelemetryLineChart } from "../components/charts/TelemetryLineChart";
import { useDevice, useSensors } from "../hooks/useDevices";
import { fetchDeviceTelemetry } from "../api/monitoring";
import { useSocket } from "../hooks/useSocket";

export function DeviceDetailPage() {
  const { id = "" } = useParams();
  const { data: deviceRes } = useDevice(id);
  const { data: sensorsRes } = useSensors(id);
  const telemetryQuery = useQuery({
    queryKey: ["device-telemetry", id],
    queryFn: () => fetchDeviceTelemetry(id, 200),
    enabled: !!id,
  });
  const { connected } = useSocket();

  const device = deviceRes?.data;
  const sensors = sensorsRes?.data || [];
  const telemetry = telemetryQuery.data?.data || [];
  const chartData = telemetry
    .slice(0, 50)
    .reverse()
    .map((t) => ({ timestamp: t.timestamp, value: t.value }));

  if (!device) return <PageWrapper><p>Loading...</p></PageWrapper>;

  return (
    <PageWrapper>
      <Navbar title={device.name} />
      <div className="mb-4 flex items-center gap-4">
        <DeviceStatusBadge status={device.status} />
        <LiveIndicator live={connected && device.status === "ONLINE"} />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <h3 className="mb-3 font-semibold">Device Info</h3>
          <dl className="space-y-1 text-sm text-slate-300">
            <div>Type: {device.device_type}</div>
            <div>MAC: {device.mac_address}</div>
            <div>Firmware: {device.firmware_version}</div>
            <div>Location: {device.location_city}, {device.location_country}</div>
            <div>Connection: {device.connection_type}</div>
          </dl>
        </Card>
        <Card>
          <h3 className="mb-3 font-semibold">Sensors</h3>
          <ul className="space-y-2 text-sm">
            {sensors.map((s) => (
              <li key={s.id} className="rounded border border-slate-800 p-2">
                {s.sensor_name} — {s.sensor_type} ({s.unit}) [{s.min_value}-{s.max_value}]
              </li>
            ))}
            {sensors.length === 0 && <p className="text-slate-500">No sensors configured</p>}
          </ul>
        </Card>
        <Card className="lg:col-span-2">
          <h3 className="mb-3 font-semibold">Telemetry History</h3>
          <TelemetryLineChart data={chartData} />
        </Card>
      </div>
    </PageWrapper>
  );
}
