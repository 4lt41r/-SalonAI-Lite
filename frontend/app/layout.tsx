import type { Metadata } from "next";
import "./globals.css";
import Link from "next/link";

export const metadata: Metadata = {
  title: "SalonAI Lite",
  description: "Offline AI Salon Assistant",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen" style={{ background: "var(--bg-base)" }}>
        {/* ── Top nav ── */}
        <nav
          className="flex items-center gap-6 px-6 py-3 border-b"
          style={{ borderColor: "var(--bg-border)", background: "var(--bg-card)" }}
        >
          <span className="font-semibold tracking-wide text-purple-400 text-lg">
            ✂ SalonAI
          </span>
          <div className="flex gap-4 text-sm">
            <Link href="/"       className="text-gray-400 hover:text-white transition-colors">Dashboard</Link>
            <Link href="/queue"  className="text-gray-400 hover:text-white transition-colors">Queue</Link>
            <Link href="/staff"  className="text-gray-400 hover:text-white transition-colors">Staff</Link>
          </div>
          <div className="ml-auto flex items-center gap-2 text-xs text-gray-500">
            <span className="w-2 h-2 rounded-full bg-green-500 blink" />
            Live
          </div>
        </nav>

        <main className="p-4 md:p-6">{children}</main>
      </body>
    </html>
  );
}
