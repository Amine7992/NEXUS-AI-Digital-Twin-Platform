export type EnvironmentType =
  | "factory"
  | "hospital"
  | "university"
  | "smart_building"
  | "data_center"
  | "laboratory"
  | "logistics"
  | "custom";

export type AlertSeverity = "info" | "warning" | "critical";

export interface EnvironmentSummary {
  id: string;
  name: string;
  type: EnvironmentType;
  is_demo: boolean;
  object_count: number;
}

export interface AlertSummary {
  id: string;
  severity: AlertSeverity;
  title: string;
  description: string;
  environment_name: string;
  created_at: string;
}

export interface EventSummary {
  id: string;
  title: string;
  environment_name: string;
  created_at: string;
}

export interface CategoryScores {
  system_health: number | null;
  production: number | null;
  quality: number | null;
  energy: number | null;
  machines: number | null;
}

export interface CommandCenterOverview {
  scores: CategoryScores;
  environments: EnvironmentSummary[];
  alerts: AlertSummary[];
  events: EventSummary[];
  simulation_status: string;
}

export interface AIInsightResponse {
  available: boolean;
  content?: string | null;
  provider?: string | null;
  reason?: string | null;
}
