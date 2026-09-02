import Link from "next/link";
import { AuthProvider } from "@/components/auth/auth-provider";
import { UserMenu } from "@/components/auth/user-menu";
import { NavLinks } from "@/components/platform/nav-links";

export default function PlatformLayout({ children }: { children: React.ReactNode }) {
  return (
    <AuthProvider>
      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-border px-6 py-3">
          <div className="flex items-center gap-6">
            <Link href="/command-center" className="text-sm font-semibold tracking-[0.2em]">
              NEXUS
            </Link>
            <NavLinks />
          </div>
          <UserMenu />
        </header>
        <div className="flex flex-1 flex-col">{children}</div>
      </div>
    </AuthProvider>
  );
}
