"use client";

import { useState } from "react";
import { Trash2, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { OBJECT_TYPES } from "@/types/builder";
import type { EnvironmentObjectNode, ObjectStatus, ObjectType } from "@/types/digital-twin";
import type { EnvironmentObjectUpdatePayload } from "@/types/builder";

const STATUS_OPTIONS: ObjectStatus[] = ["operational", "warning", "critical", "offline"];
const NONE_PARENT = "__none__";

/** Objects the selected object may NOT be parented under: itself, and anything downstream of it. */
function invalidParentIds(objects: EnvironmentObjectNode[], selectedId: string): Set<string> {
  const invalid = new Set([selectedId]);
  let added = true;
  while (added) {
    added = false;
    for (const o of objects) {
      if (o.parent_id && invalid.has(o.parent_id) && !invalid.has(o.id)) {
        invalid.add(o.id);
        added = true;
      }
    }
  }
  return invalid;
}

export function PropertiesPanel({
  objects,
  selected,
  onUpdate,
  onDelete,
  onClose,
}: {
  objects: EnvironmentObjectNode[];
  selected: EnvironmentObjectNode;
  onUpdate: (payload: EnvironmentObjectUpdatePayload) => void;
  onDelete: () => void;
  onClose: () => void;
}) {
  // Parent gives this component `key={selected.id}`, so switching the
  // selected object remounts it fresh — no effect needed to resync `name`.
  const [name, setName] = useState(selected.name);

  const blocked = invalidParentIds(objects, selected.id);
  const parentOptions = objects.filter((o) => !blocked.has(o.id));

  return (
    <div className="glass-panel flex w-80 shrink-0 flex-col gap-4 overflow-y-auto rounded-2xl p-4">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium tracking-wide text-muted-foreground">PROPERTIES</span>
        <Button variant="ghost" size="icon-sm" onClick={onClose}>
          <X className="size-4" />
        </Button>
      </div>

      <div className="flex flex-col gap-1.5">
        <Label htmlFor="obj-name">Name</Label>
        <Input
          id="obj-name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          onBlur={() => name.trim() && name !== selected.name && onUpdate({ name: name.trim() })}
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <Label>Type</Label>
        <Select value={selected.type} onValueChange={(v) => onUpdate({ type: v as ObjectType })}>
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {OBJECT_TYPES.map((t) => (
              <SelectItem key={t.value} value={t.value}>
                {t.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="flex flex-col gap-1.5">
        <Label>Status</Label>
        <Select value={selected.status} onValueChange={(v) => onUpdate({ status: v as ObjectStatus })}>
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {STATUS_OPTIONS.map((s) => (
              <SelectItem key={s} value={s} className="capitalize">
                {s}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="flex flex-col gap-1.5">
        <Label>Position</Label>
        <div className="grid grid-cols-3 gap-2">
          {(["position_x", "position_y", "position_z"] as const).map((axis, i) => (
            <Input
              key={axis}
              type="number"
              step={0.1}
              defaultValue={selected[axis]}
              aria-label={["X", "Y", "Z"][i]}
              onBlur={(e) => {
                const value = Number(e.target.value);
                if (!Number.isNaN(value) && value !== selected[axis]) onUpdate({ [axis]: value });
              }}
            />
          ))}
        </div>
      </div>

      <div className="flex flex-col gap-1.5">
        <Label>Parent (connect to)</Label>
        <Select
          value={selected.parent_id ?? NONE_PARENT}
          onValueChange={(v) => onUpdate({ parent_id: v === NONE_PARENT ? null : v })}
        >
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={NONE_PARENT}>None (top-level)</SelectItem>
            {parentOptions.map((o) => (
              <SelectItem key={o.id} value={o.id}>
                {o.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <Button variant="destructive" size="sm" className="mt-2" onClick={onDelete}>
        <Trash2 className="size-3.5" />
        Delete object
      </Button>
    </div>
  );
}
