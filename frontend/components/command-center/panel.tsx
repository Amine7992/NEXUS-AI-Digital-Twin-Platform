import type { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

export function Panel({
  title,
  icon: Icon,
  action,
  children,
  className,
}: {
  title: string;
  icon?: LucideIcon;
  action?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={cn("glass-panel flex flex-col rounded-2xl p-5", className)}>
      <div className="mb-4 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-sm font-medium text-foreground/90">
          {Icon && <Icon className="size-4 text-muted-foreground" strokeWidth={1.75} />}
          {title}
        </div>
        {action}
      </div>
      {children}
    </div>
  );
}
