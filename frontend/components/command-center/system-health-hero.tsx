import { AnimatedNumber } from "@/components/ui/animated-number";
import { HealthOrb } from "@/components/command-center/health-orb";
import type { CategoryScores } from "@/types/command-center";

const KPIS: { key: keyof Omit<CategoryScores, "system_health">; label: string }[] = [
  { key: "production", label: "Production" },
  { key: "quality", label: "Quality" },
  { key: "energy", label: "Energy" },
  { key: "machines", label: "Machines" },
];

export function SystemHealthHero({ scores }: { scores: CategoryScores }) {
  const health = scores.system_health ?? 0;

  return (
    <div className="glass-panel grid grid-cols-1 gap-8 rounded-2xl p-6 sm:p-8 lg:grid-cols-[minmax(0,1fr)_auto]">
      <div className="flex flex-col justify-center">
        <span className="text-xs font-medium tracking-[0.2em] text-muted-foreground">
          SYSTEM HEALTH
        </span>
        <div className="mt-2 text-6xl font-semibold text-foreground sm:text-7xl">
          <AnimatedNumber value={health} suffix="%" />
        </div>

        <div className="mt-8 grid grid-cols-2 gap-4 sm:grid-cols-4">
          {KPIS.map(({ key, label }) => {
            const value = scores[key];
            return (
              <div key={key} className="rounded-xl border border-border bg-white/[0.02] p-4">
                <div className="text-xs text-muted-foreground">{label}</div>
                <div className="mt-1 text-xl font-semibold text-foreground">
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
      </div>

      <div className="size-40 self-center justify-self-center sm:size-48">
        <HealthOrb score={health} />
      </div>
    </div>
  );
}
