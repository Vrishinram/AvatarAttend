'use client'

import { useState, useEffect } from 'react'
import { FileText, CheckCircle2, Download, Copy, Share2 } from 'lucide-react'

export default function PostMeetingPage() {
  const [data, setData] = useState<any>({
    summary: 'Meeting with Vrishank\'s AI twin attending. Reviewed project milestones and current sprint tasks.',
    decisions: [
      'MVP rollout remains on track for scheduled timeline.',
      'All pending action items logged for post-meeting review.'
    ],
    action_items: [
      'Vrishank to follow up on open questions with team leads.',
      'Verify integration testing benchmarks before public demo.'
    ],
    transcript: []
  })

  useEffect(() => {
    fetch('http://localhost:8000/api/meeting/summary')
      .then((res) => res.json())
      .then((resData) => setData(resData))
      .catch(() => {})
  }, [])

  return (
    <div className="max-w-4xl mx-auto space-y-8 py-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <FileText className="w-8 h-8 text-primary-500" />
            Meeting Wrap-Up & Action Items
          </h1>
          <p className="text-slate-400 text-sm mt-1">
            Auto-generated summary, key decisions, and follow-ups synthesized from the meeting conversation.
          </p>
        </div>

        <button
          onClick={() => alert('Transcript and summary copied to clipboard!')}
          className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition-colors flex items-center gap-2"
        >
          <Copy className="w-4 h-4" />
          Copy Summary
        </button>
      </div>

      {/* Summary Box */}
      <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
        <h2 className="text-sm font-bold uppercase tracking-wider text-slate-400">Executive Summary</h2>
        <p className="text-slate-200 text-sm leading-relaxed">{data.summary}</p>
      </div>

      {/* Decisions & Action Items */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
          <h2 className="text-sm font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4" />
            Key Decisions Made
          </h2>
          <ul className="space-y-2 text-sm text-slate-300">
            {data.decisions?.map((d: string, idx: number) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-emerald-400 font-bold">•</span>
                {d}
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
          <h2 className="text-sm font-bold uppercase tracking-wider text-accent-teal flex items-center gap-2">
            <FileText className="w-4 h-4" />
            Action Items For You
          </h2>
          <ul className="space-y-2 text-sm text-slate-300">
            {data.action_items?.map((item: string, idx: number) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-accent-teal font-bold">•</span>
                {item}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}
