"use client";

import { Canvas } from "@react-three/fiber";
import { Grid, OrbitControls } from "@react-three/drei";
import { TwinObject } from "@/components/digital-twin/twin-object";
import type { EnvironmentObjectNode } from "@/types/digital-twin";

export function BuilderScene({
  objects,
  selectedId,
  hoveredId,
  onSelect,
  onHover,
}: {
  objects: EnvironmentObjectNode[];
  selectedId: string | null;
  hoveredId: string | null;
  onSelect: (id: string | null) => void;
  onHover: (id: string | null) => void;
}) {
  return (
    <Canvas
      dpr={[1, 1.75]}
      camera={{ position: [9, 7, 11], fov: 42 }}
      gl={{ antialias: true }}
      onPointerMissed={() => onSelect(null)}
    >
      <color attach="background" args={["#05060a"]} />
      <fog attach="fog" args={["#05060a", 18, 42]} />
      <ambientLight intensity={0.55} />
      <directionalLight position={[6, 10, 4]} intensity={1.1} />
      <pointLight position={[-6, 4, -4]} intensity={0.3} color="#3987e5" />

      <Grid
        args={[60, 60]}
        cellSize={1}
        cellThickness={0.5}
        sectionSize={5}
        sectionThickness={1}
        sectionColor="#3987e5"
        cellColor="#1a1d29"
        fadeDistance={32}
        fadeStrength={1.5}
        position={[0, -0.75, 0]}
      />

      {objects.map((obj) => {
        // Builder shows every object, including children of a parent — unlike
        // the Digital Twin scene, nothing should vanish just because it got
        // connected to a parent while editing. Child position is relative,
        // so add the parent's world position to place it correctly.
        const parent = obj.parent_id ? objects.find((o) => o.id === obj.parent_id) : null;
        const position: [number, number, number] = parent
          ? [
              parent.position_x + obj.position_x,
              parent.position_y + obj.position_y,
              parent.position_z + obj.position_z,
            ]
          : [obj.position_x, obj.position_y, obj.position_z];

        return (
          <TwinObject
            key={obj.id}
            object={obj}
            position={position}
            scale={obj.parent_id ? 0.55 : 1}
            dimmed={false}
            selected={selectedId === obj.id}
            hovered={hoveredId === obj.id}
            onSelect={() => onSelect(obj.id)}
            onHover={(h) => onHover(h ? obj.id : null)}
          />
        );
      })}

      <OrbitControls enableDamping dampingFactor={0.08} maxPolarAngle={Math.PI / 2.1} minDistance={3} maxDistance={35} />
    </Canvas>
  );
}
