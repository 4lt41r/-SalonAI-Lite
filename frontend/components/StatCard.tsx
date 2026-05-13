"use client";

interface StatCardProps {
  label: string;
  value: number | string;
  icon: string;
  color?: string; // tailwind text colour class
}

export default function StatCard({ label, value, icon, color = "text-purple-400" }: StatCardProps) {
  return (
    <div
      className="rounded-xl p-4 flex flex-col gap-1"
      style={{ background: "var(--bg-card)", border: "1px solid var(--bg-border)" }}
    >
      <div className="flex items-center justify-between">
        <span className="text-xs text-gray-500 uppercase tracking-wider">{label}</span>
        <span className="text-lg">{icon}</span>
      </div>
      <span className={`text-3xl font-bold ${color}`}>{value}</span>
    </div>
  );
}
