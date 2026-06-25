import type { DeviceEvent } from "../../types/telemetry";

export function TelemetryFeed({ events }: { events: DeviceEvent[] }) {
  return (
    <div className="max-h-80 space-y-2 overflow-y-auto">
      {events.map((e, i) => (
        <div key={e._id || i} className="rounded-lg border border-slate-800 bg-slate-900/50 p-3 text-sm">
          <div className="flex justify-between">
            <span className="font-medium text-accent">{e.event_type}</span>
            <span className="text-xs text-slate-500">
              {new Date(e.timestamp).toLocaleString()}
            </span>
          </div>
          <p className="text-slate-300">{e.device_name}</p>
          {e.new_status && (
            <p className="text-xs text-slate-400">
              {e.old_status} → {e.new_status}
            </p>
          )}
        </div>
      ))}
      {events.length === 0 && <p className="text-slate-500">No events yet</p>}
    </div>
  );
}
