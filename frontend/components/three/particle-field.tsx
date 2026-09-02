"use client";

import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";

const BLUE = new THREE.Color("#3987e5");
const VIOLET = new THREE.Color("#9085e9");

interface ParticleFieldProps {
  count?: number;
  radius?: number;
  animate?: boolean;
}

/**
 * Deterministic PRNG (mulberry32) instead of Math.random(): the field's
 * layout only needs to look organic, not to vary between renders, and a
 * pure function of a seed keeps this eligible for React Compiler
 * memoization instead of being flagged as an impure render-phase call.
 */
function mulberry32(seed: number) {
  let state = seed;
  return () => {
    state = (state + 0x6d2b79f5) | 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Ambient particle/node/data-line field — the "living" abstract environment
 * used behind the landing hero. Positions and connections are computed once
 * (useMemo) and reused every frame; the only per-frame work is a cheap
 * rotation, so this stays light even at a few hundred nodes.
 */
export function ParticleField({ count = 700, radius = 9, animate = true }: ParticleFieldProps) {
  const pointsRef = useRef<THREE.Points>(null);
  const linesRef = useRef<THREE.LineSegments>(null);

  const { positions, colors, linePositions } = useMemo(() => {
    const random = mulberry32(1337);
    const positions = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);
    const points: THREE.Vector3[] = [];

    for (let i = 0; i < count; i++) {
      const r = radius * Math.cbrt(random());
      const theta = random() * Math.PI * 2;
      const phi = Math.acos(2 * random() - 1);
      const v = new THREE.Vector3(
        r * Math.sin(phi) * Math.cos(theta),
        r * Math.sin(phi) * Math.sin(theta) * 0.55,
        r * Math.cos(phi) * 0.9
      );
      positions[i * 3] = v.x;
      positions[i * 3 + 1] = v.y;
      positions[i * 3 + 2] = v.z;
      points.push(v);

      const mixed = BLUE.clone().lerp(VIOLET, random());
      colors[i * 3] = mixed.r;
      colors[i * 3 + 1] = mixed.g;
      colors[i * 3 + 2] = mixed.b;
    }

    // A sparse subset acts as "network nodes" — connect each to its nearest
    // neighbor within range so the field reads as data, not noise.
    const nodeIndices = points.map((_, i) => i).filter((i) => i % 13 === 0);
    const maxDist = radius * 0.32;
    const linePts: number[] = [];
    for (const i of nodeIndices) {
      let bestJ = -1;
      let bestD = Infinity;
      for (const j of nodeIndices) {
        if (i === j) continue;
        const d = points[i].distanceTo(points[j]);
        if (d < bestD) {
          bestD = d;
          bestJ = j;
        }
      }
      if (bestJ !== -1 && bestD < maxDist) {
        linePts.push(
          points[i].x,
          points[i].y,
          points[i].z,
          points[bestJ].x,
          points[bestJ].y,
          points[bestJ].z
        );
      }
    }

    return { positions, colors, linePositions: new Float32Array(linePts) };
  }, [count, radius]);

  useFrame((state, delta) => {
    if (!animate) return;
    const t = state.clock.elapsedTime;
    if (pointsRef.current) {
      pointsRef.current.rotation.y += delta * 0.025;
      pointsRef.current.rotation.x = Math.sin(t * 0.05) * 0.06;
    }
    if (linesRef.current && pointsRef.current) {
      linesRef.current.rotation.y = pointsRef.current.rotation.y;
      linesRef.current.rotation.x = pointsRef.current.rotation.x;
    }
  });

  return (
    <group>
      <points ref={pointsRef}>
        <bufferGeometry>
          <bufferAttribute attach="attributes-position" args={[positions, 3]} />
          <bufferAttribute attach="attributes-color" args={[colors, 3]} />
        </bufferGeometry>
        <pointsMaterial
          size={0.055}
          vertexColors
          transparent
          opacity={0.85}
          sizeAttenuation
          depthWrite={false}
          blending={THREE.AdditiveBlending}
        />
      </points>
      <lineSegments ref={linesRef}>
        <bufferGeometry>
          <bufferAttribute attach="attributes-position" args={[linePositions, 3]} />
        </bufferGeometry>
        <lineBasicMaterial color="#3987e5" transparent opacity={0.12} depthWrite={false} />
      </lineSegments>
    </group>
  );
}
