import { AlertTriangle, Ban, Info } from "lucide-react";
import { Panel } from "@/components/command-center/panel";
import type { AlertSeverity, AlertSummary } from "@/types/command-center";

const SEVERITY_STYLE: Record<AlertSeverity, { icon: typeof Info; color: string; label: string }> = {
  critical: { icon: Ban, color: "text-status-critical", label: "Critical" },
  warning: { icon: AlertTriangle, color: "text-status-warning", label: "Warning" },
  info: { icon: Info, color: "text-muted-foreground", label: "Info" },
};

export function AlertsPanel({ alerts }: { alerts: AlertSummary[] }) {
  return (
    <Panel title="Critical Alerts" icon={AlertTriangle} className="h-full">
      {alerts.length === 0 ? (
        <p className="text-sm text-muted-foreground">No active alerts.</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {alerts.map((alert) => {
            const style = SEVERITY_STYLE[alert.severity];
            const Icon = style.icon;
            return (
              <li key={alert.id} className="flex gap-3 rounded-xl border border-border bg-white/[0.02] p-3">
                <Icon className={`mt-0.5 size-4 shrink-0 ${style.color}`} strokeWidth={1.75} />
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium text-foreground">{alert.title}</span>
                  </div>
                  <p className="mt-0.5 text-xs text-muted-foreground">{alert.description}</p>
                  <p className="mt-1 text-[11px] text-muted-foreground/70">{alert.environment_name}</p>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </Panel>
  );
}
