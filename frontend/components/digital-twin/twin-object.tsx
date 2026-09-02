"use client";

import { useRef } from "react";
import { useFrame, type ThreeEvent } from "@react-three/fiber";
import { Html } from "@react-three/drei";
import * as THREE from "three";
import { STATUS_COLOR, geometryFor } from "@/components/digital-twin/object-visuals";
import type { EnvironmentObjectNode } from "@/types/digital-twin";

export function TwinObject({
  object,
  position,
  scale = 1,
  dimmed,
  selected,
  hovered,
  onSelect,
  onHover,
}: {
  object: EnvironmentObjectNode;
  /** Target world position — the group lerps toward this every frame rather
   * than snapping, so explode/collapse and any future "move object" reads
   * as motion instead of a jump cut. */
  position: [number, number, number];
  scale?: number;
  dimmed: boolean;
  selected: boolean;
  hovered: boolean;
  onSelect: () => void;
  onHover: (hovering: boolean) => void;
}) {
  const groupRef = useRef<THREE.Group>(null);
  const meshRef = useRef<THREE.Mesh>(null);
  const initialized = useRef(false);
  // Initial value only (useRef ignores later args) — set once, straight to
  // the correct starting position, so the object doesn't fly in from the
  // origin on mount. useFrame below keeps it current every frame after that.
  const targetVec = useRef(new THREE.Vector3(position[0], position[1], position[2]));
  const geometry = geometryFor(object.type);
  const color = STATUS_COLOR[object.status];
  const size = geometry.size.map((s) => s * scale) as [number, number, number];

  useFrame(() => {
    targetVec.current.set(position[0], position[1], position[2]);
    if (groupRef.current) {
      groupRef.current.position.lerp(targetVec.current, 0.12);
    }
    if (!meshRef.current) return;
    const targetOpacity = dimmed ? 0.12 : 1;
    const material = meshRef.current.material as THREE.MeshStandardMaterial;
    material.opacity = THREE.MathUtils.lerp(material.opacity, targetOpacity, 0.12);
  });

  function handleClick(e: ThreeEvent<MouseEvent>) {
    e.stopPropagation();
    onSelect();
  }

  return (
    <group
      ref={(node) => {
        groupRef.current = node;
        if (node && !initialized.current) {
          node.position.copy(targetVec.current);
          initialized.current = true;
        }
      }}
    >
      <mesh
        ref={meshRef}
        onClick={handleClick}
        onPointerOver={(e) => {
          e.stopPropagation();
          onHover(true);
        }}
        onPointerOut={() => onHover(false)}
      >
        {geometry.kind === "sphere" ? (
          <sphereGeometry args={[size[0], 20, 20]} />
        ) : (
          <boxGeometry args={size} />
        )}
        <meshStandardMaterial
          color={color}
          transparent
          opacity={1}
          roughness={0.45}
          metalness={0.25}
          emissive={selected ? color : "#000000"}
          emissiveIntensity={selected ? 0.4 : 0}
        />
      </mesh>

      {selected && (
        <mesh>
          {geometry.kind === "sphere" ? (
            <sphereGeometry args={[size[0] * 1.25, 20, 20]} />
          ) : (
            <boxGeometry args={[size[0] * 1.2, size[1] * 1.2, size[2] * 1.2]} />
          )}
          <meshBasicMaterial color={color} wireframe transparent opacity={0.5} />
        </mesh>
      )}

      {(hovered || selected) && !dimmed && (
        <Html distanceFactor={10} position={[0, size[1] / 2 + 0.35, 0]} center occlude>
          <div className="pointer-events-none flex items-center gap-1.5 rounded-full border border-white/10 bg-black/70 px-2.5 py-1 text-[11px] whitespace-nowrap text-white backdrop-blur">
            <span className="size-1.5 rounded-full" style={{ backgroundColor: color }} />
            {object.name}
          </div>
        </Html>
      )}
    </group>
  );
}
