import { AlertTriangle, Ban, Info, History } from "lucide-react";
import { Panel } from "@/components/command-center/panel";
import type { AlertSeverity } from "@/types/command-center";
import type { AnomalyTimelineEntry } from "@/types/analytics";

const SEVERITY_STYLE: Record<AlertSeverity, { icon: typeof Info; color: string }> = {
  critical: { icon: Ban, color: "text-status-critical" },
  warning: { icon: AlertTriangle, color: "text-status-warning" },
  info: { icon: Info, color: "text-muted-foreground" },
};

function relativeTime(iso: string) {
  const minutes = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.round(hours / 24)}d ago`;
}

export function AnomalyTimeline({ entries }: { entries: AnomalyTimelineEntry[] }) {
  return (
    <Panel title="Anomaly timeline" icon={History} className="h-full">
      {entries.length === 0 ? (
        <p className="text-sm text-muted-foreground">Nothing to show.</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {entries.map((entry) => {
            const style = entry.severity ? SEVERITY_STYLE[entry.severity] : SEVERITY_STYLE.info;
            const Icon = style.icon;
            return (
              <li key={`${entry.kind}-${entry.id}`} className="flex items-start gap-2.5 text-sm">
                <Icon className={`mt-0.5 size-3.5 shrink-0 ${style.color}`} strokeWidth={1.75} />
                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="truncate text-foreground/90">{entry.title}</span>
                    <span className="shrink-0 text-xs text-muted-foreground">
                      {relativeTime(entry.created_at)}
                    </span>
                  </div>
                  {entry.object_name && (
                    <div className="text-xs text-muted-foreground">{entry.object_name}</div>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </Panel>
  );
}
