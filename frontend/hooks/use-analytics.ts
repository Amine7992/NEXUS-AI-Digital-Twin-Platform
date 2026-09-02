"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { AnalyticsSummary, ObjectTimeSeries } from "@/types/analytics";

export function useAnalyticsSummary(environmentId: string | null) {
  const [data, setData] = useState<AnalyticsSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!environmentId) return;
    let cancelled = false;

    async function load(id: string) {
      setLoading(true);
      try {
        const res = await api.get<AnalyticsSummary>(`/api/v1/analytics/environments/${id}/summary`);
        if (!cancelled) {
          setData(res);
          setError(null);
        }
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "Failed to load");
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load(environmentId);
    return () => {
      cancelled = true;
    };
  }, [environmentId]);

  return { data: environmentId ? data : null, loading: environmentId ? loading : false, error };
}

export function useObjectSeries(objectId: string | null, metricKey: string | null, hours: number) {
  const [data, setData] = useState<ObjectTimeSeries | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!objectId || !metricKey) return;
    let cancelled = false;

    async function load(id: string, key: string) {
      setLoading(true);
      try {
        const res = await api.get<ObjectTimeSeries>(
          `/api/v1/analytics/objects/${id}/series/${key}?hours=${hours}`
        );
        if (!cancelled) setData(res);
      } catch {
        if (!cancelled) setData(null);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load(objectId, metricKey);
    return () => {
      cancelled = true;
    };
  }, [objectId, metricKey, hours]);

  return { data: objectId && metricKey ? data : null, loading: objectId && metricKey ? loading : false };
}
