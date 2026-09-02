import { AnimatedNumber } from "@/components/ui/animated-number";
import type { CategoryScores } from "@/types/command-center";

const TILES: { key: keyof CategoryScores; label: string }[] = [
  { key: "system_health", label: "System health" },
  { key: "production", label: "Production" },
  { key: "quality", label: "Quality" },
  { key: "energy", label: "Energy" },
  { key: "machines", label: "Machines" },
];

export function KpiRow({ kpis }: { kpis: CategoryScores }) {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
      {TILES.map(({ key, label }) => {
        const value = kpis[key];
        return (
          <div key={key} className="glass-panel rounded-2xl p-4">
            <div className="text-xs text-muted-foreground">{label}</div>
            <div className="mt-1 text-2xl font-semibold text-foreground">
              {value === null ? (
                <span className="text-muted-foreground">—</span>
              ) : (
                <AnimatedNumber value={value} suffix="%" />
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
