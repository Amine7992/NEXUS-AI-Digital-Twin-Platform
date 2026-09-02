"use client";

import { motion } from "framer-motion";
import { Eye, Lightbulb, MessageCircleQuestion, TrendingUp, FlaskConical, CheckCircle2 } from "lucide-react";
import { EASE } from "@/lib/motion";

const STEPS = [
  { icon: Eye, label: "Observe", detail: "Live state of every object" },
  { icon: Lightbulb, label: "Understand", detail: "Context behind the numbers" },
  { icon: MessageCircleQuestion, label: "Ask AI", detail: "Plain-language answers" },
  { icon: TrendingUp, label: "Predict", detail: "What happens next" },
  { icon: FlaskConical, label: "Simulate", detail: "Test a change safely" },
  { icon: CheckCircle2, label: "Decide", detail: "Act with confidence" },
];

export function LoopSection() {
  return (
    <section className="relative border-t border-border bg-background px-6 py-24 sm:px-10">
      <div className="mx-auto max-w-5xl">
        <motion.p
          initial={{ opacity: 0, y: 12 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-80px" }}
          transition={{ duration: 0.5, ease: EASE.entrance }}
          className="text-center text-xs font-medium tracking-[0.2em] text-muted-foreground"
        >
          THE NEXUS LOOP
        </motion.p>

        <div className="mt-10 grid grid-cols-2 gap-px overflow-hidden rounded-2xl border border-border bg-border sm:grid-cols-3 lg:grid-cols-6">
          {STEPS.map(({ icon: Icon, label, detail }, i) => (
            <motion.div
              key={label}
              initial={{ opacity: 0, y: 16 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-80px" }}
              transition={{ duration: 0.4, delay: i * 0.06, ease: EASE.entrance }}
              className="flex flex-col gap-3 bg-background px-5 py-8"
            >
              <Icon className="size-5 text-primary" strokeWidth={1.75} />
              <div>
                <div className="text-sm font-medium text-foreground">{label}</div>
                <div className="mt-1 text-xs text-muted-foreground">{detail}</div>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
