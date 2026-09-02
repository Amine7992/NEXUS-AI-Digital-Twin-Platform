import { NexusHero } from "@/components/landing/nexus-hero";
import { LoopSection } from "@/components/landing/loop-section";
import { SiteFooter } from "@/components/landing/site-footer";

export default function LandingPage() {
  return (
    <main className="flex flex-1 flex-col">
      <NexusHero />
      <LoopSection />
      <SiteFooter />
    </main>
  );
}
