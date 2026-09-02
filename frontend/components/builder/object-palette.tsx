import {
  Cog,
  DoorOpen,
  Radio,
  Truck,
  Server,
  Wrench,
  User,
  Package,
  Shapes,
  type LucideIcon,
} from "lucide-react";
import { OBJECT_TYPES } from "@/types/builder";
import type { ObjectType } from "@/types/digital-twin";

const ICONS: Record<ObjectType, LucideIcon> = {
  machine: Cog,
  room: DoorOpen,
  sensor: Radio,
  vehicle: Truck,
  server: Server,
  equipment: Wrench,
  person: User,
  storage: Package,
  custom: Shapes,
};

export function ObjectPalette({ onAdd, disabled }: { onAdd: (type: ObjectType) => void; disabled?: boolean }) {
  return (
    <div className="grid grid-cols-3 gap-2">
      {OBJECT_TYPES.map(({ value, label }) => {
        const Icon = ICONS[value];
        return (
          <button
            key={value}
            type="button"
            disabled={disabled}
            onClick={() => onAdd(value)}
            title={`Add ${label}`}
            className="flex flex-col items-center gap-1.5 rounded-xl border border-border bg-white/[0.02] px-2 py-3 text-center transition-colors hover:bg-white/[0.06] disabled:pointer-events-none disabled:opacity-40"
          >
            <Icon className="size-4 text-muted-foreground" strokeWidth={1.75} />
            <span className="text-[10px] leading-tight text-muted-foreground">{label}</span>
          </button>
        );
      })}
    </div>
  );
}
