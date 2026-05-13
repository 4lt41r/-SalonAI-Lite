"use client";

interface VoiceLogProps {
  logs: string[];
}

export default function VoiceLog({ logs }: VoiceLogProps) {
  return (
    <div
      className="rounded-xl p-4 flex flex-col gap-2"
      style={{ background: "var(--bg-card)", border: "1px solid var(--bg-border)" }}
    >
      <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">🔊 Voice log</p>
      <div className="flex flex-col gap-1 max-h-48 overflow-y-auto">
        {logs.length === 0 && (
          <span className="text-gray-600 text-sm italic">No announcements yet…</span>
        )}
        {[...logs].reverse().map((msg, i) => (
          <div
            key={i}
            className="text-sm text-gray-300 py-1 px-2 rounded-lg"
            style={{ background: i === 0 ? "var(--bg-border)" : "transparent" }}
          >
            {i === 0 && <span className="text-purple-400 mr-1">▶</span>}
            {msg}
          </div>
        ))}
      </div>
    </div>
  );
}
