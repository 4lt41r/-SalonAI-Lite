"use client";
import { QueueEntry, api } from "@/lib/api";

const STATUS_STYLE: Record<string, { bg: string; text: string; label: string }> = {
  waiting:    { bg: "#1e3a5f", text: "#60a5fa", label: "Waiting" },
  in_service: { bg: "#1a3327", text: "#4ade80", label: "In service" },
  completed:  { bg: "#1f2937", text: "#6b7280", label: "Completed" },
};

interface QueueCardProps {
  entry: QueueEntry;
  position: number;
  onUpdate: () => void;
}

export default function QueueCard({ entry, position, onUpdate }: QueueCardProps) {
  const style = STATUS_STYLE[entry.status];

  async function advance() {
    const next = entry.status === "waiting" ? "in_service" : "completed";
    await api.queue.setStatus(entry.id, next);
    onUpdate();
  }

  async function remove() {
    await api.queue.remove(entry.id);
    onUpdate();
  }

  const waitMins = Math.floor(
    (Date.now() - new Date(entry.created_at).getTime()) / 60000
  );

  return (
    <div
      className="rounded-xl p-4 flex items-center gap-4"
      style={{ background: "var(--bg-card)", border: "1px solid var(--bg-border)" }}
    >
      {/* Position badge */}
      <div className="w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold bg-purple-900 text-purple-300 shrink-0">
        {position}
      </div>

      {/* Info */}
      <div className="flex-1 min-w-0">
        <p className="font-medium text-white truncate">{entry.customer_name}</p>
        <p className="text-xs text-gray-500">
          {entry.assigned_staff_name
            ? `→ ${entry.assigned_staff_name}`
            : "Unassigned"}
          {" · "}
          {waitMins}m ago
        </p>
      </div>

      {/* Status badge */}
      <span
        className="text-xs font-medium px-2 py-0.5 rounded-full shrink-0"
        style={{ background: style.bg, color: style.text }}
      >
        {style.label}
      </span>

      {/* Actions */}
      <div className="flex gap-2 shrink-0">
        {entry.status !== "completed" && (
          <button
            onClick={advance}
            className="text-xs px-3 py-1 rounded-lg bg-purple-800 hover:bg-purple-700 text-purple-200 transition-colors"
          >
            {entry.status === "waiting" ? "Start" : "Done"}
          </button>
        )}
        <button
          onClick={remove}
          className="text-xs px-2 py-1 rounded-lg hover:bg-red-900 text-gray-500 hover:text-red-300 transition-colors"
        >
          ✕
        </button>
      </div>
    </div>
  );
}
