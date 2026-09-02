"use client";

import { Suspense, useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { ParticleField } from "@/components/three/particle-field";

function ParallaxRig({
  children,
  strength,
}: {
  children: React.ReactNode;
  strength: number;
}) {
  const group = useRef<THREE.Group>(null);

  useFrame((state) => {
    if (!group.current) return;
    const targetX = state.pointer.y * strength * 0.18;
    const targetY = state.pointer.x * strength * 0.28;
    group.current.rotation.x = THREE.MathUtils.lerp(group.current.rotation.x, targetX, 0.04);
    group.current.rotation.y = THREE.MathUtils.lerp(group.current.rotation.y, targetY, 0.04);
  });

  return <group ref={group}>{children}</group>;
}

export function HeroScene({ reducedMotion }: { reducedMotion: boolean }) {
  return (
    <Canvas
      dpr={[1, 1.75]}
      camera={{ position: [0, 0, 11], fov: 50 }}
      gl={{ antialias: true }}
      frameloop={reducedMotion ? "demand" : "always"}
    >
      <color attach="background" args={["#05060a"]} />
      <fog attach="fog" args={["#05060a", 7, 19]} />
      <Suspense fallback={null}>
        <ParallaxRig strength={reducedMotion ? 0 : 1}>
          <ParticleField animate={!reducedMotion} />
        </ParallaxRig>
      </Suspense>
    </Canvas>
  );
}
