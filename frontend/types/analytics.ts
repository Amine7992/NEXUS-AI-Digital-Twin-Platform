import type { AlertSeverity, CategoryScores } from "@/types/command-center";

export interface TimeSeriesPoint {
  recorded_at: string;
  value: number;
}

export interface ObjectTimeSeries {
  object_id: string;
  object_name: string;
  key: string;
  unit: string | null;
  points: TimeSeriesPoint[];
}

export interface DistributionBucket {
  name: string;
  value: number;
}

export interface CorrelationPoint {
  name: string;
  x: number;
  y: number;
}

export interface AnomalyTimelineEntry {
  id: string;
  kind: "alert" | "event";
  severity: AlertSeverity | null;
  title: string;
  object_name: string | null;
  created_at: string;
}

export interface AnalyticsSummary {
  kpis: CategoryScores;
  machine_efficiency_distribution: DistributionBucket[];
  temperature_vs_efficiency: CorrelationPoint[];
  anomaly_timeline: AnomalyTimelineEntry[];
}
