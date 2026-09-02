"use client";

import { AlertTriangle, Ban, Check, Info, History } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import type { AlertSeverity } from "@/types/command-center";
import type { TimelineEntry } from "@/types/timeline";

const SEVERITY_STYLE: Record<AlertSeverity, { icon: typeof Info; color: string }> = {
  critical: { icon: Ban, color: "text-status-critical" },
  warning: { icon: AlertTriangle, color: "text-status-warning" },
  info: { icon: Info, color: "text-muted-foreground" },
};

function formatTimestamp(iso: string) {
  return new Date(iso).toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function TimelineList({
  entries,
  onResolve,
}: {
  entries: TimelineEntry[];
  onResolve: (alertId: string) => void;
}) {
  if (entries.length === 0) {
    return (
      <div className="glass-panel flex h-64 items-center justify-center rounded-2xl text-sm text-muted-foreground">
        Nothing matches these filters.
      </div>
    );
  }

  return (
    <ol className="relative flex flex-col gap-3 border-l border-border pl-5">
      {entries.map((entry) => {
        const style = entry.kind === "alert" && entry.severity ? SEVERITY_STYLE[entry.severity] : null;
        const Icon = style?.icon ?? History;
        return (
          <li key={`${entry.kind}-${entry.id}`} className="glass-panel relative rounded-xl p-3.5">
            <span
              className={`absolute top-4 -left-[27px] flex size-3.5 items-center justify-center rounded-full bg-background ${style?.color ?? "text-muted-foreground"}`}
            >
              <Icon className="size-3.5" strokeWidth={1.75} />
            </span>
            <div className="flex items-start justify-between gap-3">
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium text-foreground">{entry.title}</span>
                  {entry.kind === "alert" && entry.is_resolved && (
                    <Badge variant="outline" className="text-[10px] text-status-operational">
                      Resolved
                    </Badge>
                  )}
                </div>
                {entry.description && (
                  <p className="mt-0.5 text-xs text-muted-foreground">{entry.description}</p>
                )}
                <p className="mt-1 text-[11px] text-muted-foreground/70">
                  {entry.environment_name}
                  {entry.object_name ? ` · ${entry.object_name}` : ""}
                </p>
              </div>
              <div className="flex shrink-0 flex-col items-end gap-1.5">
                <span className="text-xs text-muted-foreground">{formatTimestamp(entry.created_at)}</span>
                {entry.kind === "alert" && !entry.is_resolved && (
                  <Button variant="outline" size="xs" onClick={() => onResolve(entry.id)}>
                    <Check className="size-3" />
                    Resolve
                  </Button>
                )}
              </div>
            </div>
          </li>
        );
      })}
    </ol>
  );
}
