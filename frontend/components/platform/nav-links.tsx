"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/command-center", label: "Command Center" },
  { href: "/digital-twin", label: "Digital Twin" },
  { href: "/builder", label: "Builder" },
  { href: "/analytics", label: "Analytics" },
  { href: "/ai", label: "AI Intelligence" },
  { href: "/simulation", label: "Simulation Lab" },
  { href: "/timeline", label: "Timeline" },
];

export function NavLinks() {
  const pathname = usePathname();

  return (
    <nav className="flex items-center gap-1">
      {LINKS.map((link) => {
        const active = pathname === link.href;
        return (
          <Link
            key={link.href}
            href={link.href}
            className={cn(
              "rounded-full px-3 py-1.5 text-sm transition-colors",
              active
                ? "bg-white/[0.06] text-foreground"
                : "text-muted-foreground hover:text-foreground"
            )}
          >
            {link.label}
          </Link>
        );
      })}
    </nav>
  );
}
