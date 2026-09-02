"use client";

import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { BarChart3 } from "lucide-react";
import { Panel } from "@/components/command-center/panel";
import type { DistributionBucket } from "@/types/analytics";

function DistributionTooltip({
  active,
  payload,
}: {
  active?: boolean;
  payload?: { payload: DistributionBucket }[];
}) {
  if (!active || !payload?.length) return null;
  const { name, value } = payload[0].payload;
  return (
    <div className="rounded-lg border border-white/10 bg-black/80 px-3 py-2 text-xs text-white backdrop-blur">
      <span className="font-medium tabular-nums">{value}%</span>{" "}
      <span className="text-white/60">{name}</span>
    </div>
  );
}

export function DistributionChart({ data }: { data: DistributionBucket[] }) {
  return (
    <Panel title="Machine efficiency" icon={BarChart3} className="h-full">
      {data.length === 0 ? (
        <div className="flex h-56 items-center justify-center text-sm text-muted-foreground">
          No machines yet.
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={data} margin={{ top: 4, right: 8, left: 0, bottom: 0 }} barCategoryGap="30%">
            <CartesianGrid stroke="#1a1d29" vertical={false} />
            <XAxis dataKey="name" stroke="#5b6270" fontSize={11} tickLine={false} axisLine={false} />
            <YAxis stroke="#5b6270" fontSize={11} tickLine={false} axisLine={false} width={32} domain={[0, 100]} />
            <Tooltip content={<DistributionTooltip />} cursor={{ fill: "rgba(255,255,255,0.03)" }} />
            <Bar dataKey="value" fill="#3987e5" radius={[4, 4, 0, 0]} maxBarSize={24} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </Panel>
  );
}
