import type { AlertSeverity } from "@/types/command-center";

export type TimelineKind = "alert" | "event";

export interface TimelineEntry {
  id: string;
  kind: TimelineKind;
  severity: AlertSeverity | null;
  title: string;
  description: string;
  environment_id: string;
  environment_name: string;
  object_name: string | null;
  is_resolved: boolean | null;
  created_at: string;
}

export interface TimelineResponse {
  entries: TimelineEntry[];
}
