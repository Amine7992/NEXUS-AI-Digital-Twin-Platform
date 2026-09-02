"use client";

import { FlaskConical, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ScenarioFormDialog } from "@/components/simulation/scenario-form-dialog";
import { cn } from "@/lib/utils";
import type { ScenarioParameters, SimulationSummary } from "@/types/simulation";

export function ScenarioSidebar({
  scenarios,
  activeId,
  onSelect,
  onDelete,
  onCreate,
}: {
  scenarios: SimulationSummary[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onDelete: (id: string) => void;
  onCreate: (name: string, description: string, parameters: ScenarioParameters) => Promise<unknown>;
}) {
  return (
    <aside className="glass-panel flex w-72 shrink-0 flex-col gap-3 overflow-y-auto rounded-2xl p-4">
      <div className="mb-1 flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
        <FlaskConical className="size-3.5" /> Scenarios
      </div>

      {scenarios.length === 0 && (
        <p className="text-[11px] text-muted-foreground/70">
          No scenarios yet. Create one to explore a &ldquo;what if&rdquo;.
        </p>
      )}

      <ul className="flex flex-col gap-1.5">
        {scenarios.map((s) => (
          <li key={s.id} className="group flex items-center gap-1">
            <button
              type="button"
              onClick={() => onSelect(s.id)}
              className={cn(
                "flex flex-1 flex-col items-start gap-0.5 rounded-lg px-2.5 py-2 text-left text-sm transition-colors",
                activeId === s.id
                  ? "bg-white/[0.06] text-foreground"
                  : "text-muted-foreground hover:bg-white/[0.03] hover:text-foreground"
              )}
            >
              <span className="truncate">{s.name}</span>
              <span className="text-[10px] text-muted-foreground/70">
                {s.latest_result ? s.latest_result.summary : "Not run yet"}
              </span>
            </button>
            <Button
              variant="ghost"
              size="icon-xs"
              className="opacity-0 group-hover:opacity-100"
              onClick={() => onDelete(s.id)}
            >
              <Trash2 className="size-3.5 text-destructive" />
            </Button>
          </li>
        ))}
      </ul>

      <div className="mt-1">
        <ScenarioFormDialog onCreate={onCreate} />
      </div>
    </aside>
  );
}
