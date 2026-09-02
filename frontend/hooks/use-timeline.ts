"use client";

import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";
import { api, ApiError } from "@/lib/api";
import type { TimelineEntry, TimelineKind, TimelineResponse } from "@/types/timeline";
import type { AlertSeverity } from "@/types/command-center";

export interface TimelineFilters {
  environmentId: string | null;
  hours: number | null;
  kind: TimelineKind | null;
  severity: AlertSeverity | null;
}

export function useTimeline(filters: TimelineFilters) {
  const [entries, setEntries] = useState<TimelineEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reloadToken, setReloadToken] = useState(0);

  const reload = useCallback(() => setReloadToken((t) => t + 1), []);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      setLoading(true);
      try {
        const params = new URLSearchParams();
        if (filters.environmentId) params.set("environment_id", filters.environmentId);
        if (filters.hours) params.set("hours", String(filters.hours));
        if (filters.kind) params.set("kind", filters.kind);
        if (filters.severity) params.set("severity", filters.severity);
        const query = params.toString();
        const res = await api.get<TimelineResponse>(`/api/v1/timeline${query ? `?${query}` : ""}`);
        if (!cancelled) {
          setEntries(res.entries);
          setError(null);
        }
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "Failed to load");
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [filters.environmentId, filters.hours, filters.kind, filters.severity, reloadToken]);

  async function resolveAlert(alertId: string) {
    try {
      await api.patch(`/api/v1/timeline/alerts/${alertId}/resolve`);
      reload();
      toast.success("Alert resolved");
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : "Couldn't resolve alert");
    }
  }

  return { entries, loading, error, reload, resolveAlert };
}
