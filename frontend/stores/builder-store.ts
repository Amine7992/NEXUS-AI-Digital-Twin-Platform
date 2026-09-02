import { create } from "zustand";

interface BuilderState {
  environmentId: string | null;
  selectedId: string | null;
  hoveredId: string | null;
  setEnvironmentId: (id: string | null) => void;
  select: (id: string | null) => void;
  hover: (id: string | null) => void;
}

export const useBuilderStore = create<BuilderState>((set) => ({
  environmentId: null,
  selectedId: null,
  hoveredId: null,
  setEnvironmentId: (id) => set({ environmentId: id, selectedId: null }),
  select: (id) => set({ selectedId: id }),
  hover: (id) => set({ hoveredId: id }),
}));
