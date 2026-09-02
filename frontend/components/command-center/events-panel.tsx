import { Activity } from "lucide-react";
import { Panel } from "@/components/command-center/panel";
import type { EventSummary } from "@/types/command-center";

function relativeTime(iso: string) {
  const diffMs = Date.now() - new Date(iso).getTime();
  const minutes = Math.round(diffMs / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.round(hours / 24)}d ago`;
}

export function EventsPanel({ events }: { events: EventSummary[] }) {
  return (
    <Panel title="Recent Events" icon={Activity} className="h-full">
      {events.length === 0 ? (
        <p className="text-sm text-muted-foreground">No recent events.</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {events.map((event) => (
            <li key={event.id} className="flex items-start justify-between gap-3 text-sm">
              <span className="text-foreground/90">{event.title}</span>
              <span className="shrink-0 text-xs text-muted-foreground">
                {relativeTime(event.created_at)}
              </span>
            </li>
          ))}
        </ul>
      )}
    </Panel>
  );
}
