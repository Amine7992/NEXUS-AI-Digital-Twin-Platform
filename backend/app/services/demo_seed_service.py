"""Seeds a synthetic "Factory Demo" environment for a brand-new organization.

Every value here is fabricated for demonstration — the environment is
flagged `is_demo=True` and the frontend labels it accordingly (spec section
33/42: demo data must never be presented as if it were a real integration).
Real environment creation is Phase 8 (NEXUS Builder) / Phase 20 (templates);
until then, a new organization gets this one so Command Center, Digital
Twin, and Analytics all have something real to query instead of hardcoded
numbers in the API layer.

Positions are laid out on a factory floor for the Digital Twin 3D scene
(Phase 7). A child object's position is relative to its parent — the scene
adds parent + child to get world position, and applies a further outward
scale on top of that same offset for the exploded view.

Metrics are backfilled as an actual 48-hour hourly history (Phase 9 —
Analytics needs real trends, not a single point pretending to be one), each
series ending exactly at the "current" value referenced elsewhere (alerts,
Command Center scores) so those stay consistent with the chart a user would
see. A seeded RNG keeps the series reproducible across seedings.
"""
import random
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert, AlertSeverity
from app.models.environment import (
    Environment,
    EnvironmentObject,
    EnvironmentType,
    ObjectStatus,
    ObjectType,
)
from app.models.event import Event
from app.models.metric import ObjectMetric
from app.repositories.alert_repository import AlertRepository
from app.repositories.environment_repository import EnvironmentRepository
from app.repositories.event_repository import EventRepository

HISTORY_HOURS = 48


def _random_walk_ending_at(seed: str, final_value: float, volatility: float, points: int) -> list[float]:
    """A reproducible backward random walk from `final_value`, so the most
    recent point always matches whatever value the rest of the app (alerts,
    Command Center scores) was written against."""
    rng = random.Random(seed)
    values = [0.0] * points
    values[-1] = final_value
    current = final_value
    for i in range(points - 2, -1, -1):
        current += rng.uniform(-volatility, volatility)
        values[i] = current
    return values


def _temperature_ramp(seed: str, final_value: float, baseline: float, points: int, ramp_points: int) -> list[float]:
    """Flat-ish history with a rise over the last `ramp_points` — matches the
    "risen N° over the last 2 hours" alert text instead of contradicting it."""
    rng = random.Random(seed)
    values = [baseline + rng.uniform(-0.6, 0.6) for _ in range(points)]
    for i in range(1, ramp_points + 1):
        idx = points - i
        t = 1 - (i - 1) / ramp_points  # 0 far in the past -> 1 at the last point
        values[idx] = baseline + (final_value - baseline) * t
    values[-1] = final_value
    return values


def _signal_with_dips(seed: str, final_value: float, baseline: float, points: int, dip_points: list[int]) -> list[float]:
    """Mostly-healthy signal with a few sharp drops near the end — matches
    "dropped below 45% three times in the last hour"."""
    rng = random.Random(seed)
    values = [baseline + rng.uniform(-4, 4) for _ in range(points)]
    for idx in dip_points:
        values[points - idx] = final_value + rng.uniform(-2, 2)
    values[-1] = final_value
    return values


async def seed_factory_demo(db: AsyncSession, organization_id: uuid.UUID) -> Environment:
    environments = EnvironmentRepository(db)
    alerts = AlertRepository(db)
    events = EventRepository(db)

    now = datetime.now(UTC)
    points = HISTORY_HOURS + 1
    timestamps = [now - timedelta(hours=(points - 1 - i)) for i in range(points)]

    environment = await environments.create(
        Environment(
            organization_id=organization_id,
            name="Factory Demo",
            type=EnvironmentType.factory,
            is_demo=True,
        )
    )

    async def add_object(
        name: str,
        obj_type: ObjectType,
        status: ObjectStatus,
        position: tuple[float, float, float] = (0.0, 0.0, 0.0),
        parent_id: uuid.UUID | None = None,
    ) -> EnvironmentObject:
        return await environments.add_object(
            EnvironmentObject(
                environment_id=environment.id,
                parent_id=parent_id,
                name=name,
                type=obj_type,
                status=status,
                position_x=position[0],
                position_y=position[1],
                position_z=position[2],
            )
        )

    async def record_series(obj: EnvironmentObject, key: str, values: list[float], unit: str | None = None):
        # One flush per series (not per point) — 49 individual flushes per
        # metric made seeding (and every test that registers a user) slow.
        db.add_all(
            ObjectMetric(object_id=obj.id, key=key, value=round(value, 2), unit=unit, recorded_at=recorded_at)
            for value, recorded_at in zip(values, timestamps, strict=True)
        )
        await db.flush()

    # Environment-level process KPIs — modeled as objects so they flow
    # through the same ObjectMetric time series Analytics queries.
    production = await add_object(
        "Production Line", ObjectType.equipment, ObjectStatus.operational, (-4.0, 0.0, -4.0)
    )
    await record_series(
        production, "score", _random_walk_ending_at("production", 87.3, 0.8, points), "%"
    )

    quality = await add_object(
        "Quality Control", ObjectType.equipment, ObjectStatus.operational, (0.0, 0.0, -4.0)
    )
    await record_series(quality, "score", _random_walk_ending_at("quality", 96.1, 0.5, points), "%")

    energy = await add_object(
        "Energy Grid", ObjectType.equipment, ObjectStatus.warning, (4.0, 0.0, -4.0)
    )
    await record_series(energy, "score", _random_walk_ending_at("energy", 82.4, 1.2, points), "%")

    machines_spec = [
        ("Machine MBC-01", 87.4, 74.0, ObjectStatus.operational, (-4.5, 0.0, 0.0), False),
        ("Machine MBC-02", 91.2, 68.0, ObjectStatus.operational, (-1.5, 0.0, 0.0), False),
        ("Machine MBC-03", 93.8, 71.0, ObjectStatus.warning, (1.5, 0.0, 0.0), False),
        ("Machine MBC-04", 91.6, 79.0, ObjectStatus.critical, (4.5, 0.0, 0.0), True),
    ]
    machine_objects: dict[str, EnvironmentObject] = {}
    for name, efficiency, temperature, status, position, is_degrading in machines_spec:
        obj = await add_object(name, ObjectType.machine, status, position)
        machine_objects[name] = obj
        await record_series(
            obj, "efficiency", _random_walk_ending_at(f"{name}-eff", efficiency, 0.9, points), "%"
        )
        if is_degrading:
            temps = _temperature_ramp(f"{name}-temp", temperature, baseline=71.0, points=points, ramp_points=3)
        else:
            temps = _random_walk_ending_at(f"{name}-temp", temperature, 0.7, points)
        await record_series(obj, "temperature", temps, "°C")

    sensor = await add_object(
        "Sensor S-12", ObjectType.sensor, ObjectStatus.warning, (6.0, 0.6, 1.0)
    )
    await record_series(
        sensor,
        "signal_strength",
        _signal_with_dips("sensor-signal", 41.0, baseline=88.0, points=points, dip_points=[1, 3, 5]),
        "%",
    )

    await add_object("Conveyor C-01", ObjectType.equipment, ObjectStatus.operational, (0.0, 0.0, 2.0))

    mbc04 = machine_objects["Machine MBC-04"]

    # MBC-04 is the exploded-view demo (spec section 11): sub-components with
    # small distinct offsets from the parent, so the scene has a real
    # direction to push each one along when exploded.
    exploded_children = [
        ("Motor", ObjectType.equipment, (-0.35, 0.0, -0.35)),
        ("Sensor", ObjectType.sensor, (0.35, 0.35, -0.35)),
        ("Controller", ObjectType.equipment, (-0.35, 0.35, 0.35)),
        ("Conveyor", ObjectType.equipment, (0.0, -0.35, 0.35)),
        ("Production Unit", ObjectType.equipment, (0.35, -0.35, -0.35)),
    ]
    for name, obj_type, offset in exploded_children:
        await add_object(
            f"MBC-04 {name}", obj_type, ObjectStatus.operational, offset, parent_id=mbc04.id
        )

    await alerts.create(
        Alert(
            organization_id=organization_id,
            environment_id=environment.id,
            object_id=mbc04.id,
            severity=AlertSeverity.critical,
            title="MBC-04 temperature trending above threshold",
            description="Temperature has risen 8°C over the last 2 hours, consistent with early sensor degradation.",
        )
    )
    await alerts.create(
        Alert(
            organization_id=organization_id,
            environment_id=environment.id,
            object_id=sensor.id,
            severity=AlertSeverity.warning,
            title="Sensor S-12 intermittent signal loss",
            description="Signal strength dropped below 45% three times in the last hour.",
        )
    )

    event_log = [
        ("MBC-04 efficiency dropped 4% over last hour", mbc04.id, now - timedelta(minutes=12)),
        (
            "New anomaly detected: MBC-04 possible sensor degradation",
            mbc04.id,
            now - timedelta(minutes=40),
        ),
        (
            "Scheduled maintenance completed on MBC-02",
            machine_objects["Machine MBC-02"].id,
            now - timedelta(hours=3),
        ),
        ("Energy consumption spike resolved", energy.id, now - timedelta(hours=6)),
    ]
    for title, object_id, created_at in event_log:
        event = Event(
            organization_id=organization_id,
            environment_id=environment.id,
            object_id=object_id,
            title=title,
            description="",
        )
        event.created_at = created_at
        await events.create(event)

    return environment
