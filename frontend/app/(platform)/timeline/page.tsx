"use client";

import { useState } from "react";
import { AlertTriangle } from "lucide-react";
import { Skeleton } from "@/components/ui/skeleton";
import { TimelineFilters } from "@/components/timeline/timeline-filters";
import { TimelineList } from "@/components/timeline/timeline-list";
import { useEnvironmentList } from "@/hooks/use-builder";
import { useTimeline } from "@/hooks/use-timeline";
import type { AlertSeverity } from "@/types/command-center";
import type { TimelineKind } from "@/types/timeline";

export default function TimelinePage() {
  const { environments } = useEnvironmentList();
  const [environmentId, setEnvironmentId] = useState<string | null>(null);
  const [hours, setHours] = useState<number | null>(168);
  const [kind, setKind] = useState<TimelineKind | null>(null);
  const [severity, setSeverity] = useState<AlertSeverity | null>(null);

  const { entries, loading, error, resolveAlert } = useTimeline({
    environmentId,
    hours,
    kind,
    severity,
  });

  return (
    <main className="flex flex-1 flex-col gap-5 p-6 sm:p-8">
      <div>
        <span className="text-xs font-medium tracking-[0.2em] text-muted-foreground">TIMELINE</span>
        <h1 className="mt-1 text-2xl font-semibold text-foreground">Incident history</h1>
        <p className="mt-1 max-w-2xl text-sm text-muted-foreground">
          Every alert and event across your environments, newest first — investigate what happened and
          resolve alerts once you&apos;ve handled them.
        </p>
      </div>

      <TimelineFilters
        environments={environments}
        environmentId={environmentId}
        hours={hours}
        kind={kind}
        severity={severity}
        onEnvironmentChange={setEnvironmentId}
        onHoursChange={setHours}
        onKindChange={setKind}
        onSeverityChange={setSeverity}
      />

      {loading && (
        <div className="flex flex-col gap-3">
          {Array.from({ length: 5 }).map((_, i) => (
            <Skeleton key={i} className="h-20 rounded-xl" />
          ))}
        </div>
      )}

      {!loading && error && (
        <div className="glass-panel flex items-center gap-3 rounded-2xl p-6 text-sm text-muted-foreground">
          <AlertTriangle className="size-5 shrink-0 text-status-critical" />
          Couldn&apos;t load Timeline ({error}). Is the backend running?
        </div>
      )}

      {!loading && !error && <TimelineList entries={entries} onResolve={resolveAlert} />}
    </main>
  );
}
