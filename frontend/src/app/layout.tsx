import type { Metadata } from 'next'
import './globals.css'
import Link from 'next/link'
import { Video, ShieldCheck, Settings, Activity, FileText, FlaskConical } from 'lucide-react'

export const metadata: Metadata = {
  title: 'AvatarAttend — Autonomous AI Digital Twin for Meetings',
  description: 'AI digital twin attending online meetings with realistic face and cloned voice in real-time.',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="flex flex-col min-h-screen">
        {/* Top Navigation Bar */}
        <header className="border-b border-border/80 bg-background/80 backdrop-blur-md sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
            <Link href="/" className="flex items-center gap-3 group">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-primary-600 to-accent-teal flex items-center justify-center shadow-lg shadow-primary-500/20 group-hover:scale-105 transition-transform">
                <Video className="w-5 h-5 text-white" />
              </div>
              <div>
                <span className="font-bold text-lg tracking-tight bg-gradient-to-r from-white via-slate-100 to-slate-400 bg-clip-text text-transparent">
                  AvatarAttend
                </span>
                <span className="ml-2 text-xs px-2 py-0.5 rounded-full bg-primary-500/20 text-primary-400 border border-primary-500/30 font-medium">
                  MVP v0.1
                </span>
              </div>
            </Link>

            <nav className="flex items-center gap-1 md:gap-2">
              <Link
                href="/"
                className="px-3 py-1.5 rounded-lg text-sm text-slate-300 hover:text-white hover:bg-slate-800/60 transition-colors"
              >
                Command Center
              </Link>
              <Link
                href="/live"
                className="px-3 py-1.5 rounded-lg text-sm text-slate-300 hover:text-white hover:bg-slate-800/60 transition-colors flex items-center gap-1.5"
              >
                <Activity className="w-4 h-4 text-accent-teal animate-pulse" />
                Live Console
              </Link>
              <Link
                href="/mock-test"
                className="px-3 py-1.5 rounded-lg text-sm text-slate-300 hover:text-white hover:bg-slate-800/60 transition-colors flex items-center gap-1.5"
              >
                <FlaskConical className="w-4 h-4 text-accent-amber" />
                Mock Test
              </Link>
              <Link
                href="/setup"
                className="px-3 py-1.5 rounded-lg text-sm text-slate-300 hover:text-white hover:bg-slate-800/60 transition-colors flex items-center gap-1.5"
              >
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                Consent & Vault
              </Link>
              <Link
                href="/settings"
                className="px-3 py-1.5 rounded-lg text-sm text-slate-300 hover:text-white hover:bg-slate-800/60 transition-colors flex items-center gap-1.5"
              >
                <Settings className="w-4 h-4" />
                Persona & RAG
              </Link>
              <Link
                href="/post-meeting"
                className="px-3 py-1.5 rounded-lg text-sm text-slate-300 hover:text-white hover:bg-slate-800/60 transition-colors flex items-center gap-1.5"
              >
                <FileText className="w-4 h-4" />
                Wrap-Up
              </Link>
            </nav>
          </div>
        </header>

        {/* Main Content Area */}
        <main className="flex-1 max-w-7xl mx-auto w-full p-4 md:p-6">
          {children}
        </main>
      </body>
    </html>
  )
}
