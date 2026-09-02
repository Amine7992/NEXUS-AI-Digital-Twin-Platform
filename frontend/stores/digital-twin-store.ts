import { create } from "zustand";

interface DigitalTwinState {
  selectedId: string | null;
  hoveredId: string | null;
  /** id of the parent whose children are currently shown exploded, if any */
  explodedParentId: string | null;
  select: (id: string | null) => void;
  hover: (id: string | null) => void;
  setExplodedParent: (parentId: string | null) => void;
}

/**
 * Selection/hover/explode state, shared between the 3D scene and the
 * inspector panel (and later, the command palette's "open X" jump). The
 * scene owns the decision of *when* to collapse an exploded view — it's the
 * one with the object hierarchy needed to know if a new selection is inside
 * or outside the currently exploded machine.
 */
export const useDigitalTwinStore = create<DigitalTwinState>((set) => ({
  selectedId: null,
  hoveredId: null,
  explodedParentId: null,
  select: (id) => set({ selectedId: id }),
  hover: (id) => set({ hoveredId: id }),
  setExplodedParent: (parentId) => set({ explodedParentId: parentId }),
}));
