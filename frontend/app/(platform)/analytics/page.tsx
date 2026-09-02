"use client";

import { AlertTriangle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { KpiRow } from "@/components/analytics/kpi-row";
import { TrendChart } from "@/components/analytics/trend-chart";
import { DistributionChart } from "@/components/analytics/distribution-chart";
import { CorrelationChart } from "@/components/analytics/correlation-chart";
import { AnomalyTimeline } from "@/components/analytics/anomaly-timeline";
import { useFirstEnvironment } from "@/hooks/use-digital-twin";
import { useAnalyticsSummary } from "@/hooks/use-analytics";

export default function AnalyticsPage() {
  const { data: environment, error: envError, loading: envLoading } = useFirstEnvironment();
  const { data: summary, error: summaryError, loading: summaryLoading } = useAnalyticsSummary(
    environment?.id ?? null
  );

  const loading = envLoading || summaryLoading;
  const error = envError ?? summaryError;

  return (
    <main className="flex flex-1 flex-col gap-5 p-6 sm:p-8">
      <div>
        <div className="flex items-center gap-2">
          <span className="text-xs font-medium tracking-[0.2em] text-muted-foreground">ANALYTICS</span>
          {environment?.is_demo && (
            <Badge variant="outline" className="text-[10px] tracking-wide">
              DEMO DATA
            </Badge>
          )}
        </div>
        <h1 className="mt-1 text-2xl font-semibold text-foreground">
          {environment ? environment.name : "Overview"}
        </h1>
      </div>

      {loading && (
        <div className="flex flex-col gap-5">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
            {Array.from({ length: 5 }).map((_, i) => (
              <Skeleton key={i} className="h-20 rounded-2xl" />
            ))}
          </div>
          <Skeleton className="h-96 rounded-2xl" />
        </div>
      )}

      {!loading && error && (
        <div className="glass-panel flex items-center gap-3 rounded-2xl p-6 text-sm text-muted-foreground">
          <AlertTriangle className="size-5 shrink-0 text-status-critical" />
          Couldn&apos;t load Analytics ({error}). Is the backend running?
        </div>
      )}

      {!loading && environment && summary && (
        <div className="flex flex-col gap-5">
          <KpiRow kpis={summary.kpis} />

          <TrendChart objects={environment.objects} />

          <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
            <DistributionChart data={summary.machine_efficiency_distribution} />
            <CorrelationChart data={summary.temperature_vs_efficiency} />
            <AnomalyTimeline entries={summary.anomaly_timeline} />
          </div>
        </div>
      )}
    </main>
  );
}
