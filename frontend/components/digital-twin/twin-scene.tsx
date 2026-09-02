"use client";

import { useMemo, useRef } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Grid, OrbitControls } from "@react-three/drei";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import * as THREE from "three";
import { TwinObject } from "@/components/digital-twin/twin-object";
import { useDigitalTwinStore } from "@/stores/digital-twin-store";
import type { EnvironmentObjectNode } from "@/types/digital-twin";

const EXPLODE_MULTIPLIER = 5;

function computeWorldPositions(
  objects: EnvironmentObjectNode[],
  explodedParentId: string | null
): Record<string, [number, number, number]> {
  const byId = new Map(objects.map((o) => [o.id, o]));
  const positions: Record<string, [number, number, number]> = {};

  for (const o of objects) {
    if (!o.parent_id) {
      positions[o.id] = [o.position_x, o.position_y, o.position_z];
      continue;
    }
    const parent = byId.get(o.parent_id);
    const base: [number, number, number] = parent
      ? [parent.position_x, parent.position_y, parent.position_z]
      : [0, 0, 0];

    if (o.parent_id === explodedParentId) {
      positions[o.id] = [
        base[0] + o.position_x * EXPLODE_MULTIPLIER,
        base[1] + o.position_y * EXPLODE_MULTIPLIER + 0.6,
        base[2] + o.position_z * EXPLODE_MULTIPLIER,
      ];
    } else {
      // Collapsed: sits at the parent's center, invisible behind it.
      positions[o.id] = base;
    }
  }
  return positions;
}

/** Selected object + its immediate family (parent, siblings-via-explode, children) stay visible. */
function familyOf(objects: EnvironmentObjectNode[], selectedId: string | null): Set<string> {
  const family = new Set<string>();
  if (!selectedId) return family;
  family.add(selectedId);
  const selected = objects.find((o) => o.id === selectedId);
  if (selected?.parent_id) family.add(selected.parent_id);
  for (const o of objects) {
    if (o.parent_id === selectedId) family.add(o.id);
  }
  return family;
}

function CameraRig({ target }: { target: [number, number, number] | null }) {
  const controlsRef = useRef<OrbitControlsImpl>(null);
  const { camera } = useThree();
  const desiredTarget = useRef(new THREE.Vector3(0, 0, 0));
  const desiredCamPos = useRef(new THREE.Vector3(9, 7, 11));

  useFrame(() => {
    if (target) {
      desiredTarget.current.set(target[0], target[1] + 0.3, target[2]);
      desiredCamPos.current.set(target[0] + 3.2, target[1] + 2.6, target[2] + 3.6);
    } else {
      desiredTarget.current.set(0, 0, 0);
      desiredCamPos.current.set(9, 7, 11);
    }
    camera.position.lerp(desiredCamPos.current, 0.06);
    if (controlsRef.current) {
      controlsRef.current.target.lerp(desiredTarget.current, 0.08);
      controlsRef.current.update();
    }
  });

  return (
    <OrbitControls
      ref={controlsRef}
      enableDamping
      dampingFactor={0.08}
      maxPolarAngle={Math.PI / 2.1}
      minDistance={3}
      maxDistance={30}
    />
  );
}

export function TwinScene({ objects }: { objects: EnvironmentObjectNode[] }) {
  const selectedId = useDigitalTwinStore((s) => s.selectedId);
  const hoveredId = useDigitalTwinStore((s) => s.hoveredId);
  const explodedParentId = useDigitalTwinStore((s) => s.explodedParentId);
  const select = useDigitalTwinStore((s) => s.select);
  const hover = useDigitalTwinStore((s) => s.hover);

  const positions = useMemo(
    () => computeWorldPositions(objects, explodedParentId),
    [objects, explodedParentId]
  );
  const family = useMemo(() => familyOf(objects, selectedId), [objects, selectedId]);

  const selectedTarget = selectedId && positions[selectedId] ? positions[selectedId] : null;

  // Collapsed children sit invisibly inside their parent — no need to render them.
  const renderObjects = objects.filter(
    (o) => !o.parent_id || o.parent_id === explodedParentId
  );

  return (
    <Canvas
      dpr={[1, 1.75]}
      camera={{ position: [9, 7, 11], fov: 42 }}
      gl={{ antialias: true }}
      onPointerMissed={() => select(null)}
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

      {renderObjects.map((obj) => (
        <TwinObject
          key={obj.id}
          object={obj}
          position={positions[obj.id]}
          scale={obj.parent_id ? 0.55 : 1}
          dimmed={
            obj.id === explodedParentId || (selectedId !== null && !family.has(obj.id))
          }
          selected={selectedId === obj.id}
          hovered={hoveredId === obj.id}
          onSelect={() => select(obj.id)}
          onHover={(h) => hover(h ? obj.id : null)}
        />
      ))}

      <CameraRig target={selectedTarget} />
    </Canvas>
  );
}
