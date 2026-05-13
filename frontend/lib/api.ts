// lib/api.ts – typed helpers for the FastAPI backend

const BASE = "/api";

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) throw new Error(`API ${path} → ${res.status}`);
  return res.json();
}

// ── Types ────────────────────────────────────────────────────

export interface StaffMember {
  id: number;
  name: string;
  staff_type: string;
  current_status: "free" | "busy" | "offline";
  created_at: string;
}

export interface QueueEntry {
  id: number;
  customer_id: number;
  customer_name: string;
  assigned_staff_id: number | null;
  assigned_staff_name: string | null;
  status: "waiting" | "in_service" | "completed";
  created_at: string;
}

export interface QueueStats {
  waiting: number;
  in_service: number;
  completed_today: number;
  total_active: number;
}

export interface StaffStats {
  total: number;
  free: number;
  busy: number;
  offline: number;
}

export interface MusicStatus {
  playing: boolean;
  category: string | null;
  track: string | null;
}

// ── Endpoints ────────────────────────────────────────────────

export const api = {
  staff: {
    list:        ()                           => apiFetch<StaffMember[]>("/staff/"),
    stats:       ()                           => apiFetch<StaffStats>("/staff/stats"),
    setStatus:   (id: number, status: string) =>
      apiFetch(`/staff/${id}/status`, { method: "PATCH", body: JSON.stringify({ status }) }),
  },
  queue: {
    list:        ()                           => apiFetch<QueueEntry[]>("/queue/"),
    stats:       ()                           => apiFetch<QueueStats>("/queue/stats"),
    setStatus:   (id: number, status: string) =>
      apiFetch(`/queue/${id}/status`, { method: "POST", body: JSON.stringify({ status }) }),
    remove:      (id: number)                 =>
      apiFetch(`/queue/${id}`, { method: "DELETE" }),
  },
  music: {
    status:      ()                           => apiFetch<MusicStatus>("/music/status"),
    play:        (category: string)           =>
      apiFetch("/music/play", { method: "POST", body: JSON.stringify({ category }) }),
    stop:        ()                           => apiFetch("/music/stop", { method: "POST" }),
  },
  camera: {
    start:       ()                           => apiFetch("/camera/start", { method: "POST" }),
    stop:        ()                           => apiFetch("/camera/stop",  { method: "POST" }),
  },
  voice: {
    logs:        ()                           => apiFetch<{id:number;message:string;created_at:string}[]>("/voice/logs"),
  },
};
