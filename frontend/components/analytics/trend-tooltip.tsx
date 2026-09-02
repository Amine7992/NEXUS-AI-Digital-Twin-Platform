interface TooltipPayloadItem {
  dataKey?: string | number;
  value?: number | string;
  color?: string;
  name?: string;
}

export function TrendTooltip({
  active,
  payload,
  label,
  seriesNames,
}: {
  active?: boolean;
  payload?: TooltipPayloadItem[];
  label?: string | number;
  seriesNames: Record<string, string>;
}) {
  if (!active || !payload?.length) return null;

  return (
    <div className="rounded-lg border border-white/10 bg-black/80 px-3 py-2 text-xs text-white backdrop-blur">
      <div className="mb-1.5 text-[11px] text-white/60">
        {label ? new Date(label).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" }) : ""}
      </div>
      <div className="flex flex-col gap-1">
        {payload.map((item) => (
          <div key={String(item.dataKey)} className="flex items-center gap-2">
            <span className="h-[2px] w-3 shrink-0" style={{ backgroundColor: item.color }} />
            <span className="font-medium tabular-nums">{item.value}</span>
            <span className="text-white/60">{seriesNames[String(item.dataKey)]}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
