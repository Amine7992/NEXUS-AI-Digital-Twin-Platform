"use client";

import { useState } from "react";
import { X, Boxes, Sparkles, AlertTriangle, Activity, History as HistoryIcon } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { STATUS_COLOR } from "@/components/digital-twin/object-visuals";
import { useObjectAiAnalysis, useObjectDetail } from "@/hooks/use-digital-twin";
import type { LiveMetricUpdate } from "@/hooks/use-live-metrics";
import { useDigitalTwinStore } from "@/stores/digital-twin-store";
import type { EnvironmentObjectNode, ObjectMetricValue } from "@/types/digital-twin";

function relativeTime(iso: string) {
  const minutes = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.round(hours / 24)}d ago`;
}

export function ObjectInspector({
  objects,
  liveMetrics,
}: {
  objects: EnvironmentObjectNode[];
  liveMetrics: Record<string, LiveMetricUpdate>;
}) {
  const selectedId = useDigitalTwinStore((s) => s.selectedId);
  const select = useDigitalTwinStore((s) => s.select);
  const explodedParentId = useDigitalTwinStore((s) => s.explodedParentId);
  const setExplodedParent = useDigitalTwinStore((s) => s.setExplodedParent);
  const [tab, setTab] = useState("overview");

  const { data: fetched, loading } = useObjectDetail(selectedId);
  const aiEnabled = tab === "ai-analysis";
  const { data: aiAnalysis, loading: aiLoading } = useObjectAiAnalysis(selectedId, aiEnabled);

  // Live values (if any arrived over the WebSocket) override the last-fetched
  // ones for the same key — the fetched list stays the source of truth for
  // which keys exist at all.
  const data =
    fetched && selectedId
      ? {
          ...fetched,
          metrics: fetched.metrics.map((m): ObjectMetricValue => {
            const live = liveMetrics[`${selectedId}:${m.key}`];
            return live ? { key: m.key, value: live.value, unit: live.unit, recorded_at: live.recorded_at } : m;
          }),
        }
      : fetched;

  if (!selectedId) return null;

  const hasChildren = objects.some((o) => o.parent_id === selectedId);
  const isExploded = explodedParentId === selectedId;

  return (
    <div className="glass-panel absolute top-4 right-4 bottom-4 flex w-[380px] flex-col overflow-hidden rounded-2xl">
      <div className="flex items-start justify-between gap-2 border-b border-border p-4">
        <div className="min-w-0">
          {loading || !data ? (
            <Skeleton className="h-6 w-40" />
          ) : (
            <>
              <div className="flex items-center gap-2">
                <span
                  className="size-2 rounded-full"
                  style={{ backgroundColor: STATUS_COLOR[data.status] }}
                />
                <h2 className="truncate text-base font-semibold text-foreground">{data.name}</h2>
              </div>
              <Badge variant="outline" className="mt-1.5 text-[10px] tracking-wide capitalize">
                {data.type} · {data.status}
              </Badge>
            </>
          )}
        </div>
        <Button
          variant="ghost"
          size="icon-sm"
          onClick={() => {
            select(null);
            setTab("overview");
          }}
        >
          <X className="size-4" />
        </Button>
      </div>

      {hasChildren && (
        <div className="border-b border-border p-3">
          <Button
            variant={isExploded ? "secondary" : "outline"}
            size="sm"
            className="w-full"
            onClick={() => setExplodedParent(isExploded ? null : selectedId)}
          >
            <Boxes className="size-3.5" />
            {isExploded ? "Recompose" : "Exploded View"}
          </Button>
        </div>
      )}

      <Tabs value={tab} onValueChange={setTab} className="flex min-h-0 flex-1 flex-col">
        <TabsList className="mx-4 mt-3">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="metrics">Metrics</TabsTrigger>
          <TabsTrigger value="events">Events</TabsTrigger>
          <TabsTrigger value="ai-analysis">AI</TabsTrigger>
          <TabsTrigger value="history">History</TabsTrigger>
        </TabsList>

        <div className="min-h-0 flex-1 overflow-y-auto p-4">
          {loading || !data ? (
            <div className="flex flex-col gap-2">
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-3/4" />
              <Skeleton className="h-4 w-1/2" />
            </div>
          ) : (
            <>
              <TabsContent value="overview" className="mt-0 flex flex-col gap-4">
                <div className="grid grid-cols-2 gap-3">
                  {data.metrics.slice(0, 4).map((m) => (
                    <div key={m.key} className="rounded-xl border border-border bg-white/[0.02] p-3">
                      <div className="text-[11px] text-muted-foreground capitalize">
                        {m.key.replace("_", " ")}
                      </div>
                      <div className="mt-0.5 text-lg font-semibold text-foreground">
                        {m.value}
                        {m.unit}
                      </div>
                    </div>
                  ))}
                </div>

                {data.alerts.length > 0 && (
                  <div>
                    <div className="mb-2 flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
                      <AlertTriangle className="size-3.5" /> Active alerts
                    </div>
                    <ul className="flex flex-col gap-2">
                      {data.alerts.map((a) => (
                        <li key={a.id} className="rounded-lg border border-border bg-white/[0.02] p-2.5 text-xs">
                          <span className="font-medium text-foreground">{a.title}</span>
                          <p className="mt-0.5 text-muted-foreground">{a.description}</p>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </TabsContent>

              <TabsContent value="metrics" className="mt-0">
                {data.metrics.length === 0 ? (
                  <p className="text-sm text-muted-foreground">No metrics recorded.</p>
                ) : (
                  <ul className="flex flex-col gap-2">
                    {data.metrics.map((m) => (
                      <li
                        key={m.key}
                        className="flex items-center justify-between rounded-lg border border-border bg-white/[0.02] px-3 py-2 text-sm"
                      >
                        <span className="capitalize text-muted-foreground">{m.key.replace("_", " ")}</span>
                        <span className="font-medium text-foreground">
                          {m.value}
                          {m.unit}
                        </span>
                      </li>
                    ))}
                  </ul>
                )}
              </TabsContent>

              <TabsContent value="events" className="mt-0">
                {data.events.length === 0 ? (
                  <p className="text-sm text-muted-foreground">No recent events.</p>
                ) : (
                  <ul className="flex flex-col gap-3">
                    {data.events.map((e) => (
                      <li key={e.id} className="flex items-start gap-2 text-sm">
                        <Activity className="mt-0.5 size-3.5 shrink-0 text-muted-foreground" />
                        <div className="min-w-0">
                          <div className="text-foreground/90">{e.title}</div>
                          <div className="text-xs text-muted-foreground">{relativeTime(e.created_at)}</div>
                        </div>
                      </li>
                    ))}
                  </ul>
                )}
              </TabsContent>

              <TabsContent value="ai-analysis" className="mt-0">
                {aiLoading ? (
                  <div className="flex flex-col gap-2">
                    <Skeleton className="h-4 w-full" />
                    <Skeleton className="h-4 w-4/5" />
                  </div>
                ) : aiAnalysis?.available ? (
                  <div className="flex items-start gap-2">
                    <Sparkles className="mt-0.5 size-4 shrink-0 text-primary" />
                    <div>
                      <p className="text-sm text-foreground/90">{aiAnalysis.content}</p>
                      <p className="mt-2 text-[11px] text-muted-foreground/70">
                        Generated by {aiAnalysis.provider} from current demo data
                      </p>
                    </div>
                  </div>
                ) : (
                  <p className="text-sm text-muted-foreground">
                    {aiAnalysis?.reason ?? "Open this tab to run AI analysis."}
                  </p>
                )}
              </TabsContent>

              <TabsContent value="history" className="mt-0">
                <div className="mb-2 flex items-center gap-1.5 text-xs text-muted-foreground">
                  <HistoryIcon className="size-3.5" />
                  Full historical trends land in Analytics/Timeline — showing recent activity below.
                </div>
                {data.events.length === 0 ? (
                  <p className="text-sm text-muted-foreground">No history yet.</p>
                ) : (
                  <ul className="flex flex-col gap-2">
                    {data.events.map((e) => (
                      <li key={e.id} className="text-xs text-muted-foreground">
                        {relativeTime(e.created_at)} — <span className="text-foreground/80">{e.title}</span>
                      </li>
                    ))}
                  </ul>
                )}
              </TabsContent>
            </>
          )}
        </div>
      </Tabs>
    </div>
  );
}
