"use client";

import { useEffect, useRef } from "react";
import { animate, useMotionValue, useMotionValueEvent } from "framer-motion";
import { useReducedMotion } from "@/hooks/use-reduced-motion";

/**
 * Counts up to `value` on mount/change. Writes to the DOM directly via a
 * motion-value listener instead of React state, so the animation doesn't
 * re-render the component on every frame.
 */
export function AnimatedNumber({
  value,
  decimals = 1,
  suffix = "",
}: {
  value: number;
  decimals?: number;
  suffix?: string;
}) {
  const reducedMotion = useReducedMotion();
  const motionValue = useMotionValue(0);
  const spanRef = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    if (reducedMotion) {
      motionValue.set(value);
      return;
    }
    const controls = animate(motionValue, value, { duration: 1.1, ease: [0.16, 1, 0.3, 1] });
    return () => controls.stop();
  }, [value, reducedMotion, motionValue]);

  useMotionValueEvent(motionValue, "change", (latest) => {
    if (spanRef.current) spanRef.current.textContent = `${latest.toFixed(decimals)}${suffix}`;
  });

  return (
    <span ref={spanRef}>
      {value.toFixed(decimals)}
      {suffix}
    </span>
  );
}
