import { clsx } from "clsx";

export function LiveIndicator({ live }: { live: boolean }) {
  return (
    <span className="inline-flex items-center gap-2 text-xs font-medium">
      <span
        className={clsx(
          "h-2 w-2 rounded-full",
          live ? "animate-pulse bg-emerald-400" : "bg-slate-500",
        )}
      />
      {live ? "LIVE" : "OFFLINE"}
    </span>
  );
}
