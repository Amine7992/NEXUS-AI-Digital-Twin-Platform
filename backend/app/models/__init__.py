"""Import every model so Base.metadata is fully populated for Alembic autogenerate."""
from app.models.alert import Alert, AlertSeverity
from app.models.data_import import DataImport
from app.models.environment import (
    Environment,
    EnvironmentObject,
    EnvironmentType,
    ObjectStatus,
    ObjectType,
)
from app.models.event import Event
from app.models.metric import ObjectMetric
from app.models.organization import Organization
from app.models.simulation import Simulation, SimulationResult
from app.models.user import User, UserRole

__all__ = [
    "Alert",
    "AlertSeverity",
    "DataImport",
    "Environment",
    "EnvironmentObject",
    "EnvironmentType",
    "Event",
    "ObjectMetric",
    "ObjectStatus",
    "ObjectType",
    "Organization",
    "Simulation",
    "SimulationResult",
    "User",
    "UserRole",
]
