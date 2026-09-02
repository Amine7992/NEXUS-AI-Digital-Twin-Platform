import Link from "next/link";
import { FlaskConical } from "lucide-react";
import { Panel } from "@/components/command-center/panel";

export function SimulationStatusPanel({ status }: { status: string }) {
  return (
    <Panel title="Simulation Status" icon={FlaskConical} className="h-full">
      <p className="text-sm text-muted-foreground">{status}</p>
      <Link href="/simulation" className="mt-2 inline-block text-xs text-primary hover:underline">
        Open Simulation Lab →
      </Link>
    </Panel>
  );
}
