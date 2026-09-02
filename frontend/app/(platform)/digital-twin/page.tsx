"use client";

import { AlertTriangle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { TwinScene } from "@/components/digital-twin/twin-scene";
import { ObjectInspector } from "@/components/digital-twin/object-inspector";
import { useFirstEnvironment } from "@/hooks/use-digital-twin";
import { useLiveMetrics } from "@/hooks/use-live-metrics";

export default function DigitalTwinPage() {
  const { data, error, loading } = useFirstEnvironment();
  const { updates: liveMetrics, connected: liveConnected } = useLiveMetrics(data?.id ?? null);

  if (loading) {
    return (
      <main className="flex flex-1 flex-col gap-4 p-6 sm:p-8">
        <Skeleton className="h-6 w-56" />
        <Skeleton className="flex-1 rounded-2xl" />
      </main>
    );
  }

  if (error || !data) {
    return (
      <main className="flex flex-1 items-center justify-center p-8">
        <div className="glass-panel flex items-center gap-3 rounded-2xl p-6 text-sm text-muted-foreground">
          <AlertTriangle className="size-5 shrink-0 text-status-critical" />
          Couldn&apos;t load the Digital Twin ({error ?? "no data"}). Is the backend running?
        </div>
      </main>
    );
  }

  return (
    <main className="relative flex flex-1 flex-col overflow-hidden">
      <div className="pointer-events-none absolute inset-x-0 top-0 z-10 flex items-center justify-between p-6 sm:p-8">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-lg font-semibold text-foreground">{data.name}</h1>
            {data.is_demo && (
              <Badge variant="outline" className="text-[10px] tracking-wide">
                DEMO DATA
              </Badge>
            )}
            {liveConnected && (
              <Badge variant="outline" className="gap-1 text-[10px] tracking-wide text-status-operational">
                <span className="size-1.5 animate-pulse rounded-full bg-status-operational" />
                LIVE
              </Badge>
            )}
          </div>
          <p className="mt-1 text-xs text-muted-foreground">
            Orbit to explore · click an object to inspect it
          </p>
        </div>
      </div>

      <div className="absolute inset-0">
        <TwinScene objects={data.objects} />
      </div>

      <ObjectInspector objects={data.objects} liveMetrics={liveMetrics} />
    </main>
  );
}
