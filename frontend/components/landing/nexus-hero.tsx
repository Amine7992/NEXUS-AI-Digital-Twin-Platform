"use client";

import { motion } from "framer-motion";
import { HeroScene } from "@/components/landing/hero-scene";
import { CinematicCta } from "@/components/landing/cinematic-cta";
import { useReducedMotion } from "@/hooks/use-reduced-motion";
import { EASE } from "@/lib/motion";

const fadeUp = {
  hidden: { opacity: 0, y: 16 },
  show: (delay: number) => ({
    opacity: 1,
    y: 0,
    transition: { delay, duration: 0.6, ease: EASE.entrance },
  }),
};

export function NexusHero() {
  const reducedMotion = useReducedMotion();

  return (
    <section className="relative flex min-h-screen w-full flex-col overflow-hidden">
      <div className="absolute inset-0">
        <HeroScene reducedMotion={reducedMotion} />
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-b from-transparent via-transparent to-background" />
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-transparent via-transparent to-background/40" />
      </div>

      <header className="relative z-10 flex items-center justify-between px-6 py-6 sm:px-10">
        <span className="text-sm font-semibold tracking-[0.2em] text-foreground/90">
          NEXUS
        </span>
        <span className="hidden text-xs tracking-[0.15em] text-muted-foreground sm:inline">
          AI DIGITAL TWIN PLATFORM
        </span>
      </header>

      <div className="relative z-10 flex flex-1 flex-col items-center justify-center px-6 text-center">
        <motion.span
          custom={0}
          initial="hidden"
          animate="show"
          variants={fadeUp}
          className="mb-6 inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.03] px-4 py-1.5 text-xs tracking-wide text-muted-foreground backdrop-blur"
        >
          <span className="size-1.5 rounded-full bg-status-good shadow-[0_0_8px_1px_var(--status-good)]" />
          Observe · Understand · Predict · Simulate · Decide
        </motion.span>

        <motion.h1
          custom={0.08}
          initial="hidden"
          animate="show"
          variants={fadeUp}
          className="text-hero text-gradient-brand font-semibold"
        >
          NEXUS
        </motion.h1>

        <motion.p
          custom={0.2}
          initial="hidden"
          animate="show"
          variants={fadeUp}
          className="mt-6 max-w-xl text-balance text-xl font-medium text-foreground/90 sm:text-2xl"
        >
          See your environment.
          <br />
          Understand it. Predict it.
        </motion.p>

        <motion.p
          custom={0.3}
          initial="hidden"
          animate="show"
          variants={fadeUp}
          className="mt-4 max-w-md text-pretty text-sm text-muted-foreground sm:text-base"
        >
          Turn any factory, hospital, campus, or facility into a living digital
          twin — connected to your data, explained by AI, and ready to
          simulate the decisions you haven&apos;t made yet.
        </motion.p>

        <motion.div
          custom={0.42}
          initial="hidden"
          animate="show"
          variants={fadeUp}
          className="mt-10"
        >
          <CinematicCta href="/command-center">Explore NEXUS</CinematicCta>
        </motion.div>
      </div>

      <div className="relative z-10 pb-8 text-center text-[11px] tracking-widest text-muted-foreground/70">
        DEMO ENVIRONMENT · SYNTHETIC DATA
      </div>
    </section>
  );
}
