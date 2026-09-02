"""Starter object sets for each environment template (spec section 20).

A template is just a small, honest starting point — a handful of typically-
present objects laid out on a grid so the Builder canvas isn't empty — not a
full synthetic dataset like the Command Center demo seed. No metrics,
alerts, or events are attached; the user builds those up themselves.
"""
from dataclasses import dataclass

from app.models.environment import EnvironmentType, ObjectType


@dataclass(frozen=True)
class StarterObject:
    name: str
    type: ObjectType


TEMPLATES: dict[EnvironmentType, list[StarterObject]] = {
    EnvironmentType.factory: [
        StarterObject("Machine 01", ObjectType.machine),
        StarterObject("Machine 02", ObjectType.machine),
        StarterObject("Conveyor 01", ObjectType.equipment),
        StarterObject("Line Sensor", ObjectType.sensor),
    ],
    EnvironmentType.hospital: [
        StarterObject("Patient Room 101", ObjectType.room),
        StarterObject("MRI Scanner", ObjectType.equipment),
        StarterObject("Vitals Monitor", ObjectType.sensor),
        StarterObject("Nurse Station", ObjectType.room),
    ],
    EnvironmentType.university: [
        StarterObject("Lecture Hall A", ObjectType.room),
        StarterObject("Campus Server", ObjectType.server),
        StarterObject("Occupancy Sensor", ObjectType.sensor),
    ],
    EnvironmentType.smart_building: [
        StarterObject("Lobby", ObjectType.room),
        StarterObject("HVAC Unit", ObjectType.equipment),
        StarterObject("Building Controller", ObjectType.server),
        StarterObject("Occupancy Sensor", ObjectType.sensor),
    ],
    EnvironmentType.data_center: [
        StarterObject("Rack A1", ObjectType.server),
        StarterObject("Rack A2", ObjectType.server),
        StarterObject("Cooling Unit", ObjectType.equipment),
        StarterObject("Temperature Sensor", ObjectType.sensor),
    ],
    EnvironmentType.laboratory: [
        StarterObject("Centrifuge", ObjectType.equipment),
        StarterObject("Sample Storage", ObjectType.storage),
        StarterObject("Air Quality Sensor", ObjectType.sensor),
    ],
    EnvironmentType.logistics: [
        StarterObject("Truck 01", ObjectType.vehicle),
        StarterObject("Pallet Rack A", ObjectType.storage),
        StarterObject("Loading Dock Sensor", ObjectType.sensor),
    ],
    EnvironmentType.custom: [],
}


def starter_layout(environment_type: EnvironmentType) -> list[tuple[StarterObject, tuple[float, float, float]]]:
    """Lays starter objects out in a simple row so the canvas isn't empty."""
    objects = TEMPLATES.get(environment_type, [])
    spacing = 3.0
    start_x = -(len(objects) - 1) * spacing / 2
    return [(obj, (start_x + i * spacing, 0.0, 0.0)) for i, obj in enumerate(objects)]
