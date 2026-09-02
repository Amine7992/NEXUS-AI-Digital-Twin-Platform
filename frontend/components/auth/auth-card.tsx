import Link from "next/link";

export function AuthCard({
  title,
  subtitle,
  children,
  footer,
}: {
  title: string;
  subtitle: string;
  children: React.ReactNode;
  footer: React.ReactNode;
}) {
  return (
    <div className="flex flex-1 items-center justify-center px-6 py-16">
      <div className="glass-panel w-full max-w-sm rounded-2xl p-8">
        <div className="mb-6 text-center">
          <Link
            href="/"
            className="text-xs font-semibold tracking-[0.2em] text-muted-foreground transition-colors hover:text-foreground"
          >
            NEXUS
          </Link>
          <h1 className="mt-3 text-2xl font-semibold text-foreground">{title}</h1>
          <p className="mt-1 text-sm text-muted-foreground">{subtitle}</p>
        </div>
        {children}
        <div className="mt-6 text-center text-sm text-muted-foreground">{footer}</div>
      </div>
    </div>
  );
}
