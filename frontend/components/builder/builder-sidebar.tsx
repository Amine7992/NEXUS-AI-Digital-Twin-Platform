"use client";

import { Boxes, Trash2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ObjectPalette } from "@/components/builder/object-palette";
import { NewEnvironmentDialog } from "@/components/builder/new-environment-dialog";
import { ImportDataDialog } from "@/components/builder/import-data-dialog";
import { deleteEnvironment } from "@/hooks/use-builder";
import { cn } from "@/lib/utils";
import type { EnvironmentSummary } from "@/types/command-center";
import type { ObjectType } from "@/types/digital-twin";

export function BuilderSidebar({
  environments,
  activeId,
  onSelect,
  onCreated,
  onDeleted,
  onAddObject,
  canAddObject,
  onImported,
}: {
  environments: EnvironmentSummary[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onCreated: (id: string) => void;
  onDeleted: () => void;
  onAddObject: (type: ObjectType) => void;
  canAddObject: boolean;
  onImported: () => void;
}) {
  async function handleDelete(id: string) {
    const ok = await deleteEnvironment(id);
    if (ok) onDeleted();
  }

  return (
    <aside className="glass-panel flex w-72 shrink-0 flex-col gap-5 overflow-y-auto rounded-2xl p-4">
      <div>
        <div className="mb-2 flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
          <Boxes className="size-3.5" /> Environments
        </div>
        <ul className="flex flex-col gap-1.5">
          {environments.map((env) => (
            <li key={env.id} className="group flex items-center gap-1">
              <button
                type="button"
                onClick={() => onSelect(env.id)}
                className={cn(
                  "flex flex-1 items-center justify-between rounded-lg px-2.5 py-2 text-left text-sm transition-colors",
                  activeId === env.id
                    ? "bg-white/[0.06] text-foreground"
                    : "text-muted-foreground hover:bg-white/[0.03] hover:text-foreground"
                )}
              >
                <span className="truncate">{env.name}</span>
                {env.is_demo && (
                  <Badge variant="outline" className="ml-2 shrink-0 text-[9px]">
                    DEMO
                  </Badge>
                )}
              </button>
              {!env.is_demo && (
                <Button
                  variant="ghost"
                  size="icon-xs"
                  className="opacity-0 group-hover:opacity-100"
                  onClick={() => handleDelete(env.id)}
                >
                  <Trash2 className="size-3.5 text-destructive" />
                </Button>
              )}
            </li>
          ))}
        </ul>
        <div className="mt-2">
          <NewEnvironmentDialog onCreated={onCreated} />
        </div>
      </div>

      <div className="border-t border-border pt-4">
        <div className="mb-2 text-xs font-medium text-muted-foreground">Add object</div>
        <ObjectPalette onAdd={onAddObject} disabled={!canAddObject} />
        {!canAddObject && (
          <p className="mt-2 text-[11px] text-muted-foreground/70">Select an environment first.</p>
        )}
      </div>

      <div className="border-t border-border pt-4">
        <div className="mb-2 text-xs font-medium text-muted-foreground">Data</div>
        <ImportDataDialog environmentId={activeId} disabled={!canAddObject} onImported={onImported} />
      </div>
    </aside>
  );
}
