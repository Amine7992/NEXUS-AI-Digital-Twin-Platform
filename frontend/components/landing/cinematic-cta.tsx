"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useReducedMotion } from "@/hooks/use-reduced-motion";

/**
 * The landing page's single most important interaction: clicking through
 * into the app. The circular wipe covers the whole screen before we
 * navigate, so the route swap underneath is invisible — no flash, no blank
 * frame. With reduced motion, it's a plain navigation instead.
 */
export function CinematicCta({
  href,
  children,
}: {
  href: string;
  children: React.ReactNode;
}) {
  const router = useRouter();
  const reducedMotion = useReducedMotion();
  const [launching, setLaunching] = useState(false);

  function handleClick() {
    if (reducedMotion) {
      router.push(href);
      return;
    }
    setLaunching(true);
  }

  return (
    <>
      <Button
        size="lg"
        onClick={handleClick}
        disabled={launching}
        className="group h-14 gap-2 rounded-full bg-gradient-brand px-8 text-base font-medium text-white shadow-[0_0_40px_-8px_rgba(57,135,229,0.55)] transition-transform duration-300 hover:scale-[1.03] active:scale-[0.98]"
      >
        {children}
        <ArrowRight className="size-4 transition-transform duration-300 group-hover:translate-x-1" />
      </Button>

      {launching && (
        <motion.div
          className="fixed inset-0 z-100 flex items-center justify-center bg-background"
          initial={{ clipPath: "circle(0% at 50% 100%)" }}
          animate={{ clipPath: "circle(150% at 50% 100%)" }}
          transition={{ duration: 0.7, ease: [0.76, 0, 0.24, 1] }}
          onAnimationComplete={() => router.push(href)}
        >
          <div className="size-40 rounded-full bg-gradient-brand opacity-60 blur-3xl" />
        </motion.div>
      )}
    </>
  );
}
