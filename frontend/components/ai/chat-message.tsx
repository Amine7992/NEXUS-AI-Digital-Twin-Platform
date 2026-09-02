import { Sparkles, User, Database, AlertTriangle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import type { ChatEntry } from "@/hooks/use-ai-chat";

const CONFIDENCE_LABEL: Record<string, string> = {
  high: "High confidence",
  medium: "Medium confidence",
  low: "Low confidence",
};

export function ChatMessageBubble({ entry }: { entry: ChatEntry }) {
  const isUser = entry.role === "user";

  return (
    <div className={`flex gap-3 ${isUser ? "flex-row-reverse" : ""}`}>
      <div
        className={`flex size-7 shrink-0 items-center justify-center rounded-full ${
          isUser ? "bg-white/[0.06]" : "bg-gradient-brand"
        }`}
      >
        {isUser ? (
          <User className="size-3.5 text-foreground/80" />
        ) : (
          <Sparkles className="size-3.5 text-white" />
        )}
      </div>

      <div className={`flex max-w-[75%] flex-col gap-2 ${isUser ? "items-end" : "items-start"}`}>
        <div
          className={`rounded-2xl px-4 py-2.5 text-sm ${
            isUser ? "bg-primary text-primary-foreground" : "glass-panel text-foreground/90"
          }`}
        >
          {entry.content}
        </div>

        {entry.meta?.available && (
          <div className="flex flex-wrap items-center gap-1.5">
            {entry.meta.confidence && (
              <Badge variant="outline" className="text-[10px]">
                {CONFIDENCE_LABEL[entry.meta.confidence]}
              </Badge>
            )}
            {entry.meta.provider && (
              <span className="text-[10px] text-muted-foreground/70">via {entry.meta.provider}</span>
            )}
          </div>
        )}

        {entry.meta?.available && entry.meta.data_used.length > 0 && (
          <details className="w-full text-xs text-muted-foreground">
            <summary className="flex cursor-pointer items-center gap-1.5 select-none">
              <Database className="size-3" /> Data used
            </summary>
            <ul className="mt-1.5 flex flex-col gap-0.5 pl-4">
              {entry.meta.data_used.map((d) => (
                <li key={d} className="list-disc">
                  {d}
                </li>
              ))}
            </ul>
          </details>
        )}

        {entry.meta?.available && entry.meta.related_alerts.length > 0 && (
          <div className="flex w-full flex-col gap-1.5">
            <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <AlertTriangle className="size-3" /> Related alerts
            </span>
            {entry.meta.related_alerts.map((a) => (
              <div
                key={a.id}
                className="rounded-lg border border-border bg-white/[0.02] px-2.5 py-1.5 text-xs"
              >
                <span className="font-medium text-foreground/90">{a.title}</span>
                <span className="ml-1.5 text-muted-foreground">· {a.environment_name}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
