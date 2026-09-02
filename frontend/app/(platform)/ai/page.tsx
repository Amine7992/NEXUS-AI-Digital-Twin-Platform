"use client";

import { useEffect, useRef } from "react";
import { Sparkles } from "lucide-react";
import { ChatMessageBubble } from "@/components/ai/chat-message";
import { ChatInput } from "@/components/ai/chat-input";
import { SuggestedQuestions } from "@/components/ai/suggested-questions";
import { useAiChat } from "@/hooks/use-ai-chat";

export default function AiIntelligencePage() {
  const { entries, sending, send } = useAiChat();
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [entries.length, sending]);

  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-4 p-6 sm:p-8">
      <div>
        <span className="text-xs font-medium tracking-[0.2em] text-muted-foreground">
          NEXUS INTELLIGENCE
        </span>
        <h1 className="mt-1 text-2xl font-semibold text-foreground">Ask about your environment</h1>
      </div>

      <div className="flex flex-1 flex-col gap-4 overflow-y-auto py-2">
        {entries.length === 0 ? (
          <div className="flex flex-1 flex-col items-center justify-center gap-6 text-center">
            <div className="flex size-12 items-center justify-center rounded-2xl bg-gradient-brand">
              <Sparkles className="size-6 text-white" />
            </div>
            <p className="max-w-sm text-sm text-muted-foreground">
              Answers are grounded only in your real data — if there isn&apos;t enough to answer,
              NEXUS Intelligence says so instead of guessing.
            </p>
            <SuggestedQuestions onPick={send} />
          </div>
        ) : (
          <>
            {entries.map((entry) => (
              <ChatMessageBubble key={entry.id} entry={entry} />
            ))}
            {sending && (
              <div className="flex items-center gap-2 pl-10 text-xs text-muted-foreground">
                <span className="size-1.5 animate-pulse rounded-full bg-primary" />
                Thinking…
              </div>
            )}
            <div ref={bottomRef} />
          </>
        )}
      </div>

      <ChatInput onSend={send} disabled={sending} />
    </main>
  );
}
