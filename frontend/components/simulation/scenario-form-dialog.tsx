"use client";

import { useState } from "react";
import { Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { DEFAULT_SCENARIO_PARAMETERS, type ScenarioParameters } from "@/types/simulation";

const PARAM_FIELDS: { key: keyof ScenarioParameters; label: string; hint: string }[] = [
  {
    key: "production_speed_delta_pct",
    label: "Production speed",
    hint: "Line/throughput speed vs. today",
  },
  { key: "staffing_delta_pct", label: "Staffing", hint: "Headcount on shift vs. today" },
  {
    key: "maintenance_frequency_delta_pct",
    label: "Maintenance frequency",
    hint: "How often machines are serviced",
  },
  { key: "energy_price_delta_pct", label: "Energy price", hint: "Cost input only — no score impact" },
];

export function ScenarioFormDialog({
  onCreate,
}: {
  onCreate: (name: string, description: string, parameters: ScenarioParameters) => Promise<unknown>;
}) {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [parameters, setParameters] = useState<ScenarioParameters>(DEFAULT_SCENARIO_PARAMETERS);
  const [submitting, setSubmitting] = useState(false);

  function setParam(key: keyof ScenarioParameters, value: number) {
    setParameters((p) => ({ ...p, [key]: value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    const created = await onCreate(name, description, parameters);
    setSubmitting(false);
    if (created) {
      setOpen(false);
      setName("");
      setDescription("");
      setParameters(DEFAULT_SCENARIO_PARAMETERS);
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm" className="w-full">
          <Plus className="size-3.5" />
          New Scenario
        </Button>
      </DialogTrigger>
      <DialogContent>
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle>New scenario</DialogTitle>
            <DialogDescription>
              A rule-based estimate, not a physics simulation — see it as a first pass for exploring
              trade-offs.
            </DialogDescription>
          </DialogHeader>

          <div className="flex flex-col gap-4 py-4">
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="scenario-name">Name</Label>
              <Input
                id="scenario-name"
                required
                minLength={2}
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Speed +15% for peak season"
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="scenario-description">Description</Label>
              <Input
                id="scenario-description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Optional"
              />
            </div>

            {PARAM_FIELDS.map(({ key, label, hint }) => (
              <div key={key} className="flex flex-col gap-1.5">
                <div className="flex items-center justify-between text-sm">
                  <Label htmlFor={`scenario-${key}`}>{label}</Label>
                  <span className="tabular-nums text-muted-foreground">
                    {parameters[key] > 0 ? "+" : ""}
                    {parameters[key]}%
                  </span>
                </div>
                <Slider
                  id={`scenario-${key}`}
                  min={-50}
                  max={50}
                  step={1}
                  value={[parameters[key]]}
                  onValueChange={([v]) => setParam(key, v)}
                />
                <p className="text-[11px] text-muted-foreground/70">{hint}</p>
              </div>
            ))}
          </div>

          <DialogFooter>
            <Button type="submit" disabled={submitting || name.trim().length < 2}>
              {submitting ? "Creating…" : "Create"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
