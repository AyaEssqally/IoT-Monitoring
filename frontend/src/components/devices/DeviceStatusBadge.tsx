import { clsx } from "clsx";

const statusColors: Record<string, string> = {
  ONLINE: "bg-emerald-500/20 text-emerald-400 border-emerald-500/40",
  OFFLINE: "bg-red-500/20 text-red-400 border-red-500/40",
  MAINTENANCE: "bg-orange-500/20 text-orange-400 border-orange-500/40",
  CALIBRATING: "bg-yellow-500/20 text-yellow-400 border-yellow-500/40",
  LOW_BATTERY: "bg-purple-500/20 text-purple-400 border-purple-500/40",
};

export function DeviceStatusBadge({ status }: { status: string }) {
  return (
    <span
      className={clsx(
        "inline-flex rounded-full border px-2 py-0.5 text-xs font-medium",
        statusColors[status] || "bg-slate-700 text-slate-300",
      )}
    >
      {status}
    </span>
  );
}
