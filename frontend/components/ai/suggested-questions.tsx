const QUESTIONS = [
  "Why is machine MBC-04 underperforming?",
  "What caused the increase in downtime?",
  "What are the most critical anomalies?",
  "What should I investigate first?",
  "What could happen in the next 24 hours?",
];

export function SuggestedQuestions({ onPick }: { onPick: (question: string) => void }) {
  return (
    <div className="flex flex-wrap justify-center gap-2">
      {QUESTIONS.map((q) => (
        <button
          key={q}
          type="button"
          onClick={() => onPick(q)}
          className="rounded-full border border-border bg-white/[0.02] px-3.5 py-1.5 text-xs text-muted-foreground transition-colors hover:bg-white/[0.06] hover:text-foreground"
        >
          {q}
        </button>
      ))}
    </div>
  );
}
