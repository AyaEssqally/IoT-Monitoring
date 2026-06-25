import { useState } from "react";
import { Link } from "react-router-dom";
import { PageWrapper } from "../components/layout/PageWrapper";
import { Navbar } from "../components/layout/Navbar";
import { Button, Card, Input } from "../components/ui/primitives";
import { DeviceStatusBadge } from "../components/devices/DeviceStatusBadge";
import { useDevices, useDeviceMutations } from "../hooks/useDevices";
import type { Device } from "../types/device";

const emptyDevice: Partial<Device> = {
  name: "",
  device_type: "TEMPERATURE",
  status: "OFFLINE",
  mac_address: "",
  firmware_version: "1.0.0",
  location_city: "",
  location_country: "",
  location_lat: 0,
  location_lon: 0,
  connection_type: "MQTT",
};

export function DevicesPage() {
  const [statusFilter, setStatusFilter] = useState("");
  const [search, setSearch] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState<Partial<Device>>(emptyDevice);
  const { data, isLoading } = useDevices({ status: statusFilter || undefined });
  const { create, remove, patchStatus } = useDeviceMutations();

  const devices = (data?.data || []).filter(
    (d) => !search || d.name.toLowerCase().includes(search.toLowerCase()),
  );

  const handleCreate = async () => {
    await create.mutateAsync(form);
    setShowModal(false);
    setForm(emptyDevice);
  };

  return (
    <PageWrapper>
      <Navbar title="Devices" />
      <div className="mb-4 flex flex-wrap gap-3">
        <Input placeholder="Search..." value={search} onChange={(e) => setSearch(e.target.value)} className="max-w-xs" />
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm"
        >
          <option value="">All statuses</option>
          <option value="ONLINE">ONLINE</option>
          <option value="OFFLINE">OFFLINE</option>
          <option value="MAINTENANCE">MAINTENANCE</option>
        </select>
        <Button onClick={() => setShowModal(true)}>+ New Device</Button>
      </div>

      <Card>
        {isLoading ? (
          <p>Loading...</p>
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="text-slate-400">
              <tr>
                <th className="p-2">Name</th>
                <th className="p-2">Type</th>
                <th className="p-2">Status</th>
                <th className="p-2">Location</th>
                <th className="p-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {devices.map((d) => (
                <tr key={d.id} className="border-t border-slate-800">
                  <td className="p-2">
                    <Link to={`/devices/${d.id}`} className="text-accent hover:underline">{d.name}</Link>
                  </td>
                  <td className="p-2">{d.device_type}</td>
                  <td className="p-2"><DeviceStatusBadge status={d.status} /></td>
                  <td className="p-2">{d.location_city}, {d.location_country}</td>
                  <td className="p-2 space-x-2">
                    <Button variant="ghost" onClick={() => patchStatus.mutate({ id: d.id, status: "ONLINE" })}>Online</Button>
                    <Button variant="danger" onClick={() => remove.mutate(d.id)}>Delete</Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>

      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60">
          <Card className="w-full max-w-lg">
            <h3 className="mb-4 text-lg font-semibold">New Device</h3>
            <div className="grid gap-3">
              {(["name", "mac_address", "location_city", "location_country", "firmware_version"] as const).map((field) => (
                <Input
                  key={field}
                  placeholder={field}
                  value={String(form[field] || "")}
                  onChange={(e) => setForm({ ...form, [field]: e.target.value })}
                />
              ))}
              <Input
                type="number"
                placeholder="latitude"
                value={form.location_lat || 0}
                onChange={(e) => setForm({ ...form, location_lat: parseFloat(e.target.value) })}
              />
              <Input
                type="number"
                placeholder="longitude"
                value={form.location_lon || 0}
                onChange={(e) => setForm({ ...form, location_lon: parseFloat(e.target.value) })}
              />
            </div>
            <div className="mt-4 flex gap-2">
              <Button onClick={handleCreate}>Create</Button>
              <Button variant="ghost" onClick={() => setShowModal(false)}>Cancel</Button>
            </div>
          </Card>
        </div>
      )}
    </PageWrapper>
  );
}
