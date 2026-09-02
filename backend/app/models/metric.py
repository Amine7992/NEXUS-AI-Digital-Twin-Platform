import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, utcnow


class ObjectMetric(UUIDPrimaryKeyMixin, Base):
    """A single time-stamped measurement for an object (e.g. efficiency=87.4).

    Deliberately narrow (object_id, key, value, recorded_at) rather than one
    column per metric type — this is the same shape Analytics (Phase 9) will
    query as a time series, so seeding Command Center's demo data through it
    now isn't throwaway work.
    """

    __tablename__ = "object_metrics"

    object_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("environment_objects.id", ondelete="CASCADE"), index=True
    )
    key: Mapped[str] = mapped_column(String(100), index=True)
    value: Mapped[float]
    unit: Mapped[str | None] = mapped_column(String(20), nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
