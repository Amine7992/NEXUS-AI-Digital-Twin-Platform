"use client";

import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";
import { api, ApiError } from "@/lib/api";
import type { EnvironmentSummary } from "@/types/command-center";
import type { EnvironmentDetail, EnvironmentObjectNode } from "@/types/digital-twin";
import type {
  EnvironmentCreatePayload,
  EnvironmentObjectCreatePayload,
  EnvironmentObjectUpdatePayload,
} from "@/types/builder";

export function useEnvironmentList() {
  const [environments, setEnvironments] = useState<EnvironmentSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [reloadToken, setReloadToken] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      setLoading(true);
      try {
        const res = await api.get<EnvironmentSummary[]>("/api/v1/environments");
        if (!cancelled) setEnvironments(res);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [reloadToken]);

  const reload = useCallback(() => setReloadToken((t) => t + 1), []);

  return { environments, loading, reload };
}

export function useEnvironmentEditor(environmentId: string | null) {
  const [environment, setEnvironment] = useState<EnvironmentDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    if (!environmentId) return;
    setLoading(true);
    try {
      const res = await api.get<EnvironmentDetail>(`/api/v1/environments/${environmentId}`);
      setEnvironment(res);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load");
    } finally {
      setLoading(false);
    }
  }, [environmentId]);

  useEffect(() => {
    if (!environmentId) return;
    let cancelled = false;

    async function load(id: string) {
      setLoading(true);
      try {
        const res = await api.get<EnvironmentDetail>(`/api/v1/environments/${id}`);
        if (!cancelled) {
          setEnvironment(res);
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

  async function addObject(payload: EnvironmentObjectCreatePayload) {
    if (!environmentId) return;
    try {
      const created = await api.post<EnvironmentObjectNode>(
        `/api/v1/environments/${environmentId}/objects`,
        payload
      );
      await reload();
      toast.success(`${created.name} added`);
      return created;
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : "Couldn't add object");
    }
  }

  async function patchObject(objectId: string, payload: EnvironmentObjectUpdatePayload) {
    try {
      const updated = await api.patch<EnvironmentObjectNode>(
        `/api/v1/environments/objects/${objectId}`,
        payload
      );
      await reload();
      return updated;
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : "Couldn't update object");
    }
  }

  async function removeObject(objectId: string) {
    try {
      await api.delete(`/api/v1/environments/objects/${objectId}`);
      await reload();
      toast.success("Object deleted");
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : "Couldn't delete object");
    }
  }

  return { environment, loading, error, reload, addObject, patchObject, removeObject };
}

export async function createEnvironment(payload: EnvironmentCreatePayload) {
  try {
    const env = await api.post<EnvironmentDetail>("/api/v1/environments", payload);
    toast.success(`${env.name} created`);
    return env;
  } catch (err) {
    toast.error(err instanceof ApiError ? err.message : "Couldn't create environment");
    return null;
  }
}

export async function deleteEnvironment(environmentId: string) {
  try {
    await api.delete(`/api/v1/environments/${environmentId}`);
    toast.success("Environment deleted");
    return true;
  } catch (err) {
    toast.error(err instanceof ApiError ? err.message : "Couldn't delete environment");
    return false;
  }
}
