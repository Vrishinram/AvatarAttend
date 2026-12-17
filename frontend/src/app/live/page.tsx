'use client'

import { useState, useEffect, useRef } from 'react'
import {
  ShieldAlert,
  Mic,
  MicOff,
  PhoneOff,
  Sparkles,
  CheckCircle,
  XCircle,
  Clock,
  Radio,
  Eye,
  MessageSquare
} from 'lucide-react'

export default function LiveMeetingPage() {
  const [transcripts, setTranscripts] = useState<any[]>([
    {
      speaker: 'Alice (Product Lead)',
      text: "Good morning team, let's do a fast sync on deliverables.",
      timestamp: '10:02 AM',
      is_addressed: false
    }
  ])
  const [aiDraft, setAiDraft] = useState<any>(null)
  const [aiStatus, setAiStatus] = useState<string>('LISTENING')
  const [isTakenOver, setIsTakenOver] = useState(false)
  const [approvalMode, setApprovalMode] = useState(true)
  const [latencyMs, setLatencyMs] = useState(1150)
  const socketRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/live')
    socketRef.current = ws

    ws.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data)
        const { type, data } = payload

        if (type === 'transcript') {
          setTranscripts((prev) => [
            ...prev,
            {
              speaker: data.speaker,
              text: data.text,
              timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
              is_addressed: data.is_addressed
            }
          ])
        } else if (type === 'ai_draft') {
          setAiDraft(data)
          if (data.latency_ms) setLatencyMs(data.latency_ms)
        } else if (type === 'ai_status') {
          setAiStatus(data.status)
        } else if (type === 'meeting_state') {
          if (data.state) setAiStatus(data.state)
        }
      } catch (err) {
        console.error(err)
      }
    }

    return () => {
      ws.close()
    }
  }, [])

  const handleTakeover = async () => {
    setIsTakenOver(true)
    setAiStatus('MUTED_BY_USER')
    try {
      await fetch('http://localhost:8000/api/meeting/takeover', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason: 'Emergency User Takeover' })
      })
    } catch (e) {
      console.error(e)
    }
  }

  const handleResumeAi = async () => {
    setIsTakenOver(false)
    setAiStatus('LISTENING')
    try {
      await fetch('http://localhost:8000/api/meeting/resume-ai', { method: 'POST' })
    } catch (e) {
      console.error(e)
    }
  }

  const handleApproveUtterance = () => {
    if (socketRef.current && aiDraft) {
      socketRef.current.send(JSON.stringify({ action: 'approve_utterance', text: aiDraft.text }))
      setAiDraft(null)
    }
  }

  const handleRejectUtterance = () => {
    if (socketRef.current) {
      socketRef.current.send(JSON.stringify({ action: 'reject_utterance' }))
      setAiDraft(null)
    }
  }

  return (
    <div className="space-y-6">
      {/* Top Status Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 p-4 rounded-2xl bg-card border border-border">
        <div className="flex items-center gap-3">
          <div className="relative">
            <span className="flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-accent-teal opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-accent-teal"></span>
            </span>
          </div>
          <div>
            <div className="font-semibold text-sm text-white flex items-center gap-2">
              Google Meet: Active Call
              <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700">
                State: {aiStatus}
              </span>
            </div>
            <div className="text-xs text-slate-400">Virtual Camera & Mic streaming live to meeting</div>
          </div>
        </div>

        {/* Latency & Emergency Killswitch */}
        <div className="flex items-center gap-3">
          <div className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-900 border border-border text-xs text-slate-300 font-mono">
            <Clock className="w-3.5 h-3.5 text-accent-teal" />
            End-to-End: <span className="text-emerald-400 font-semibold">{latencyMs} ms</span>
          </div>

          {!isTakenOver ? (
            <button
              onClick={handleTakeover}
              className="px-5 py-2.5 rounded-xl bg-accent-rose hover:bg-rose-600 text-white font-bold text-sm shadow-lg shadow-rose-600/30 transition-all flex items-center gap-2 animate-pulse-fast"
            >
              <ShieldAlert className="w-4 h-4" />
              TAKE OVER (MUTE AI)
            </button>
          ) : (
            <button
              onClick={handleResumeAi}
              className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-sm shadow-lg shadow-emerald-600/30 transition-all flex items-center gap-2"
            >
              <CheckCircle className="w-4 h-4" />
              Resume AI Twin
            </button>
          )}
        </div>
      </div>

      {/* Grid: Left Live Feed & Transcript | Right Avatar & Approval Preview */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column (7 cols): Real-Time Live Transcript */}
        <div className="lg:col-span-7 flex flex-col h-[640px] rounded-2xl border border-border bg-card overflow-hidden">
          <div className="px-5 py-4 border-b border-border flex items-center justify-between bg-slate-900/40">
            <h2 className="text-sm font-bold text-white flex items-center gap-2">
              <MessageSquare className="w-4 h-4 text-primary-400" />
              Live Meeting Transcript & Speaker Diarization
            </h2>
            <span className="text-xs text-slate-400 font-mono">Deepgram Nova-2</span>
          </div>

          <div className="flex-1 p-5 overflow-y-auto space-y-4">
            {transcripts.map((t, idx) => (
              <div
                key={idx}
                className={`p-3.5 rounded-xl border transition-all ${
                  t.is_addressed
                    ? 'bg-primary-950/30 border-primary-500/40 shadow-sm'
                    : 'bg-slate-900/40 border-border/70'
                }`}
              >
                <div className="flex items-center justify-between mb-1.5">
                  <span
                    className={`text-xs font-semibold ${
                      t.is_addressed ? 'text-primary-400' : 'text-slate-300'
                    }`}
                  >
                    {t.speaker}
                  </span>
                  <span className="text-[10px] text-slate-500 font-mono">{t.timestamp}</span>
                </div>
                <p className="text-sm text-slate-200 leading-relaxed">{t.text}</p>
                {t.is_addressed && (
                  <div className="mt-2 text-[11px] font-medium text-primary-300 flex items-center gap-1">
                    <Sparkles className="w-3 h-3" />
                    Addressing Digital Twin Detected
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Right Column (5 cols): Avatar Preview & Utterance Approval */}
        <div className="lg:col-span-5 space-y-6">
          {/* Avatar Video Preview Box */}
          <div className="rounded-2xl border border-border bg-card overflow-hidden shadow-md">
            <div className="px-4 py-3 border-b border-border flex items-center justify-between bg-slate-900/40">
              <span className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                <Eye className="w-3.5 h-3.5 text-accent-teal" />
                Virtual Camera Monitor (1280x720)
              </span>
              <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                30 FPS DirectShow
              </span>
            </div>

            <div className="relative aspect-video bg-slate-950 flex items-center justify-center overflow-hidden">
              <img
                src="http://localhost:8000/api/avatar/preview.jpg"
                alt="Avatar Live Feed"
                className="w-full h-full object-cover"
              />
              <div className="absolute bottom-3 left-3 px-2 py-1 rounded bg-black/70 backdrop-blur-sm border border-white/10 text-[10px] text-white flex items-center gap-1.5">
                <Radio className="w-2.5 h-2.5 text-rose-500 animate-pulse" />
                Live Virtual Camera Feed
              </div>
            </div>
          </div>

          {/* AI Next Utterance / Approval Card */}
          <div className="rounded-2xl border border-border bg-card p-5 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-primary-500" />
                AI Utterance Queue
              </h3>
              <span className="text-xs px-2 py-0.5 rounded bg-primary-500/20 text-primary-400 border border-primary-500/30">
                {approvalMode ? 'Approval Mode ON' : 'Autonomous'}
              </span>
            </div>

            {aiDraft ? (
              <div className="p-4 rounded-xl bg-slate-900/80 border border-primary-500/40 space-y-3">
                <div className="text-xs text-slate-400 font-medium">Drafted Response:</div>
                <p className="text-sm text-white italic">&quot;{aiDraft.text}&quot;</p>
                {aiDraft.guardrail_triggered && (
                  <div className="text-xs text-amber-400 flex items-center gap-1.5 font-medium">
                    <ShieldAlert className="w-3.5 h-3.5" />
                    Hard-stop topic intercepted safely.
                  </div>
                )}
                <div className="flex items-center gap-2 pt-2">
                  <button
                    onClick={handleApproveUtterance}
                    className="flex-1 py-2 px-3 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-medium text-xs flex items-center justify-center gap-1.5 transition-colors"
                  >
                    <CheckCircle className="w-3.5 h-3.5" />
                    Approve & Speak
                  </button>
                  <button
                    onClick={handleRejectUtterance}
                    className="py-2 px-3 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-xs flex items-center justify-center gap-1.5 transition-colors"
                  >
                    <XCircle className="w-3.5 h-3.5" />
                    Dismiss
                  </button>
                </div>
              </div>
            ) : (
              <div className="p-6 rounded-xl border border-dashed border-border/80 text-center text-xs text-slate-500">
                Listening for questions directed to you...
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
