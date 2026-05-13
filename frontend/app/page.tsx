"use client";
import { useEffect, useState, useCallback } from "react";
import { api, QueueStats, StaffStats, MusicStatus } from "@/lib/api";
import { useSocket } from "@/lib/useSocket";
import StatCard from "@/components/StatCard";
import VoiceLog from "@/components/VoiceLog";

const MUSIC_CATEGORIES = ["relaxing", "upbeat", "instrumental", "no_music"] as const;

export default function Dashboard() {
  const [qStats,    setQStats]    = useState<QueueStats  | null>(null);
  const [sStats,    setSStats]    = useState<StaffStats   | null>(null);
  const [music,     setMusic]     = useState<MusicStatus  | null>(null);
  const [voiceLogs, setVoiceLogs] = useState<string[]>([]);
  const [detected,  setDetected]  = useState<{ name?: string; status?: string } | null>(null);

  const refresh = useCallback(async () => {
    const [q, s, m] = await Promise.all([
      api.queue.stats(),
      api.staff.stats(),
      api.music.status(),
    ]);
    setQStats(q);
    setSStats(s);
    setMusic(m);
  }, []);

  useEffect(() => { refresh(); }, [refresh]);

  // Poll every 10 s as fallback
  useEffect(() => {
    const id = setInterval(refresh, 10_000);
    return () => clearInterval(id);
  }, [refresh]);

  // Live WebSocket updates
  useSocket((e) => {
    if (e.event === "voice_log") {
      setVoiceLogs((prev) => [...prev, e.data.message as string].slice(-50));
    }
    if (e.event === "face_detected") {
      setDetected({ name: e.data.name as string, status: e.data.status as string });
      setTimeout(() => setDetected(null), 5000);
    }
    if (e.event === "queue_updated" || e.event === "staff_updated") {
      refresh();
    }
  });

  async function handleMusic(cat: string) {
    if (cat === "no_music") await api.music.stop();
    else                     await api.music.play(cat);
    const m = await api.music.status();
    setMusic(m);
  }

  return (
    <div className="flex flex-col gap-5 max-w-6xl mx-auto">

      {/* ── Header ── */}
      <h1 className="text-xl font-semibold text-white">Dashboard</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">

        {/* ── Left: camera + detection ── */}
        <div className="lg:col-span-2 flex flex-col gap-4">

          {/* Camera feed */}
          <div
            className="rounded-xl overflow-hidden relative"
            style={{ background: "var(--bg-card)", border: "1px solid var(--bg-border)" }}
          >
            <p className="text-xs text-gray-500 uppercase tracking-wider px-4 pt-3 pb-2">
              📷 Live camera
            </p>
            {/* MJPEG stream from backend */}
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/api/camera/stream"
              alt="Live camera feed"
              className="w-full object-cover"
              style={{ minHeight: 260, background: "#0a0a0f" }}
            />

            {/* Detection overlay */}
            {detected && (
              <div className="absolute bottom-3 left-3 right-3">
                <div className="rounded-lg px-3 py-2 text-sm font-medium backdrop-blur-sm"
                  style={{ background: "rgba(124,58,237,0.85)" }}>
                  {detected.status === "customer" && `👤 Customer detected: ${detected.name}`}
                  {detected.status === "staff"    && `🧑‍💼 Staff: ${detected.name} — marked available`}
                  {detected.status === "unknown"  && "❓ Unknown face — onboarding required"}
                </div>
              </div>
            )}
          </div>

          {/* Stat row */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <StatCard label="Waiting"    value={qStats?.waiting       ?? "—"} icon="⏳" color="text-blue-400" />
            <StatCard label="In service" value={qStats?.in_service    ?? "—"} icon="💈" color="text-green-400" />
            <StatCard label="Staff free" value={sStats?.free          ?? "—"} icon="✅" color="text-green-400" />
            <StatCard label="Staff busy" value={sStats?.busy          ?? "—"} icon="🔴" color="text-amber-400" />
          </div>
        </div>

        {/* ── Right: music + voice log ── */}
        <div className="flex flex-col gap-4">

          {/* Music control */}
          <div
            className="rounded-xl p-4 flex flex-col gap-3"
            style={{ background: "var(--bg-card)", border: "1px solid var(--bg-border)" }}
          >
            <p className="text-xs text-gray-500 uppercase tracking-wider">🎵 Music</p>

            {music?.playing ? (
              <div className="text-sm text-green-400 flex items-center gap-2">
                <span className="blink">▶</span>
                <span className="capitalize">{music.category}</span>
                <span className="text-gray-600 truncate text-xs">— {music.track}</span>
              </div>
            ) : (
              <p className="text-sm text-gray-600">Not playing</p>
            )}

            <div className="grid grid-cols-2 gap-2">
              {MUSIC_CATEGORIES.map((cat) => (
                <button
                  key={cat}
                  onClick={() => handleMusic(cat)}
                  className={`py-1.5 text-xs rounded-lg capitalize transition-all font-medium
                    ${music?.category === cat && music.playing
                      ? "bg-purple-700 text-purple-100"
                      : "bg-gray-800 text-gray-400 hover:bg-gray-700 hover:text-white"
                    }`}
                >
                  {cat === "no_music" ? "Stop" : cat}
                </button>
              ))}
            </div>
          </div>

          {/* Voice log */}
          <VoiceLog logs={voiceLogs} />

          {/* Quick links */}
          <div className="grid grid-cols-2 gap-3">
            <a href="/queue" className="rounded-xl p-3 text-center text-sm font-medium text-blue-300 hover:text-white transition-colors"
              style={{ background: "var(--bg-card)", border: "1px solid var(--bg-border)" }}>
              View Queue →
            </a>
            <a href="/staff" className="rounded-xl p-3 text-center text-sm font-medium text-purple-300 hover:text-white transition-colors"
              style={{ background: "var(--bg-card)", border: "1px solid var(--bg-border)" }}>
              Manage Staff →
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}
