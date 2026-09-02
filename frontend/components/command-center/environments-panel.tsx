import { Boxes } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Panel } from "@/components/command-center/panel";
import type { EnvironmentSummary } from "@/types/command-center";

const TYPE_LABEL: Record<EnvironmentSummary["type"], string> = {
  factory: "Factory",
  hospital: "Hospital",
  university: "University",
  smart_building: "Smart Building",
  data_center: "Data Center",
  laboratory: "Laboratory",
  logistics: "Logistics",
  custom: "Custom",
};

export function EnvironmentsPanel({ environments }: { environments: EnvironmentSummary[] }) {
  return (
    <Panel title="Active Environments" icon={Boxes} className="h-full">
      {environments.length === 0 ? (
        <p className="text-sm text-muted-foreground">No environments yet.</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {environments.map((env) => (
            <li
              key={env.id}
              className="flex items-center justify-between rounded-xl border border-border bg-white/[0.02] p-3"
            >
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium text-foreground">{env.name}</span>
                  {env.is_demo && (
                    <Badge variant="outline" className="text-[10px] tracking-wide">
                      DEMO DATA
                    </Badge>
                  )}
                </div>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {TYPE_LABEL[env.type]} · {env.object_count} objects
                </p>
              </div>
              <span className="size-2 rounded-full bg-status-good shadow-[0_0_6px_1px_var(--status-good)]" />
            </li>
          ))}
        </ul>
      )}
    </Panel>
  );
}
