"use client";

import { useEffect, useState } from "react";

const WS_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/^http/, "ws");

export interface LiveMetricUpdate {
  type: "metric_update";
  object_id: string;
  key: string;
  value: number;
  unit: string | null;
  recorded_at: string;
}

/** Live metric_update events for one environment, keyed by `${object_id}:${key}`.
 * Best-effort: connects when an environmentId is given, silently gives up if
 * the socket can't connect (the rest of the app already works from polled
 * data, this only layers live updates on top). */
export function useLiveMetrics(environmentId: string | null) {
  const [updates, setUpdates] = useState<Record<string, LiveMetricUpdate>>({});
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    if (!environmentId) return;

    const socket = new WebSocket(`${WS_URL}/api/v1/ws/environments/${environmentId}`);

    socket.onopen = () => setConnected(true);
    socket.onclose = () => setConnected(false);
    socket.onerror = () => setConnected(false);
    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data) as LiveMetricUpdate;
        if (data.type !== "metric_update") return;
        setUpdates((prev) => ({ ...prev, [`${data.object_id}:${data.key}`]: data }));
      } catch {
        // ignore malformed frames
      }
    };

    return () => {
      socket.close();
    };
  }, [environmentId]);

  return { updates, connected };
}
