'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Video, ShieldAlert, Cpu, Sparkles, CheckCircle2, ArrowRight, Play, Mic, FileCode, Lock } from 'lucide-react'

export default function CommandCenterPage() {
  const router = useRouter()
  const [meetingUrl, setMeetingUrl] = useState('')
  const [approvalMode, setApprovalMode] = useState(false)
  const [isJoining, setIsJoining] = useState(false)
  const [joinError, setJoinError] = useState<string | null>(null)
  const [status, setStatus] = useState<any>({
    user_name: 'Vrishank',
    bot_name: "Vrishank's AI Twin",
    is_enrolled: true,
    meeting_state: 'DISCONNECTED',
    knowledge_chunks: 3,
  })

  useEffect(() => {
    fetch('http://localhost:8000/api/twin/status')
      .then((res) => res.json())
      .then((data) => setStatus(data))
      .catch(() => { })
  }, [])

  const handleJoin = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!meetingUrl) return

    setIsJoining(true)
    setJoinError(null)
    try {
      const res = await fetch('http://localhost:8000/api/meeting/join', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          meeting_url: meetingUrl,
          approval_mode: approvalMode,
        }),
      })
      if (res.ok) {
        router.push('/live')
      } else {
        const data = await res.json().catch(() => ({}))
        setJoinError(data.detail || 'Failed to connect to Google Meet room.')
      }
    } catch (err: any) {
      setJoinError(err.message || 'Network error connecting to backend server.')
    } finally {
      setIsJoining(false)
    }
  }

  return (
    <div className="space-y-8 py-4">
      {/* Hero Welcome */}
      <div className="relative overflow-hidden rounded-2xl border border-border/80 bg-gradient-to-b from-card to-background p-8 shadow-xl">
        <div className="absolute top-0 right-0 -mr-16 -mt-16 w-80 h-80 rounded-full bg-primary-600/10 blur-3xl pointer-events-none" />
        <div className="relative z-10 max-w-3xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-xs font-medium">
            <CheckCircle2 className="w-3.5 h-3.5" />
            Biometric Consent Vault Verified & Encrypted
          </div>
          <h1 className="text-3xl md:text-5xl font-extrabold tracking-tight text-white">
            Attend Meetings via your <span className="text-primary-500">Autonomous Digital Twin</span>
          </h1>
          <p className="text-slate-400 text-base md:text-lg leading-relaxed">
            Real-time talking avatar with cloned voice, context-grounded RAG intelligence, and instant emergency takeover control.
          </p>
        </div>
      </div>

      {/* Main Action Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Join Meeting Form */}
        <div className="lg:col-span-2 space-y-6">
          <div className="rounded-2xl border border-border bg-card p-6 shadow-md space-y-5">
            <h2 className="text-xl font-bold text-white flex items-center gap-2">
              <Video className="w-5 h-5 text-primary-500" />
              Join a Google Meet Session
            </h2>

            <form onSubmit={handleJoin} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
                  Google Meet Link
                </label>
                <input
                  type="url"
                  required
                  placeholder="https://meet.google.com/abc-defg-hij"
                  value={meetingUrl}
                  onChange={(e) => setMeetingUrl(e.target.value)}
                  className="w-full px-4 py-3 rounded-xl bg-background border border-border focus:border-primary-500 focus:ring-1 focus:ring-primary-500 text-white placeholder-slate-600 outline-none transition-all text-sm"
                />
              </div>

              {/* Approval Mode Toggle */}
              <div className="flex items-center justify-between p-4 rounded-xl bg-slate-900/60 border border-border">
                <div>
                  <div className="font-medium text-sm text-slate-200">Approval Mode</div>
                  <div className="text-xs text-slate-400">
                    AI drafts responses and waits for your 1-click confirmation before speaking
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => setApprovalMode(!approvalMode)}
                  className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${approvalMode ? 'bg-primary-600' : 'bg-slate-700'
                    }`}
                >
                  <span
                    className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${approvalMode ? 'translate-x-6' : 'translate-x-1'
                      }`}
                  />
                </button>
              </div>

              {/* Google Account Sign-In Session Helper */}
              <div className="flex items-center justify-between p-3.5 rounded-xl bg-slate-900/50 border border-border/80 text-xs text-slate-400">
                <span className="flex items-center gap-1.5">
                  <Lock className="w-3.5 h-3.5 text-accent-teal" />
                  Google Account Session (For meetings requiring login)
                </span>
                <button
                  type="button"
                  onClick={async () => {
                    await fetch('http://localhost:8000/api/meeting/open-signin', { method: 'POST' })
                    alert('Opened Google Sign-In window. Please log in to your Google Account to save the persistent session.')
                  }}
                  className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 font-medium transition-colors"
                >
                  Sign In to Google
                </button>
              </div>

              {joinError && (
                <div className="p-3.5 rounded-xl bg-rose-950/40 border border-rose-500/40 text-rose-300 text-xs flex items-center gap-2">
                  <ShieldAlert className="w-4 h-4 flex-shrink-0 text-rose-400" />
                  <span>{joinError}</span>
                </div>
              )}

              <div className="flex items-center gap-3 pt-2">
                <button
                  type="submit"
                  disabled={isJoining}
                  className="flex-1 py-3 px-6 rounded-xl bg-gradient-to-r from-primary-600 to-indigo-600 hover:from-primary-500 hover:to-indigo-500 text-white font-semibold text-sm shadow-lg shadow-primary-500/25 transition-all flex items-center justify-center gap-2 disabled:opacity-60"
                >
                  {isJoining ? 'Connecting Bot...' : 'Deploy AI Twin to Meeting'}
                  <ArrowRight className="w-4 h-4" />
                </button>

                <button
                  type="button"
                  onClick={() => router.push('/mock-test')}
                  className="py-3 px-5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium text-sm border border-slate-700 transition-colors flex items-center gap-2"
                >
                  <Play className="w-4 h-4 text-accent-amber" />
                  Test Offline
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Right Col: Quick Status & Safety Card */}
        <div className="space-y-6">
          <div className="rounded-2xl border border-border bg-card p-6 shadow-md space-y-4">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
              Twin System Health
            </h3>

            <div className="space-y-3">
              <div className="flex items-center justify-between text-sm py-2 border-b border-border/60">
                <span className="text-slate-400">Target User</span>
                <span className="text-white font-medium">{status.user_name}</span>
              </div>
              <div className="flex items-center justify-between text-sm py-2 border-b border-border/60">
                <span className="text-slate-400">Active LLM Brain</span>
                <span className="text-primary-400 font-medium flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5" />
                  Gemini 2.5 Flash
                </span>
              </div>
              <div className="flex items-center justify-between text-sm py-2 border-b border-border/60">
                <span className="text-slate-400">Cloned Voice</span>
                <span className="text-accent-teal font-medium flex items-center gap-1.5">
                  <Mic className="w-3.5 h-3.5" />
                  ElevenLabs Turbo v2.5
                </span>
              </div>
              <div className="flex items-center justify-between text-sm py-2 border-b border-border/60">
                <span className="text-slate-400">RAG Knowledge Chunks</span>
                <span className="text-slate-200 font-medium flex items-center gap-1.5">
                  <FileCode className="w-3.5 h-3.5" />
                  {status.knowledge_chunks} indexed
                </span>
              </div>
              <div className="flex items-center justify-between text-sm py-2">
                <span className="text-slate-400">Pipeline Budget</span>
                <span className="text-emerald-400 font-medium flex items-center gap-1">
                  <Cpu className="w-3.5 h-3.5" />
                  &lt; 1,800 ms
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
