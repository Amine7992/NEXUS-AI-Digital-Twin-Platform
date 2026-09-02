"use client";

import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";
import { api } from "@/lib/api";
import type { ImportRecord, ImportSummary } from "@/types/data-import";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function useImportHistory(environmentId: string | null) {
  const [history, setHistory] = useState<ImportRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [reloadToken, setReloadToken] = useState(0);
  const reload = useCallback(() => setReloadToken((t) => t + 1), []);

  useEffect(() => {
    if (!environmentId) return;
    let cancelled = false;

    async function load(id: string) {
      setLoading(true);
      try {
        const res = await api.get<ImportRecord[]>(`/api/v1/environments/${id}/imports`);
        if (!cancelled) setHistory(res);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load(environmentId);
    return () => {
      cancelled = true;
    };
  }, [environmentId, reloadToken]);

  return { history: environmentId ? history : [], loading: environmentId ? loading : false, reload };
}

/** Bypasses `lib/api.ts`'s JSON helper — a multipart upload needs the
 * browser to set its own `Content-Type` boundary, not `application/json`. */
export async function uploadCsv(environmentId: string, file: File): Promise<ImportSummary | null> {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${API_URL}/api/v1/environments/${environmentId}/import`, {
    method: "POST",
    credentials: "include",
    body: formData,
  });

  if (!res.ok) {
    let message = res.statusText;
    try {
      const body = await res.json();
      message = body.detail ?? message;
    } catch {
      // no JSON body
    }
    toast.error(message);
    return null;
  }

  const summary = (await res.json()) as ImportSummary;
  if (summary.rows_skipped > 0) {
    toast.warning(`Imported ${summary.rows_imported} rows, skipped ${summary.rows_skipped}`);
  } else {
    toast.success(`Imported ${summary.rows_imported} rows`);
  }
  return summary;
}
