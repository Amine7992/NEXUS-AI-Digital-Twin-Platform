"""Background loop that nudges demo machine metrics and pushes the changes
over WebSocket — the closest thing to a "live IoT feed" this app has without
a real integration. Only ever touches `is_demo=True` environments; a real
integration would replace this with an ingestion endpoint writing the same
ObjectMetric rows, and the WebSocket delivery side wouldn't need to change.
"""
import asyncio
import logging
import random
from datetime import UTC, datetime

from sqlalchemy import select

import app.core.database as database_module
from app.models.environment import Environment, EnvironmentObject, ObjectType
from app.models.metric import ObjectMetric
from app.repositories.metric_repository import MetricRepository
from app.websocket.manager import manager

logger = logging.getLogger(__name__)

TICK_SECONDS = 5
METRIC_BOUNDS = {
    "efficiency": (60.0, 100.0, 0.6),  # (min, max, max step)
    "temperature": (55.0, 95.0, 0.4),
}


async def _tick(session) -> None:
    result = await session.execute(
        select(EnvironmentObject)
        .join(Environment, EnvironmentObject.environment_id == Environment.id)
        .where(Environment.is_demo.is_(True), EnvironmentObject.type == ObjectType.machine)
    )
    machines = list(result.scalars().all())
    if not machines:
        return

    metrics_repo = MetricRepository(session)
    for machine in machines:
        for key, (lo, hi, max_step) in METRIC_BOUNDS.items():
            current = await metrics_repo.latest_value(machine.id, key)
            if current is None:
                continue
            new_value = round(min(hi, max(lo, current + random.uniform(-max_step, max_step))), 2)
            unit = "%" if key == "efficiency" else "°C"
            recorded_at = datetime.now(UTC)
            await metrics_repo.record(
                ObjectMetric(object_id=machine.id, key=key, value=new_value, unit=unit, recorded_at=recorded_at)
            )
            await manager.broadcast(
                machine.environment_id,
                {
                    "type": "metric_update",
                    "object_id": str(machine.id),
                    "key": key,
                    "value": new_value,
                    "unit": unit,
                    "recorded_at": recorded_at.isoformat(),
                },
            )
    await session.commit()


async def run_demo_telemetry_loop() -> None:
    while True:
        try:
            async with database_module.async_session_factory() as session:
                await _tick(session)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Demo telemetry tick failed")
        await asyncio.sleep(TICK_SECONDS)
