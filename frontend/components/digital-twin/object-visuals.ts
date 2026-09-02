import type { ObjectStatus, ObjectType } from "@/types/digital-twin";

export const STATUS_COLOR: Record<ObjectStatus, string> = {
  operational: "#0ca30c",
  warning: "#fab219",
  critical: "#d03b3b",
  offline: "#5b6270",
};

/** Half-extents / radius per type, at top-level scale. Children (sub-components) render at ~0.4x this. */
export function geometryFor(type: ObjectType): { kind: "box" | "sphere"; size: [number, number, number] } {
  switch (type) {
    case "sensor":
      return { kind: "sphere", size: [0.22, 0.22, 0.22] };
    case "machine":
      return { kind: "box", size: [1.3, 1.1, 1.3] };
    case "vehicle":
      return { kind: "box", size: [1.6, 0.8, 0.9] };
    case "server":
      return { kind: "box", size: [0.6, 1.4, 0.7] };
    case "room":
      return { kind: "box", size: [2.4, 1.6, 2.4] };
    case "storage":
      return { kind: "box", size: [1.2, 1.6, 1.2] };
    case "person":
      return { kind: "sphere", size: [0.3, 0.3, 0.3] };
    case "equipment":
    case "custom":
    default:
      return { kind: "box", size: [1.1, 0.9, 1.1] };
  }
}
