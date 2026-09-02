"use client";

import { useMemo, useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { useReducedMotion } from "@/hooks/use-reduced-motion";

const CRITICAL = new THREE.Color("#d03b3b");
const WARNING = new THREE.Color("#fab219");
const GOOD = new THREE.Color("#0ca30c");

function scoreColor(score: number) {
  if (score < 50) return CRITICAL.clone().lerp(WARNING, score / 50);
  return WARNING.clone().lerp(GOOD, (score - 50) / 50);
}

function Orb({ score, animate }: { score: number; animate: boolean }) {
  const outer = useRef<THREE.Mesh>(null);
  const ring1 = useRef<THREE.Mesh>(null);
  const ring2 = useRef<THREE.Mesh>(null);
  const color = useMemo(() => scoreColor(score), [score]);

  useFrame((state, delta) => {
    if (!animate) return;
    if (outer.current) outer.current.rotation.y += delta * 0.15;
    if (ring1.current) ring1.current.rotation.z += delta * 0.12;
    if (ring2.current) ring2.current.rotation.x += delta * -0.09;
  });

  return (
    <group>
      <mesh>
        <icosahedronGeometry args={[1.15, 1]} />
        <meshBasicMaterial color={color} transparent opacity={0.5} wireframe />
      </mesh>
      <mesh ref={outer}>
        <icosahedronGeometry args={[1.4, 1]} />
        <meshBasicMaterial color={color} transparent opacity={0.18} wireframe />
      </mesh>
      <mesh ref={ring1} rotation={[Math.PI / 2.4, 0, 0]}>
        <torusGeometry args={[1.9, 0.006, 8, 96]} />
        <meshBasicMaterial color={color} transparent opacity={0.35} />
      </mesh>
      <mesh ref={ring2} rotation={[0, 0, Math.PI / 3]}>
        <torusGeometry args={[2.15, 0.004, 8, 96]} />
        <meshBasicMaterial color={color} transparent opacity={0.2} />
      </mesh>
      <mesh>
        <sphereGeometry args={[0.55, 24, 24]} />
        <meshBasicMaterial color={color} transparent opacity={0.35} />
      </mesh>
    </group>
  );
}

export function HealthOrb({ score }: { score: number }) {
  const reducedMotion = useReducedMotion();

  return (
    <Canvas
      dpr={[1, 1.75]}
      camera={{ position: [0, 0, 5], fov: 45 }}
      gl={{ antialias: true, alpha: true }}
      frameloop={reducedMotion ? "demand" : "always"}
    >
      <Orb score={score} animate={!reducedMotion} />
    </Canvas>
  );
}
