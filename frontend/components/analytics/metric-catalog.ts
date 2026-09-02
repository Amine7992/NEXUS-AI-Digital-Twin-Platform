import type { ObjectType } from "@/types/digital-twin";

export interface MetricOption {
  key: string;
  label: string;
  unit: string;
}

/** Which metric keys exist for each object type in the demo seed — keeps the
 * trend chart's selectors from offering combinations with no data. */
export const KEYS_BY_TYPE: Partial<Record<ObjectType, MetricOption[]>> = {
  machine: [
    { key: "efficiency", label: "Efficiency", unit: "%" },
    { key: "temperature", label: "Temperature", unit: "°C" },
  ],
  equipment: [{ key: "score", label: "Score", unit: "%" }],
  sensor: [{ key: "signal_strength", label: "Signal strength", unit: "%" }],
};

export function metricOptionsFor(type: ObjectType): MetricOption[] {
  return KEYS_BY_TYPE[type] ?? [];
}
