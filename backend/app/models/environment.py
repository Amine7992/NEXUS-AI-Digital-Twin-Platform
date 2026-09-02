import enum
import uuid

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class EnvironmentType(str, enum.Enum):
    factory = "factory"
    hospital = "hospital"
    university = "university"
    smart_building = "smart_building"
    data_center = "data_center"
    laboratory = "laboratory"
    logistics = "logistics"
    custom = "custom"


class ObjectType(str, enum.Enum):
    machine = "machine"
    room = "room"
    sensor = "sensor"
    vehicle = "vehicle"
    server = "server"
    equipment = "equipment"
    person = "person"
    storage = "storage"
    custom = "custom"


class ObjectStatus(str, enum.Enum):
    operational = "operational"
    warning = "warning"
    critical = "critical"
    offline = "offline"


class Environment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "environments"

    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(200))
    type: Mapped[EnvironmentType] = mapped_column(SqlEnum(EnvironmentType))
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)

    objects: Mapped[list["EnvironmentObject"]] = relationship(
        back_populates="environment", cascade="all, delete-orphan"
    )


class EnvironmentObject(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "environment_objects"

    environment_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("environments.id", ondelete="CASCADE"), index=True
    )
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("environment_objects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    name: Mapped[str] = mapped_column(String(200))
    type: Mapped[ObjectType] = mapped_column(SqlEnum(ObjectType))
    status: Mapped[ObjectStatus] = mapped_column(
        SqlEnum(ObjectStatus), default=ObjectStatus.operational
    )

    # Position within the twin's 3D scene. Child objects (parent_id set) use
    # coordinates relative to their parent — the exploded-view offset is a
    # further, purely visual displacement applied client-side on top of this.
    position_x: Mapped[float] = mapped_column(default=0.0)
    position_y: Mapped[float] = mapped_column(default=0.0)
    position_z: Mapped[float] = mapped_column(default=0.0)

    environment: Mapped["Environment"] = relationship(back_populates="objects")
