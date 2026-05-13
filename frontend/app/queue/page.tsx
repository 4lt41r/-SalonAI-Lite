"use client";
import { useEffect, useState, useCallback } from "react";
import { api, QueueEntry, QueueStats } from "@/lib/api";
import { useSocket } from "@/lib/useSocket";
import QueueCard from "@/components/QueueCard";
import StatCard  from "@/components/StatCard";

export default function QueuePage() {
  const [entries, setEntries] = useState<QueueEntry[]>([]);
  const [stats,   setStats]   = useState<QueueStats | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    const [e, s] = await Promise.all([api.queue.list(), api.queue.stats()]);
    setEntries(e);
    setStats(s);
    setLoading(false);
  }, []);

  useEffect(() => { refresh(); }, [refresh]);

  useSocket((e) => {
    if (e.event === "queue_updated") refresh();
  });

  const waiting    = entries.filter((e) => e.status === "waiting");
  const inService  = entries.filter((e) => e.status === "in_service");

  return (
    <div className="flex flex-col gap-5 max-w-4xl mx-auto">
      <h1 className="text-xl font-semibold text-white">Queue</h1>

      {/* Stats row */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <StatCard label="Waiting"       value={stats?.waiting          ?? "—"} icon="⏳" color="text-blue-400" />
        <StatCard label="In service"    value={stats?.in_service       ?? "—"} icon="💈" color="text-green-400" />
        <StatCard label="Done today"    value={stats?.completed_today  ?? "—"} icon="✅" color="text-gray-400" />
        <StatCard label="Total active"  value={stats?.total_active     ?? "—"} icon="👥" color="text-purple-400" />
      </div>

      {loading && (
        <p className="text-gray-500 text-sm">Loading queue…</p>
      )}

      {/* Waiting */}
      {waiting.length > 0 && (
        <section className="flex flex-col gap-2">
          <p className="text-xs text-gray-500 uppercase tracking-wider">Waiting</p>
          {waiting.map((e, i) => (
            <QueueCard key={e.id} entry={e} position={i + 1} onUpdate={refresh} />
          ))}
        </section>
      )}

      {/* In service */}
      {inService.length > 0 && (
        <section className="flex flex-col gap-2">
          <p className="text-xs text-gray-500 uppercase tracking-wider">In service</p>
          {inService.map((e, i) => (
            <QueueCard key={e.id} entry={e} position={i + 1} onUpdate={refresh} />
          ))}
        </section>
      )}

      {!loading && entries.length === 0 && (
        <div
          className="rounded-xl p-8 text-center text-gray-600"
          style={{ background: "var(--bg-card)", border: "1px solid var(--bg-border)" }}
        >
          Queue is empty — customers will appear automatically when recognised by camera.
        </div>
      )}
    </div>
  );
}
