import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ScenarioParametersSchema(BaseModel):
    production_speed_delta_pct: float = Field(default=0.0, ge=-100, le=100)
    staffing_delta_pct: float = Field(default=0.0, ge=-100, le=100)
    maintenance_frequency_delta_pct: float = Field(default=0.0, ge=-100, le=100)
    energy_price_delta_pct: float = Field(default=0.0, ge=-100, le=100)


class SimulationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str = Field(default="", max_length=1000)
    parameters: ScenarioParametersSchema = ScenarioParametersSchema()


class CategoryOutcomeResponse(BaseModel):
    production: float | None
    quality: float | None
    energy: float | None
    machines: float | None
    system_health: float | None


class SimulationResultResponse(BaseModel):
    id: uuid.UUID
    baseline: CategoryOutcomeResponse
    simulated: CategoryOutcomeResponse
    throughput_multiplier: float
    energy_multiplier: float
    estimated_cost_delta_pct: float
    summary: str
    created_at: datetime


class SimulationSummary(BaseModel):
    id: uuid.UUID
    name: str
    description: str
    parameters: ScenarioParametersSchema
    environment_id: uuid.UUID
    created_at: datetime
    latest_result: SimulationResultResponse | None


class SimulationDetail(SimulationSummary):
    results: list[SimulationResultResponse]
