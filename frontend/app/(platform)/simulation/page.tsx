"use client";

import { useState } from "react";
import { AlertTriangle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { ScenarioSidebar } from "@/components/simulation/scenario-sidebar";
import { ComparisonPanel } from "@/components/simulation/comparison-panel";
import { useFirstEnvironment } from "@/hooks/use-digital-twin";
import { useSimulationDetail, useSimulations } from "@/hooks/use-simulation";

export default function SimulationPage() {
  const { data: environment, error: envError, loading: envLoading } = useFirstEnvironment();
  const { simulations, loading: simsLoading, createScenario, deleteScenario } = useSimulations(
    environment?.id ?? null
  );
  // Selection is user-driven; when nothing has been explicitly selected yet
  // (or the selection was just deleted), fall back to the first scenario —
  // derived at render time rather than synced via an effect + setState.
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const activeId = simulations.some((s) => s.id === selectedId) ? selectedId : (simulations[0]?.id ?? null);
  const { data: detail, running, run } = useSimulationDetail(activeId);

  async function handleDelete(id: string) {
    await deleteScenario(id);
    if (activeId === id) setSelectedId(null);
  }

  const loading = envLoading || simsLoading;
  const error = envError;

  return (
    <main className="flex flex-1 flex-col gap-5 p-6 sm:p-8">
      <div>
        <div className="flex items-center gap-2">
          <span className="text-xs font-medium tracking-[0.2em] text-muted-foreground">SIMULATION LAB</span>
          {environment?.is_demo && (
            <Badge variant="outline" className="text-[10px] tracking-wide">
              DEMO DATA
            </Badge>
          )}
        </div>
        <h1 className="mt-1 text-2xl font-semibold text-foreground">
          {environment ? environment.name : "What-if scenarios"}
        </h1>
        <p className="mt-1 max-w-2xl text-sm text-muted-foreground">
          A deterministic, rule-based estimate of how parameter changes ripple through production,
          quality, energy and machine health — not a physics engine or a trained model.
        </p>
      </div>

      {loading && (
        <div className="flex gap-5">
          <Skeleton className="h-96 w-72 shrink-0 rounded-2xl" />
          <Skeleton className="h-96 flex-1 rounded-2xl" />
        </div>
      )}

      {!loading && error && (
        <div className="glass-panel flex items-center gap-3 rounded-2xl p-6 text-sm text-muted-foreground">
          <AlertTriangle className="size-5 shrink-0 text-status-critical" />
          Couldn&apos;t load Simulation Lab ({error}). Is the backend running?
        </div>
      )}

      {!loading && environment && (
        <div className="flex flex-1 gap-5">
          <ScenarioSidebar
            scenarios={simulations}
            activeId={activeId}
            onSelect={setSelectedId}
            onDelete={handleDelete}
            onCreate={async (name, description, parameters) => {
              const created = await createScenario(name, description, parameters);
              if (created) setSelectedId(created.id);
              return created;
            }}
          />
          <div className="flex-1">
            <ComparisonPanel simulation={detail} running={running} onRun={run} />
          </div>
        </div>
      )}
    </main>
  );
}
