import type { EnvironmentType } from "@/types/command-center";
import type { ObjectStatus, ObjectType } from "@/types/digital-twin";

export interface EnvironmentCreatePayload {
  name: string;
  type: EnvironmentType;
}

export interface EnvironmentObjectCreatePayload {
  name: string;
  type: ObjectType;
  status?: ObjectStatus;
  position_x?: number;
  position_y?: number;
  position_z?: number;
  parent_id?: string | null;
}

export interface EnvironmentObjectUpdatePayload {
  name?: string;
  type?: ObjectType;
  status?: ObjectStatus;
  position_x?: number;
  position_y?: number;
  position_z?: number;
  parent_id?: string | null;
}

export const OBJECT_TYPES: { value: ObjectType; label: string }[] = [
  { value: "machine", label: "Machine" },
  { value: "room", label: "Room" },
  { value: "sensor", label: "Sensor" },
  { value: "vehicle", label: "Vehicle" },
  { value: "server", label: "Server" },
  { value: "equipment", label: "Equipment" },
  { value: "person", label: "Person" },
  { value: "storage", label: "Storage" },
  { value: "custom", label: "Custom Object" },
];

export const ENVIRONMENT_TYPES: { value: EnvironmentType; label: string }[] = [
  { value: "factory", label: "Factory" },
  { value: "hospital", label: "Hospital" },
  { value: "university", label: "University" },
  { value: "smart_building", label: "Smart Building" },
  { value: "data_center", label: "Data Center" },
  { value: "laboratory", label: "Laboratory" },
  { value: "logistics", label: "Logistics" },
  { value: "custom", label: "Custom" },
];
