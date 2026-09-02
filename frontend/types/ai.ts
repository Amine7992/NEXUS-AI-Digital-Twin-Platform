import type { AlertSummary } from "@/types/command-center";

export interface AiChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface AiAskRequest {
  question: string;
  history: AiChatMessage[];
}

export interface AiAskResponse {
  available: boolean;
  answer?: string | null;
  confidence?: "high" | "medium" | "low" | null;
  provider?: string | null;
  reason?: string | null;
  data_used: string[];
  related_alerts: AlertSummary[];
  insufficient_data: boolean;
}
