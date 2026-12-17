'use client'

import { useState } from 'react'
import { Settings, FileText, ShieldAlert, Trash2, Upload, Plus, Check } from 'lucide-react'

export default function SettingsPersonaPage() {
  const [userName, setUserName] = useState('Vrishank')
  const [personaPrompt, setPersonaPrompt] = useState(
    `You are the AI digital twin of Vrishank, attending an online professional meeting on his behalf. Speak in first person ('I', 'we'). Keep answers short, direct, and conversational (1 to 3 sentences maximum). Sound natural and professional. If asked a question where you lack clear factual context, DO NOT guess or hallucinate; politely say: 'I don't have that specific context handy right now. I'll make a note and follow up after the meeting.'`
  )
  const [prohibitedTopics, setProhibitedTopics] = useState([
    'wire transfer',
    'payment',
    'bank account',
    'credit card',
    'sign contract',
    'execute agreement',
    'legal liability',
    'fire',
    'terminate',
    'password'
  ])
  const [newTopic, setNewTopic] = useState('')
  const [ragUploadStatus, setRagUploadStatus] = useState<string | null>(null)
  const [isPurging, setIsPurging] = useState(false)

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await fetch('http://localhost:8000/api/twin/upload-docs', {
        method: 'POST',
        body: formData
      })
      if (res.ok) {
        setRagUploadStatus(`Successfully indexed '${file.name}' into RAG knowledge store.`)
      }
    } catch (err) {
      console.error(err)
    }
  }

  const handleAddTopic = () => {
    if (newTopic.trim()) {
      setProhibitedTopics([...prohibitedTopics, newTopic.trim().toLowerCase()])
      setNewTopic('')
    }
  }

  const handlePurgeAll = async () => {
    if (!confirm('Are you absolutely sure? This will permanently delete all face photos, voice samples, encrypted vaults, and meeting transcripts.')) {
      return
    }

    setIsPurging(true)
    try {
      await fetch('http://localhost:8000/api/twin/purge-data', { method: 'POST' })
      alert('All biometric data and transcripts permanently purged.')
    } catch (e) {
      console.error(e)
    } finally {
      setIsPurging(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8 py-4">
      <div>
        <h1 className="text-3xl font-bold text-white flex items-center gap-3">
          <Settings className="w-8 h-8 text-primary-500" />
          Persona, Knowledge Base & Safety Rules
        </h1>
        <p className="text-slate-400 text-sm mt-1">
          Customize your twin&apos;s speaking tone, upload context documents for RAG, and define hard-stop boundaries.
        </p>
      </div>

      {/* Persona Prompt */}
      <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
        <h2 className="text-base font-bold text-white flex items-center gap-2">
          Persona Instructions & Speaking Style
        </h2>
        <textarea
          rows={5}
          value={personaPrompt}
          onChange={(e) => setPersonaPrompt(e.target.value)}
          className="w-full p-4 rounded-xl bg-background border border-border text-slate-200 text-sm focus:border-primary-500 focus:ring-1 focus:ring-primary-500 outline-none leading-relaxed"
        />
      </div>

      {/* RAG Document Knowledge Base */}
      <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
        <h2 className="text-base font-bold text-white flex items-center gap-2">
          <FileText className="w-5 h-5 text-accent-teal" />
          Knowledge Base (RAG Documents & Project Updates)
        </h2>
        <p className="text-xs text-slate-400">
          Upload project roadmaps, status updates, or notes so your twin can answer factual questions accurately.
        </p>

        <div className="border border-dashed border-border rounded-xl p-6 text-center bg-slate-900/30 hover:border-slate-500 transition-colors">
          <input
            type="file"
            accept=".txt,.md,.pdf,.json"
            onChange={handleFileUpload}
            className="hidden"
            id="doc-upload"
          />
          <label htmlFor="doc-upload" className="cursor-pointer space-y-2 block">
            <Upload className="w-6 h-6 text-slate-400 mx-auto" />
            <span className="text-xs text-slate-300 block font-medium">
              Click to upload document (.txt, .md, .pdf)
            </span>
          </label>
        </div>

        {ragUploadStatus && (
          <div className="text-xs text-emerald-400 flex items-center gap-1.5 font-medium">
            <Check className="w-4 h-4" />
            {ragUploadStatus}
          </div>
        )}
      </div>

      {/* Hard-Stop Safety Topics */}
      <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
        <h2 className="text-base font-bold text-white flex items-center gap-2">
          <ShieldAlert className="w-5 h-5 text-amber-400" />
          Hard-Stop Prohibited Topics
        </h2>
        <p className="text-xs text-slate-400">
          If someone asks about these topics, your twin immediately refuses with a safe follow-up promise.
        </p>

        <div className="flex flex-wrap gap-2">
          {prohibitedTopics.map((topic, idx) => (
            <span
              key={idx}
              className="px-3 py-1 rounded-full bg-slate-800 text-slate-300 border border-slate-700 text-xs font-mono"
            >
              {topic}
            </span>
          ))}
        </div>

        <div className="flex items-center gap-2 pt-2">
          <input
            type="text"
            placeholder="Add new hard-stop topic..."
            value={newTopic}
            onChange={(e) => setNewTopic(e.target.value)}
            className="px-3 py-2 rounded-xl bg-background border border-border text-sm text-white focus:border-primary-500 outline-none"
          />
          <button
            onClick={handleAddTopic}
            className="p-2 rounded-xl bg-primary-600 hover:bg-primary-500 text-white transition-colors"
          >
            <Plus className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Privacy & Biometric Purge */}
      <div className="rounded-2xl border border-rose-900/50 bg-rose-950/20 p-6 space-y-3">
        <h2 className="text-base font-bold text-rose-400 flex items-center gap-2">
          <Trash2 className="w-5 h-5" />
          One-Click Biometric & Data Purge (GDPR / CCPA)
        </h2>
        <p className="text-xs text-slate-400">
          Permanently destroy all face templates, voice recordings, and conversation memory from disk.
        </p>
        <button
          onClick={handlePurgeAll}
          disabled={isPurging}
          className="px-4 py-2 rounded-xl bg-rose-700 hover:bg-rose-600 text-white text-xs font-semibold transition-colors"
        >
          {isPurging ? 'Purging Everything...' : 'Purge All Biometric Data'}
        </button>
      </div>
    </div>
  )
}
