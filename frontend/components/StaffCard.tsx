"use client";
import { StaffMember, api } from "@/lib/api";

const STATUS_COLOR: Record<string, string> = {
  free:    "bg-green-500",
  busy:    "bg-amber-400",
  offline: "bg-gray-600",
};

const STATUS_LABEL: Record<string, string> = {
  free:    "Free",
  busy:    "Busy",
  offline: "Offline",
};

interface StaffCardProps {
  member: StaffMember;
  onUpdate: () => void;
}

export default function StaffCard({ member, onUpdate }: StaffCardProps) {
  async function setStatus(status: string) {
    await api.staff.setStatus(member.id, status);
    onUpdate();
  }

  return (
    <div
      className="rounded-xl p-4 flex flex-col gap-3"
      style={{ background: "var(--bg-card)", border: "1px solid var(--bg-border)" }}
    >
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-full flex items-center justify-center text-lg font-bold bg-purple-900 text-purple-200">
          {member.name[0].toUpperCase()}
        </div>
        <div>
          <p className="font-medium text-white">{member.name}</p>
          <p className="text-xs text-gray-500 capitalize">{member.staff_type}</p>
        </div>
        <div className="ml-auto flex items-center gap-1.5">
          <span className={`w-2 h-2 rounded-full ${STATUS_COLOR[member.current_status]} ${member.current_status === "free" ? "blink" : ""}`} />
          <span className="text-xs text-gray-400">{STATUS_LABEL[member.current_status]}</span>
        </div>
      </div>

      {/* Status buttons */}
      <div className="flex gap-2 mt-1">
        {["free", "busy", "offline"].map((s) => (
          <button
            key={s}
            onClick={() => setStatus(s)}
            disabled={member.current_status === s}
            className={`flex-1 py-1 text-xs rounded-lg font-medium capitalize transition-all
              ${member.current_status === s
                ? "opacity-40 cursor-not-allowed"
                : "hover:brightness-125 cursor-pointer"
              }`}
            style={{
              background: s === "free" ? "#166534" : s === "busy" ? "#78350f" : "#1f2937",
              color: s === "free" ? "#86efac" : s === "busy" ? "#fcd34d" : "#9ca3af",
            }}
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  );
}
