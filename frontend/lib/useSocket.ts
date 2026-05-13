"use client";
// lib/useSocket.ts – subscribes to backend WebSocket events

import { useEffect, useRef, useCallback } from "react";

export type WSEvent = {
  event: "face_detected" | "queue_updated" | "staff_updated" | "voice_log";
  data: Record<string, unknown>;
};

export function useSocket(onMessage: (e: WSEvent) => void) {
  const ws = useRef<WebSocket | null>(null);
  const cb  = useRef(onMessage);
  cb.current = onMessage;

  useEffect(() => {
    const WS_URL = process.env.NEXT_PUBLIC_WS_URL ?? "ws://localhost:8000/ws";

    function connect() {
      const socket = new WebSocket(WS_URL);
      ws.current = socket;

      socket.onmessage = (ev) => {
        try {
          const parsed = JSON.parse(ev.data) as WSEvent;
          cb.current(parsed);
        } catch { /* ignore malformed */ }
      };

      socket.onclose = () => {
        // Auto-reconnect after 2 s
        setTimeout(connect, 2000);
      };
    }

    connect();
    return () => ws.current?.close();
  }, []);

  const send = useCallback((text: string) => {
    ws.current?.readyState === WebSocket.OPEN && ws.current.send(text);
  }, []);

  return { send };
}
