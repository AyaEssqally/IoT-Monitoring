import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import L from "leaflet";
import { PageWrapper } from "../components/layout/PageWrapper";
import { Navbar } from "../components/layout/Navbar";
import { Card } from "../components/ui/primitives";
import { DeviceStatusPie } from "../components/charts/DeviceStatusPie";
import { TelemetryLineChart } from "../components/charts/TelemetryLineChart";
import { TelemetryFeed } from "../components/monitoring/TelemetryFeed";
import { useDevices, useDeviceStats } from "../hooks/useDevices";
import { fetchEvents } from "../api/monitoring";
import { useSocket } from "../hooks/useSocket";
import type { DeviceEvent } from "../types/telemetry";

const icon = new L.Icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

export function DashboardPage() {
  const { data: devicesRes } = useDevices();
  const { data: statsRes } = useDeviceStats();
  const eventsQuery = useQuery({
    queryKey: ["events"],
    queryFn: () => fetchEvents(1, 20),
  });
  const { socket } = useSocket();
  const [liveEvents, setLiveEvents] = useState<DeviceEvent[]>([]);
  const [chartData, setChartData] = useState<{ timestamp: string; value: number }[]>([]);

  const devices = devicesRes?.data || [];
  const stats = statsRes?.data;
  const byStatus = stats?.by_status || {};

  useEffect(() => {
    if (!socket) return;
    socket.on("telemetry_update", (data: { timestamp: string; value: number }) => {
      setChartData((prev) => [...prev.slice(-50), { timestamp: data.timestamp, value: data.value }]);
    });
    socket.on("device_status", () => {
      eventsQuery.refetch();
    });
    return () => {
      socket.off("telemetry_update");
      socket.off("device_status");
    };
  }, [socket, eventsQuery]);

  useEffect(() => {
    if (eventsQuery.data?.data) {
      setLiveEvents(eventsQuery.data.data as DeviceEvent[]);
    }
  }, [eventsQuery.data]);

  const online = byStatus.ONLINE || 0;
  const offline = byStatus.OFFLINE || 0;
  const alerts = (byStatus.MAINTENANCE || 0) + (byStatus.LOW_BATTERY || 0);

  return (
    <PageWrapper>
      <Navbar title="Dashboard" />
      <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
        {[
          { label: "Total Devices", value: stats?.total || 0 },
          { label: "Online", value: online },
          { label: "Offline", value: offline },
          { label: "Alerts", value: alerts },
        ].map((kpi) => (
          <Card key={kpi.label}>
            <p className="text-sm text-slate-400">{kpi.label}</p>
            <p className="text-3xl font-bold text-accent">{kpi.value}</p>
          </Card>
        ))}
      </div>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <h3 className="mb-4 font-semibold">Live Telemetry (24h)</h3>
          <TelemetryLineChart data={chartData} />
        </Card>
        <Card>
          <h3 className="mb-4 font-semibold">Status Distribution</h3>
          <DeviceStatusPie data={byStatus} />
        </Card>
        <Card>
          <h3 className="mb-4 font-semibold">Live Events</h3>
          <TelemetryFeed events={liveEvents} />
        </Card>
        <Card>
          <h3 className="mb-4 font-semibold">Device Map</h3>
          <MapContainer center={[33.57, -7.59]} zoom={5} className="h-64 w-full rounded-lg">
            <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
            {devices.map((d) => (
              <Marker key={d.id} position={[d.location_lat, d.location_lon]} icon={icon}>
                <Popup>
                  {d.name} — {d.status}
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </Card>
      </div>
    </PageWrapper>
  );
}
