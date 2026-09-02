"use client";

import { useRef, useState } from "react";
import { Upload } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { uploadCsv } from "@/hooks/use-data-import";
import type { ImportSummary } from "@/types/data-import";

export function ImportDataDialog({
  environmentId,
  disabled,
  onImported,
}: {
  environmentId: string | null;
  disabled: boolean;
  onImported: () => void;
}) {
  const [open, setOpen] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<ImportSummary | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!environmentId || !file) return;
    setSubmitting(true);
    const summary = await uploadCsv(environmentId, file);
    setSubmitting(false);
    if (summary) {
      setResult(summary);
      onImported();
    }
  }

  function reset() {
    setFile(null);
    setResult(null);
    if (inputRef.current) inputRef.current.value = "";
  }

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => {
        setOpen(next);
        if (!next) reset();
      }}
    >
      <DialogTrigger asChild>
        <Button variant="outline" size="sm" className="w-full" disabled={disabled}>
          <Upload className="size-3.5" />
          Import CSV
        </Button>
      </DialogTrigger>
      <DialogContent>
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle>Import metrics from CSV</DialogTitle>
            <DialogDescription>
              Columns: <code>object_name, key, value</code> (optional: <code>unit, recorded_at</code>).
              Object names must match objects already in this environment.
            </DialogDescription>
          </DialogHeader>

          <div className="flex flex-col gap-4 py-4">
            <input
              ref={inputRef}
              type="file"
              accept=".csv"
              required
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
              className="text-sm text-muted-foreground file:mr-3 file:rounded-lg file:border-0 file:bg-white/[0.06] file:px-3 file:py-1.5 file:text-sm file:text-foreground hover:file:bg-white/[0.1]"
            />

            {result && (
              <div className="glass-panel rounded-xl p-3 text-sm">
                <p className="text-foreground/90">
                  Imported <span className="font-medium">{result.rows_imported}</span> rows, skipped{" "}
                  <span className="font-medium">{result.rows_skipped}</span>.
                </p>
                {result.skipped_rows.length > 0 && (
                  <ul className="mt-2 max-h-32 space-y-1 overflow-y-auto text-xs text-muted-foreground">
                    {result.skipped_rows.map((s) => (
                      <li key={s.row}>
                        Row {s.row}: {s.reason}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </div>

          <DialogFooter>
            <Button type="submit" disabled={submitting || !file}>
              {submitting ? "Importing…" : "Import"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
