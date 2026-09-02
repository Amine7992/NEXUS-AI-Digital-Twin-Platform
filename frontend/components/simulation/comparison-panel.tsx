"use client";

import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Play, Zap } from "lucide-react";
import { Panel } from "@/components/command-center/panel";
import { Button } from "@/components/ui/button";
import { AnimatedNumber } from "@/components/ui/animated-number";
import type { CategoryOutcome, SimulationDetail } from "@/types/simulation";

const CATEGORY_LABELS: { key: keyof Omit<CategoryOutcome, "system_health">; label: string }[] = [
  { key: "production", label: "Production" },
  { key: "quality", label: "Quality" },
  { key: "energy", label: "Energy" },
  { key: "machines", label: "Machines" },
];

function toChartData(result: SimulationDetail["latest_result"]) {
  if (!result) return [];
  return [
    ...CATEGORY_LABELS.map(({ key, label }) => ({
      name: label,
      baseline: result.baseline[key] ?? 0,
      simulated: result.simulated[key] ?? 0,
    })),
    {
      name: "System health",
      baseline: result.baseline.system_health ?? 0,
      simulated: result.simulated.system_health ?? 0,
    },
  ];
}

export function ComparisonPanel({
  simulation,
  running,
  onRun,
}: {
  simulation: SimulationDetail | null;
  running: boolean;
  onRun: () => void;
}) {
  if (!simulation) {
    return (
      <Panel title="Comparison" icon={Zap} className="h-full">
        <div className="flex h-64 items-center justify-center text-sm text-muted-foreground">
          Select or create a scenario to see a before/after comparison.
        </div>
      </Panel>
    );
  }

  const result = simulation.latest_result;
  const chartData = toChartData(result);

  return (
    <div className="flex flex-col gap-5">
      <Panel
        title={simulation.name}
        icon={Zap}
        action={
          <Button size="sm" onClick={onRun} disabled={running}>
            <Play className="size-3.5" />
            {running ? "Running…" : result ? "Re-run" : "Run simulation"}
          </Button>
        }
      >
        {simulation.description && (
          <p className="mb-4 text-sm text-muted-foreground">{simulation.description}</p>
        )}

        {!result ? (
          <div className="flex h-56 items-center justify-center text-sm text-muted-foreground">
            Not run yet — click Run simulation to see the estimated outcome.
          </div>
        ) : (
          <>
            <div className="mb-4 grid grid-cols-3 gap-3">
              <div className="glass-panel rounded-xl p-3">
                <div className="text-[11px] text-muted-foreground">Throughput</div>
                <div className="mt-0.5 text-lg font-semibold text-foreground">
                  <AnimatedNumber value={result.throughput_multiplier} decimals={2} suffix="x" />
                </div>
              </div>
              <div className="glass-panel rounded-xl p-3">
                <div className="text-[11px] text-muted-foreground">Energy consumption</div>
                <div className="mt-0.5 text-lg font-semibold text-foreground">
                  <AnimatedNumber value={result.energy_multiplier} decimals={2} suffix="x" />
                </div>
              </div>
              <div className="glass-panel rounded-xl p-3">
                <div className="text-[11px] text-muted-foreground">Est. cost delta</div>
                <div className="mt-0.5 text-lg font-semibold text-foreground">
                  <AnimatedNumber value={result.estimated_cost_delta_pct} decimals={1} suffix="%" />
                </div>
              </div>
            </div>

            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={chartData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }} barCategoryGap="25%">
                <CartesianGrid stroke="#1a1d29" vertical={false} />
                <XAxis dataKey="name" stroke="#5b6270" fontSize={11} tickLine={false} axisLine={false} />
                <YAxis
                  stroke="#5b6270"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                  width={32}
                  domain={[0, 100]}
                />
                <Tooltip
                  contentStyle={{
                    background: "rgba(0,0,0,0.8)",
                    border: "1px solid rgba(255,255,255,0.1)",
                    borderRadius: 8,
                    fontSize: 12,
                  }}
                />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="baseline" name="Baseline" fill="#5b6270" radius={[4, 4, 0, 0]} maxBarSize={24} />
                <Bar dataKey="simulated" name="Simulated" fill="#3987e5" radius={[4, 4, 0, 0]} maxBarSize={24} />
              </BarChart>
            </ResponsiveContainer>

            <p className="mt-4 text-sm text-foreground/90">{result.summary}</p>
          </>
        )}
      </Panel>
    </div>
  );
}
