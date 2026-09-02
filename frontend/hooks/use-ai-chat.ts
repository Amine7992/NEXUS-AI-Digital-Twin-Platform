"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import type { AiAskResponse, AiChatMessage } from "@/types/ai";

export interface ChatEntry {
  id: string;
  role: "user" | "assistant";
  content: string;
  meta?: AiAskResponse;
}

const MAX_HISTORY = 12;

export function useAiChat() {
  const [entries, setEntries] = useState<ChatEntry[]>([]);
  const [sending, setSending] = useState(false);

  async function send(question: string) {
    const trimmed = question.trim();
    if (!trimmed || sending) return;

    const history: AiChatMessage[] = entries
      .slice(-MAX_HISTORY)
      .map((e) => ({ role: e.role, content: e.content }));

    setEntries((prev) => [...prev, { id: crypto.randomUUID(), role: "user", content: trimmed }]);
    setSending(true);

    try {
      const response = await api.post<AiAskResponse>("/api/v1/ai/ask", {
        question: trimmed,
        history,
      });
      const content = response.available
        ? (response.answer ?? "")
        : (response.reason ?? "AI is unavailable right now.");
      setEntries((prev) => [
        ...prev,
        { id: crypto.randomUUID(), role: "assistant", content, meta: response },
      ]);
    } catch {
      setEntries((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: "Something went wrong reaching the AI service.",
        },
      ]);
    } finally {
      setSending(false);
    }
  }

  return { entries, sending, send };
}
