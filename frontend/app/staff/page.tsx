"use client";
import { useEffect, useState, useCallback } from "react";
import { api, StaffMember, StaffStats } from "@/lib/api";
import { useSocket } from "@/lib/useSocket";
import StaffCard from "@/components/StaffCard";
import StatCard  from "@/components/StatCard";

export default function StaffPage() {
  const [staff,   setStaff]   = useState<StaffMember[]>([]);
  const [stats,   setStats]   = useState<StaffStats | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    const [s, st] = await Promise.all([api.staff.list(), api.staff.stats()]);
    setStaff(s);
    setStats(st);
    setLoading(false);
  }, []);

  useEffect(() => { refresh(); }, [refresh]);

  useSocket((e) => {
    if (e.event === "staff_updated") refresh();
  });

  const free    = staff.filter((s) => s.current_status === "free");
  const busy    = staff.filter((s) => s.current_status === "busy");
  const offline = staff.filter((s) => s.current_status === "offline");

  return (
    <div className="flex flex-col gap-5 max-w-4xl mx-auto">
      <h1 className="text-xl font-semibold text-white">Staff</h1>

      {/* Stats row */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <StatCard label="Total staff" value={stats?.total   ?? "—"} icon="👥" color="text-purple-400" />
        <StatCard label="Available"   value={stats?.free    ?? "—"} icon="✅" color="text-green-400" />
        <StatCard label="Busy"        value={stats?.busy    ?? "—"} icon="💈" color="text-amber-400" />
        <StatCard label="Offline"     value={stats?.offline ?? "—"} icon="🔴" color="text-gray-500" />
      </div>

      {loading && <p className="text-gray-500 text-sm">Loading staff…</p>}

      {/* Available */}
      {free.length > 0 && (
        <section>
          <p className="text-xs text-gray-500 uppercase tracking-wider mb-2">Available</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {free.map((m) => <StaffCard key={m.id} member={m} onUpdate={refresh} />)}
          </div>
        </section>
      )}

      {/* Busy */}
      {busy.length > 0 && (
        <section>
          <p className="text-xs text-gray-500 uppercase tracking-wider mb-2">Busy</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {busy.map((m) => <StaffCard key={m.id} member={m} onUpdate={refresh} />)}
          </div>
        </section>
      )}

      {/* Offline */}
      {offline.length > 0 && (
        <section>
          <p className="text-xs text-gray-500 uppercase tracking-wider mb-2">Offline</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {offline.map((m) => <StaffCard key={m.id} member={m} onUpdate={refresh} />)}
          </div>
        </section>
      )}
    </div>
  );
}
