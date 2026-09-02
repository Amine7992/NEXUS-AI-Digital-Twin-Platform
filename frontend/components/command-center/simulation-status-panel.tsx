import { FlaskConical } from "lucide-react";
import { Panel } from "@/components/command-center/panel";

export function SimulationStatusPanel({ status }: { status: string }) {
  return (
    <Panel title="Simulation Status" icon={FlaskConical} className="h-full">
      <p className="text-sm text-muted-foreground">{status}</p>
      <p className="mt-2 text-xs text-muted-foreground/70">
        Simulation Lab lands in a later phase — scenarios you run will compare
        here against the current state.
      </p>
    </Panel>
  );
}
