"use client";

import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import type { EnvironmentSummary, AlertSeverity } from "@/types/command-center";
import type { TimelineKind } from "@/types/timeline";

const RANGE_OPTIONS = [
  { value: "24", label: "Last 24h" },
  { value: "168", label: "Last 7 days" },
  { value: "720", label: "Last 30 days" },
  { value: "all", label: "All time" },
];

export function TimelineFilters({
  environments,
  environmentId,
  hours,
  kind,
  severity,
  onEnvironmentChange,
  onHoursChange,
  onKindChange,
  onSeverityChange,
}: {
  environments: EnvironmentSummary[];
  environmentId: string | null;
  hours: number | null;
  kind: TimelineKind | null;
  severity: AlertSeverity | null;
  onEnvironmentChange: (id: string | null) => void;
  onHoursChange: (hours: number | null) => void;
  onKindChange: (kind: TimelineKind | null) => void;
  onSeverityChange: (severity: AlertSeverity | null) => void;
}) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <Select
        value={environmentId ?? "all"}
        onValueChange={(v) => onEnvironmentChange(v === "all" ? null : v)}
      >
        <SelectTrigger size="sm">
          <SelectValue placeholder="All environments" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">All environments</SelectItem>
          {environments.map((env) => (
            <SelectItem key={env.id} value={env.id}>
              {env.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <Select
        value={hours ? String(hours) : "all"}
        onValueChange={(v) => onHoursChange(v === "all" ? null : Number(v))}
      >
        <SelectTrigger size="sm">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {RANGE_OPTIONS.map((opt) => (
            <SelectItem key={opt.value} value={opt.value}>
              {opt.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <Select value={kind ?? "all"} onValueChange={(v) => onKindChange(v === "all" ? null : (v as TimelineKind))}>
        <SelectTrigger size="sm">
          <SelectValue placeholder="All types" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">All types</SelectItem>
          <SelectItem value="alert">Alerts</SelectItem>
          <SelectItem value="event">Events</SelectItem>
        </SelectContent>
      </Select>

      <Select
        value={severity ?? "all"}
        onValueChange={(v) => onSeverityChange(v === "all" ? null : (v as AlertSeverity))}
      >
        <SelectTrigger size="sm">
          <SelectValue placeholder="All severities" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">All severities</SelectItem>
          <SelectItem value="critical">Critical</SelectItem>
          <SelectItem value="warning">Warning</SelectItem>
          <SelectItem value="info">Info</SelectItem>
        </SelectContent>
      </Select>
    </div>
  );
}
