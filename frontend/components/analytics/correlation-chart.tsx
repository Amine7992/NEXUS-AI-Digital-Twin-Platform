"use client";

import { CartesianGrid, ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis, ZAxis } from "recharts";
import { Radar } from "lucide-react";
import { Panel } from "@/components/command-center/panel";
import type { CorrelationPoint } from "@/types/analytics";

function CorrelationTooltip({ active, payload }: { active?: boolean; payload?: { payload: CorrelationPoint }[] }) {
  if (!active || !payload?.length) return null;
  const { name, x, y } = payload[0].payload;
  return (
    <div className="rounded-lg border border-white/10 bg-black/80 px-3 py-2 text-xs text-white backdrop-blur">
      <div className="mb-1 font-medium">{name}</div>
      <div className="text-white/70">
        {x}°C · <span className="font-medium tabular-nums">{y}%</span> efficiency
      </div>
    </div>
  );
}

export function CorrelationChart({ data }: { data: CorrelationPoint[] }) {
  return (
    <Panel title="Temperature vs. efficiency" icon={Radar} className="h-full">
      {data.length === 0 ? (
        <div className="flex h-56 items-center justify-center text-sm text-muted-foreground">
          No machines yet.
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={220}>
          <ScatterChart margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
            <CartesianGrid stroke="#1a1d29" />
            <XAxis
              type="number"
              dataKey="x"
              name="Temperature"
              unit="°C"
              stroke="#5b6270"
              fontSize={11}
              tickLine={false}
              axisLine={false}
              domain={["dataMin - 2", "dataMax + 2"]}
            />
            <YAxis
              type="number"
              dataKey="y"
              name="Efficiency"
              unit="%"
              stroke="#5b6270"
              fontSize={11}
              tickLine={false}
              axisLine={false}
              width={32}
            />
            <ZAxis range={[80, 80]} />
            <Tooltip content={<CorrelationTooltip />} cursor={{ strokeDasharray: "3 3", stroke: "#2c2c2a" }} />
            <Scatter data={data} fill="#9085e9" />
          </ScatterChart>
        </ResponsiveContainer>
      )}
    </Panel>
  );
}
