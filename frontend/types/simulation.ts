export interface ScenarioParameters {
  production_speed_delta_pct: number;
  staffing_delta_pct: number;
  maintenance_frequency_delta_pct: number;
  energy_price_delta_pct: number;
}

export interface CategoryOutcome {
  production: number | null;
  quality: number | null;
  energy: number | null;
  machines: number | null;
  system_health: number | null;
}

export interface SimulationResult {
  id: string;
  baseline: CategoryOutcome;
  simulated: CategoryOutcome;
  throughput_multiplier: number;
  energy_multiplier: number;
  estimated_cost_delta_pct: number;
  summary: string;
  created_at: string;
}

export interface SimulationSummary {
  id: string;
  name: string;
  description: string;
  parameters: ScenarioParameters;
  environment_id: string;
  created_at: string;
  latest_result: SimulationResult | null;
}

export interface SimulationDetail extends SimulationSummary {
  results: SimulationResult[];
}

export const DEFAULT_SCENARIO_PARAMETERS: ScenarioParameters = {
  production_speed_delta_pct: 0,
  staffing_delta_pct: 0,
  maintenance_frequency_delta_pct: 0,
  energy_price_delta_pct: 0,
};
