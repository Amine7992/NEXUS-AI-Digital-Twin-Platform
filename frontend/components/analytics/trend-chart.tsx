"use client";

import { useMemo, useState } from "react";
import {
  Line,
  LineChart,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Brush,
  Legend,
} from "recharts";
import { Download, TrendingUp } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Panel } from "@/components/command-center/panel";
import { Skeleton } from "@/components/ui/skeleton";
import { useObjectSeries } from "@/hooks/use-analytics";
import { metricOptionsFor } from "@/components/analytics/metric-catalog";
import { TrendTooltip } from "@/components/analytics/trend-tooltip";
import type { EnvironmentObjectNode } from "@/types/digital-twin";

const NONE = "__none__";
const HOUR_MS = 3600_000;

function downloadCsv(rows: { time: string; primary: number | null; secondary: number | null }[], filename: string) {
  const header = "time,primary,secondary";
  const body = rows.map((r) => `${r.time},${r.primary ?? ""},${r.secondary ?? ""}`).join("\n");
  const blob = new Blob([`${header}\n${body}`], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export function TrendChart({ objects }: { objects: EnvironmentObjectNode[] }) {
  const selectable = objects.filter((o) => metricOptionsFor(o.type).length > 0);

  const [primaryObjectId, setPrimaryObjectId] = useState(selectable[0]?.id ?? "");
  const [primaryKey, setPrimaryKey] = useState(metricOptionsFor(selectable[0]?.type)[0]?.key ?? "");
  const [compareObjectId, setCompareObjectId] = useState(NONE);
  const [compareKey, setCompareKey] = useState("");
  const [hours, setHours] = useState(48);

  const primaryObject = selectable.find((o) => o.id === primaryObjectId);
  const compareObject = selectable.find((o) => o.id === compareObjectId);

  const { data: primary, loading: primaryLoading } = useObjectSeries(primaryObjectId || null, primaryKey || null, hours);
  const { data: secondary } = useObjectSeries(
    compareObjectId !== NONE ? compareObjectId : null,
    compareKey || null,
    hours
  );

  const chartData = useMemo(() => {
    if (!primary) return [];
    const secondaryByTime = new Map(secondary?.points.map((p) => [p.recorded_at, p.value]) ?? []);
    return primary.points.map((p) => ({
      time: new Date(p.recorded_at).getTime(),
      primary: p.value,
      secondary: secondary ? (secondaryByTime.get(p.recorded_at) ?? null) : null,
    }));
  }, [primary, secondary]);

  const seriesNames = {
    primary: primary ? `${primary.object_name} · ${primaryKey}` : "",
    secondary: secondary ? `${secondary.object_name} · ${compareKey}` : "",
  };

  const hasComparison = compareObjectId !== NONE && !!compareKey;

  return (
    <Panel
      title="Trend"
      icon={TrendingUp}
      className="h-full"
      action={
        <div className="flex items-center gap-1 rounded-full border border-border p-0.5 text-xs">
          {[24, 48].map((h) => (
            <button
              key={h}
              onClick={() => setHours(h)}
              className={`rounded-full px-2.5 py-1 transition-colors ${
                hours === h ? "bg-white/[0.08] text-foreground" : "text-muted-foreground"
              }`}
            >
              {h}h
            </button>
          ))}
        </div>
      }
    >
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <Select
          value={primaryObjectId}
          onValueChange={(v) => {
            setPrimaryObjectId(v);
            const obj = selectable.find((o) => o.id === v);
            setPrimaryKey(metricOptionsFor(obj?.type ?? "custom")[0]?.key ?? "");
          }}
        >
          <SelectTrigger className="h-8 w-40 text-xs">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {selectable.map((o) => (
              <SelectItem key={o.id} value={o.id}>
                {o.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={primaryKey} onValueChange={setPrimaryKey}>
          <SelectTrigger className="h-8 w-36 text-xs">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {metricOptionsFor(primaryObject?.type ?? "custom").map((m) => (
              <SelectItem key={m.key} value={m.key}>
                {m.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <span className="text-xs text-muted-foreground">vs</span>

        <Select
          value={compareObjectId}
          onValueChange={(v) => {
            setCompareObjectId(v);
            const obj = selectable.find((o) => o.id === v);
            setCompareKey(v === NONE ? "" : (metricOptionsFor(obj?.type ?? "custom")[0]?.key ?? ""));
          }}
        >
          <SelectTrigger className="h-8 w-40 text-xs">
            <SelectValue placeholder="Compare…" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={NONE}>None</SelectItem>
            {selectable
              .filter((o) => o.id !== primaryObjectId)
              .map((o) => (
                <SelectItem key={o.id} value={o.id}>
                  {o.name}
                </SelectItem>
              ))}
          </SelectContent>
        </Select>

        {hasComparison && (
          <Select value={compareKey} onValueChange={setCompareKey}>
            <SelectTrigger className="h-8 w-36 text-xs">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {metricOptionsFor(compareObject?.type ?? "custom").map((m) => (
                <SelectItem key={m.key} value={m.key}>
                  {m.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        )}

        <Button
          variant="outline"
          size="sm"
          className="ml-auto h-8"
          disabled={chartData.length === 0}
          onClick={() => downloadCsv(chartData.map((d) => ({ ...d, time: new Date(d.time).toISOString() })), `${primary?.object_name}-${primaryKey}.csv`)}
        >
          <Download className="size-3.5" />
          Export CSV
        </Button>
      </div>

      {primaryLoading ? (
        <Skeleton className="h-64 w-full" />
      ) : chartData.length === 0 ? (
        <div className="flex h-64 items-center justify-center text-sm text-muted-foreground">
          No data for this metric yet.
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={chartData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
            <CartesianGrid stroke="#1a1d29" vertical={false} />
            <XAxis
              dataKey="time"
              type="number"
              domain={["dataMin", "dataMax"]}
              tickFormatter={(t) =>
                new Date(t).toLocaleTimeString(undefined, { hour: "2-digit" })
              }
              stroke="#5b6270"
              fontSize={11}
              tickLine={false}
              axisLine={false}
              minTickGap={hours > 24 ? HOUR_MS * 6 : HOUR_MS * 3}
            />
            <YAxis stroke="#5b6270" fontSize={11} tickLine={false} axisLine={false} width={36} />
            <Tooltip content={<TrendTooltip seriesNames={seriesNames} />} />
            {hasComparison && <Legend wrapperStyle={{ fontSize: 11 }} formatter={(v) => seriesNames[v as "primary" | "secondary"]} />}
            <Line
              type="monotone"
              dataKey="primary"
              stroke="#3987e5"
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4 }}
              connectNulls
              name="primary"
            />
            {hasComparison && (
              <Line
                type="monotone"
                dataKey="secondary"
                stroke="#9085e9"
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 4 }}
                connectNulls
                name="secondary"
              />
            )}
            <Brush
              dataKey="time"
              height={22}
              stroke="#3987e5"
              fill="#0d0f16"
              tickFormatter={(t) => new Date(t).toLocaleTimeString(undefined, { hour: "2-digit" })}
            />
          </LineChart>
        </ResponsiveContainer>
      )}
    </Panel>
  );
}
