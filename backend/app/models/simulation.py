import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class Simulation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A named "what if" scenario: a set of parameter deltas against an
    environment's current baseline. Running it (see `SimulationResult`) is a
    separate step so a scenario can be edited and re-run without losing its
    identity or prior results."""

    __tablename__ = "simulations"

    environment_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("environments.id", ondelete="CASCADE"), index=True
    )
    created_by_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(String(1000), default="")
    # ScenarioParameters, serialized — see app/simulation/engine.py.
    parameters: Mapped[dict] = mapped_column(JSON)

    results: Mapped[list["SimulationResult"]] = relationship(
        back_populates="simulation",
        cascade="all, delete-orphan",
        order_by="SimulationResult.created_at.desc()",
    )


class SimulationResult(UUIDPrimaryKeyMixin, Base):
    """The outcome of one run of a `Simulation`. Kept append-only (a new row
    per run) rather than overwritten in place, so re-running a scenario after
    the baseline has moved doesn't erase what the comparison looked like
    before."""

    __tablename__ = "simulation_results"

    simulation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("simulations.id", ondelete="CASCADE"), index=True
    )
    baseline: Mapped[dict] = mapped_column(JSON)
    simulated: Mapped[dict] = mapped_column(JSON)
    throughput_multiplier: Mapped[float]
    energy_multiplier: Mapped[float]
    estimated_cost_delta_pct: Mapped[float]
    summary: Mapped[str] = mapped_column(String(1000))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    simulation: Mapped["Simulation"] = relationship(back_populates="results")
