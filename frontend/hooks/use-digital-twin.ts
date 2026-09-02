"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { EnvironmentSummary } from "@/types/command-center";
import type { EnvironmentDetail, ObjectAIAnalysis, ObjectDetail } from "@/types/digital-twin";

export function useFirstEnvironment() {
  const [data, setData] = useState<EnvironmentDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const environments = await api.get<EnvironmentSummary[]>("/api/v1/environments");
        if (environments.length === 0) {
          if (!cancelled) setError("No environment yet");
          return;
        }
        const detail = await api.get<EnvironmentDetail>(`/api/v1/environments/${environments[0].id}`);
        if (!cancelled) setData(detail);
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
  }, []);

  return { data, error, loading };
}

export function useObjectDetail(objectId: string | null) {
  const [data, setData] = useState<ObjectDetail | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!objectId) return;
    let cancelled = false;

    async function load(id: string) {
      setLoading(true);
      try {
        const res = await api.get<ObjectDetail>(`/api/v1/environments/objects/${id}`);
        if (!cancelled) setData(res);
      } catch {
        if (!cancelled) setData(null);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load(objectId);
    return () => {
      cancelled = true;
    };
  }, [objectId]);

  // Derived rather than reset via an extra setState call: whatever was last
  // fetched is only valid while it's still the selected object.
  return { data: objectId ? data : null, loading: objectId ? loading : false };
}

/** Only fetches once `enabled` (the AI Analysis tab is opened) — never calls
 * the model speculatively for an object nobody asked about. */
export function useObjectAiAnalysis(objectId: string | null, enabled: boolean) {
  const [data, setData] = useState<ObjectAIAnalysis | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!objectId || !enabled) return;
    let cancelled = false;

    async function load(id: string) {
      setLoading(true);
      setData(null);
      try {
        const res = await api.get<ObjectAIAnalysis>(`/api/v1/environments/objects/${id}/ai-analysis`);
        if (!cancelled) setData(res);
      } catch {
        if (!cancelled) setData({ available: false, reason: "Request failed" });
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load(objectId);
    return () => {
      cancelled = true;
    };
  }, [objectId, enabled]);

  return { data: enabled ? data : null, loading: enabled ? loading : false };
}
