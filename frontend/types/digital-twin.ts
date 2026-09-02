import type { AlertSeverity, EnvironmentType } from "@/types/command-center";

export type ObjectType =
  | "machine"
  | "room"
  | "sensor"
  | "vehicle"
  | "server"
  | "equipment"
  | "person"
  | "storage"
  | "custom";

export type ObjectStatus = "operational" | "warning" | "critical" | "offline";

export interface EnvironmentObjectNode {
  id: string;
  parent_id: string | null;
  name: string;
  type: ObjectType;
  status: ObjectStatus;
  position_x: number;
  position_y: number;
  position_z: number;
}

export interface EnvironmentDetail {
  id: string;
  name: string;
  type: EnvironmentType;
  is_demo: boolean;
  objects: EnvironmentObjectNode[];
}

export interface ObjectMetricValue {
  key: string;
  value: number;
  unit: string | null;
  recorded_at: string;
}

export interface ObjectAlertSummary {
  id: string;
  severity: AlertSeverity;
  title: string;
  description: string;
  created_at: string;
}

export interface ObjectEventSummary {
  id: string;
  title: string;
  created_at: string;
}

export interface ObjectDetail {
  id: string;
  name: string;
  type: ObjectType;
  status: ObjectStatus;
  parent_id: string | null;
  metrics: ObjectMetricValue[];
  alerts: ObjectAlertSummary[];
  events: ObjectEventSummary[];
}

export interface ObjectAIAnalysis {
  available: boolean;
  content?: string | null;
  provider?: string | null;
  reason?: string | null;
}
