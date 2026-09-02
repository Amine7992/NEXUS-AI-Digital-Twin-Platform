"use client";

import { useEffect } from "react";
import { AlertTriangle } from "lucide-react";
import { Skeleton } from "@/components/ui/skeleton";
import { BuilderSidebar } from "@/components/builder/builder-sidebar";
import { BuilderScene } from "@/components/builder/builder-scene";
import { PropertiesPanel } from "@/components/builder/properties-panel";
import { useEnvironmentEditor, useEnvironmentList } from "@/hooks/use-builder";
import { useBuilderStore } from "@/stores/builder-store";
import type { ObjectType } from "@/types/digital-twin";

export default function BuilderPage() {
  const { environments, loading: listLoading, reload: reloadList } = useEnvironmentList();
  const environmentId = useBuilderStore((s) => s.environmentId);
  const selectedId = useBuilderStore((s) => s.selectedId);
  const hoveredId = useBuilderStore((s) => s.hoveredId);
  const setEnvironmentId = useBuilderStore((s) => s.setEnvironmentId);
  const select = useBuilderStore((s) => s.select);
  const hover = useBuilderStore((s) => s.hover);

  const {
    environment,
    loading: envLoading,
    error,
    reload,
    addObject,
    patchObject,
    removeObject,
  } = useEnvironmentEditor(environmentId);

  // Default to the first environment once the list arrives.
  useEffect(() => {
    if (!environmentId && environments.length > 0) {
      setEnvironmentId(environments[0].id);
    }
  }, [environmentId, environments, setEnvironmentId]);

  function handleAddObject(type: ObjectType) {
    const jitter = () => Math.round((Math.random() - 0.5) * 4 * 10) / 10;
    addObject({ name: `New ${type}`, type, position_x: jitter(), position_z: jitter() });
  }

  const selectedObject = environment?.objects.find((o) => o.id === selectedId) ?? null;

  return (
    <main className="flex flex-1 gap-4 overflow-hidden p-4 sm:p-6">
      <BuilderSidebar
        environments={environments}
        activeId={environmentId}
        onSelect={setEnvironmentId}
        onCreated={(id) => {
          reloadList();
          setEnvironmentId(id);
        }}
        onDeleted={() => {
          reloadList();
          setEnvironmentId(null);
        }}
        onAddObject={handleAddObject}
        canAddObject={!!environmentId}
        onImported={reload}
      />

      <div className="relative flex-1 overflow-hidden rounded-2xl">
        {listLoading || envLoading ? (
          <Skeleton className="absolute inset-0" />
        ) : error ? (
          <div className="glass-panel absolute inset-0 flex items-center justify-center gap-3 p-6 text-sm text-muted-foreground">
            <AlertTriangle className="size-5 shrink-0 text-status-critical" />
            Couldn&apos;t load this environment ({error}).
          </div>
        ) : environment ? (
          <div className="absolute inset-0">
            <BuilderScene
              objects={environment.objects}
              selectedId={selectedId}
              hoveredId={hoveredId}
              onSelect={select}
              onHover={hover}
            />
          </div>
        ) : (
          <div className="glass-panel absolute inset-0 flex items-center justify-center p-6 text-sm text-muted-foreground">
            Select or create an environment to start building.
          </div>
        )}
      </div>

      {environment && selectedObject && (
        <PropertiesPanel
          key={selectedObject.id}
          objects={environment.objects}
          selected={selectedObject}
          onUpdate={(payload) => patchObject(selectedObject.id, payload)}
          onDelete={() => {
            removeObject(selectedObject.id);
            select(null);
          }}
          onClose={() => select(null)}
        />
      )}
    </main>
  );
}
