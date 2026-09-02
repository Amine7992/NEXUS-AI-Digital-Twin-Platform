"use client";

import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";
import { api, ApiError } from "@/lib/api";
import type { ScenarioParameters, SimulationDetail, SimulationSummary } from "@/types/simulation";

export function useSimulations(environmentId: string | null) {
  const [simulations, setSimulations] = useState<SimulationSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [reloadToken, setReloadToken] = useState(0);

  const reload = useCallback(() => setReloadToken((t) => t + 1), []);

  useEffect(() => {
    if (!environmentId) return;
    let cancelled = false;

    async function load(id: string) {
      setLoading(true);
      try {
        const res = await api.get<SimulationSummary[]>(`/api/v1/environments/${id}/simulations`);
        if (!cancelled) setSimulations(res);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load(environmentId);
    return () => {
      cancelled = true;
    };
  }, [environmentId, reloadToken]);

  async function createScenario(name: string, description: string, parameters: ScenarioParameters) {
    if (!environmentId) return;
    try {
      const created = await api.post<SimulationSummary>(`/api/v1/environments/${environmentId}/simulations`, {
        name,
        description,
        parameters,
      });
      reload();
      toast.success(`${created.name} created`);
      return created;
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : "Couldn't create scenario");
    }
  }

  async function deleteScenario(simulationId: string) {
    try {
      await api.delete(`/api/v1/simulations/${simulationId}`);
      reload();
      toast.success("Scenario deleted");
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : "Couldn't delete scenario");
    }
  }

  return {
    simulations: environmentId ? simulations : [],
    loading: environmentId ? loading : false,
    reload,
    createScenario,
    deleteScenario,
  };
}

export function useSimulationDetail(simulationId: string | null) {
  const [data, setData] = useState<SimulationDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [running, setRunning] = useState(false);
  const [reloadToken, setReloadToken] = useState(0);
  const reload = useCallback(() => setReloadToken((t) => t + 1), []);

  useEffect(() => {
    if (!simulationId) return;
    let cancelled = false;

    async function load(id: string) {
      setLoading(true);
      try {
        const res = await api.get<SimulationDetail>(`/api/v1/simulations/${id}`);
        if (!cancelled) setData(res);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load(simulationId);
    return () => {
      cancelled = true;
    };
  }, [simulationId, reloadToken]);

  async function run() {
    if (!simulationId) return;
    setRunning(true);
    try {
      await api.post(`/api/v1/simulations/${simulationId}/run`);
      reload();
      toast.success("Simulation run complete");
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : "Simulation run failed");
    } finally {
      setRunning(false);
    }
  }

  return { data: simulationId ? data : null, loading, running, run, reload };
}
