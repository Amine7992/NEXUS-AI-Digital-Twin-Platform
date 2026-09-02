/** Shared animation tokens so GSAP/Framer Motion transitions stay consistent across the app. */
export const EASE = {
  standard: [0.22, 1, 0.36, 1] as const, // fast-out, gentle settle — most UI transitions
  entrance: [0.16, 1, 0.3, 1] as const, // panels/pages arriving
  exit: [0.7, 0, 0.84, 0] as const, // panels/pages leaving
};

export const DURATION = {
  fast: 0.15,
  base: 0.3,
  slow: 0.5,
  cinematic: 0.9, // full-screen route transitions (landing → app)
};
