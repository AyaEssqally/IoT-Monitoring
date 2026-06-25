import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { PageWrapper } from "../components/layout/PageWrapper";
import { Navbar } from "../components/layout/Navbar";
import { Card, Input, Button } from "../components/ui/primitives";
import { TelemetryLineChart } from "../components/charts/TelemetryLineChart";
import { LiveIndicator } from "../components/monitoring/LiveIndicator";
import { fetchTelemetry } from "../api/monitoring";
import { useSocket } from "../hooks/useSocket";

export function MonitoringPage() {
  const [deviceId, setDeviceId] = useState("");
  const [sensorType, setSensorType] = useState("");
  const { connected } = useSocket();

  const { data, refetch } = useQuery({
    queryKey: ["monitoring-telemetry", deviceId, sensorType],
    queryFn: () =>
      fetchTelemetry({
        device_id: deviceId || undefined,
        sensor_type: sensorType || undefined,
        per_page: 100,
      }),
  });

  const telemetry = data?.data || [];
  const chartData = telemetry
    .slice(0, 100)
    .reverse()
    .map((t) => ({ timestamp: t.timestamp, value: t.value }));

  const exportCsv = () => {
    const header = "device_id,sensor_type,value,unit,timestamp\n";
    const rows = telemetry
      .map((t) => `${t.device_id},${t.sensor_type},${t.value},${t.unit},${t.timestamp}`)
      .join("\n");
    const blob = new Blob([header + rows], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "telemetry.csv";
    a.click();
  };

  return (
    <PageWrapper>
      <Navbar title="Monitoring" />
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <LiveIndicator live={connected} />
        <Input placeholder="Device ID" value={deviceId} onChange={(e) => setDeviceId(e.target.value)} className="max-w-xs" />
        <Input placeholder="Sensor type" value={sensorType} onChange={(e) => setSensorType(e.target.value)} className="max-w-xs" />
        <Button onClick={() => refetch()}>Filter</Button>
        <Button variant="ghost" onClick={exportCsv}>Export CSV</Button>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card className="lg:col-span-2">
          <h3 className="mb-3 font-semibold">Multi-series Telemetry</h3>
          <TelemetryLineChart data={chartData} />
        </Card>
        <Card className="lg:col-span-2">
          <h3 className="mb-3 font-semibold">Data Table</h3>
          <div className="max-h-96 overflow-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-slate-400">
                <tr>
                  <th className="p-2">Device</th>
                  <th className="p-2">Sensor</th>
                  <th className="p-2">Value</th>
                  <th className="p-2">Time</th>
                </tr>
              </thead>
              <tbody>
                {telemetry.map((t, i) => (
                  <tr key={t._id || i} className="border-t border-slate-800">
                    <td className="p-2">{t.device_name}</td>
                    <td className="p-2">{t.sensor_type}</td>
                    <td className="p-2">{t.value} {t.unit}</td>
                    <td className="p-2">{new Date(t.timestamp).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </div>
    </PageWrapper>
  );
}
