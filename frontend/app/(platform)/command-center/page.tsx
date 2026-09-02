"use client";

import { AlertTriangle } from "lucide-react";
import { Skeleton } from "@/components/ui/skeleton";
import { SystemHealthHero } from "@/components/command-center/system-health-hero";
import { AlertsPanel } from "@/components/command-center/alerts-panel";
import { AiInsightsPanel } from "@/components/command-center/ai-insights-panel";
import { EventsPanel } from "@/components/command-center/events-panel";
import { EnvironmentsPanel } from "@/components/command-center/environments-panel";
import { SimulationStatusPanel } from "@/components/command-center/simulation-status-panel";
import { useCommandCenterOverview } from "@/hooks/use-command-center";

function DashboardSkeleton() {
  return (
    <div className="flex flex-col gap-5">
      <Skeleton className="h-56 w-full rounded-2xl" />
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <Skeleton className="h-56 rounded-2xl" />
        <Skeleton className="h-56 rounded-2xl" />
        <Skeleton className="h-56 rounded-2xl" />
      </div>
    </div>
  );
}

export default function CommandCenterPage() {
  const { data, error, loading } = useCommandCenterOverview();

  return (
    <main className="flex flex-1 flex-col gap-1 p-6 sm:p-8">
      <span className="text-xs font-medium tracking-[0.2em] text-muted-foreground">
        NEXUS COMMAND CENTER
      </span>
      <h1 className="mb-6 text-2xl font-semibold text-foreground">Overview</h1>

      {loading && <DashboardSkeleton />}

      {!loading && error && (
        <div className="glass-panel flex items-center gap-3 rounded-2xl p-6 text-sm text-muted-foreground">
          <AlertTriangle className="size-5 shrink-0 text-status-critical" />
          Couldn&apos;t load Command Center data ({error}). Is the backend running?
        </div>
      )}

      {!loading && data && (
        <div className="flex flex-col gap-5">
          <SystemHealthHero scores={data.scores} />

          <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
            <AlertsPanel alerts={data.alerts} />
            <AiInsightsPanel />
            <EventsPanel events={data.events} />
          </div>

          <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
            <EnvironmentsPanel environments={data.environments} />
            <SimulationStatusPanel status={data.simulation_status} />
          </div>
        </div>
      )}
    </main>
  );
}
