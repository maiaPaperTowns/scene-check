"use client";

import { useEffect, useRef, useState } from "react";
import { eventsUrl, getAnalysisStatus } from "./api";
import type { AgentRun } from "./types";

/**
 * Live agent progress via Server-Sent Events, with a polling fallback if the
 * EventSource connection fails (e.g. a proxy that buffers/strips SSE). This
 * is what powers "Visibility of System Status" -- the run's real step
 * transitions, not a fake progress bar.
 */
export function useAnalysisStream(productionId: string) {
  const [run, setRun] = useState<AgentRun | null>(null);
  const [connected, setConnected] = useState(false);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    let cancelled = false;
    let es: EventSource | null = null;

    const startPolling = () => {
      if (pollRef.current) return;
      pollRef.current = setInterval(async () => {
        try {
          const status = await getAnalysisStatus(productionId);
          if (!cancelled && status.run) setRun(status.run);
          if (status.analysis_status === "COMPLETED" || status.analysis_status === "FAILED") {
            if (pollRef.current) clearInterval(pollRef.current);
            pollRef.current = null;
          }
        } catch {
          // keep polling; a transient network blip shouldn't kill progress UI
        }
      }, 2000);
    };

    try {
      es = new EventSource(eventsUrl(productionId));
      es.onopen = () => setConnected(true);
      es.onmessage = (event) => {
        if (!event.data || event.data.startsWith(":")) return;
        try {
          const parsed: AgentRun = JSON.parse(event.data);
          if (!cancelled) setRun(parsed);
        } catch {
          // ignore malformed frame
        }
      };
      es.onerror = () => {
        setConnected(false);
        es?.close();
        startPolling();
      };
    } catch {
      startPolling();
    }

    return () => {
      cancelled = true;
      es?.close();
      if (pollRef.current) clearInterval(pollRef.current);
    };
  }, [productionId]);

  return { run, connected };
}
