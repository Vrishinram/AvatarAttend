'use client'

import { useState, useEffect } from 'react'
import { ShieldCheck, Lock, Upload, RefreshCw, KeyRound, CheckCircle2, AlertTriangle } from 'lucide-react'

export default function SetupConsentPage() {
  const [userName, setUserName] = useState('Vrishank')
  const [challenge, setChallenge] = useState<any>(null)
  const [photoFile, setPhotoFile] = useState<File | null>(null)
  const [voiceFile, setVoiceFile] = useState<File | null>(null)
  const [isEnrolling, setIsEnrolling] = useState(false)
  const [enrollmentResult, setEnrollmentResult] = useState<any>(null)

  const fetchChallenge = async () => {
    try {
      const res = await fetch(`http://localhost:8000/api/twin/consent/challenge?user_name=${encodeURIComponent(userName)}`)
      const data = await res.json()
      setChallenge(data)
    } catch (e) {
      console.error(e)
    }
  }

  useEffect(() => {
    fetchChallenge()
  }, [])

  const handleEnroll = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!challenge || !photoFile || !voiceFile) {
      alert('Please select both a reference photo and voice sample.')
      return
    }

    setIsEnrolling(true)
    const formData = new FormData()
    formData.append('user_name', userName)
    formData.append('nonce', challenge.nonce)
    formData.append('photo', photoFile)
    formData.append('voice', voiceFile)

    try {
      const res = await fetch('http://localhost:8000/api/twin/consent/enroll', {
        method: 'POST',
        body: formData,
      })
      const data = await res.json()
      setEnrollmentResult(data)
    } catch (err) {
      console.error(err)
    } finally {
      setIsEnrolling(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8 py-4">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white flex items-center gap-3">
          <ShieldCheck className="w-8 h-8 text-emerald-400" />
          Consent Verification & Biometric Vault
        </h1>
        <p className="text-slate-400 text-sm mt-1">
          Mandatory ethical gate: Enroll your likeness with an authenticated challenge phrase and AES-256-GCM encryption.
        </p>
      </div>

      <div className="rounded-2xl border border-border bg-card p-6 md:p-8 space-y-6 shadow-xl">
        {/* Cryptographic Challenge Box */}
        <div className="p-5 rounded-xl bg-slate-900 border border-primary-500/30 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-primary-400 uppercase tracking-wider flex items-center gap-1.5">
              <KeyRound className="w-4 h-4" />
              Cryptographic Liveness Challenge Nonce
            </span>
            <button
              onClick={fetchChallenge}
              className="text-xs text-slate-400 hover:text-white flex items-center gap-1 transition-colors"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              Regenerate
            </button>
          </div>

          <div className="p-4 rounded-lg bg-black/60 border border-white/10 font-mono text-sm text-emerald-300">
            {challenge ? challenge.challenge_phrase : 'Generating verification challenge...'}
          </div>

          <div className="text-xs text-slate-400">
            Verification Nonce: <span className="font-mono text-white font-bold">#{challenge?.nonce}</span> (Expires in 5 minutes)
          </div>
        </div>

        {/* Enrollment Form */}
        <form onSubmit={handleEnroll} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Reference Photo */}
            <div className="space-y-2">
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400">
                Frontal Reference Photo (Avatar Base)
              </label>
              <div className="border border-dashed border-border rounded-xl p-5 text-center bg-slate-900/30 hover:border-slate-500 transition-colors">
                <input
                  type="file"
                  accept="image/png,image/jpeg"
                  onChange={(e) => setPhotoFile(e.target.files?.[0] || null)}
                  className="hidden"
                  id="photo-upload"
                />
                <label htmlFor="photo-upload" className="cursor-pointer space-y-2 block">
                  <Upload className="w-6 h-6 text-slate-400 mx-auto" />
                  <span className="text-xs text-slate-300 block font-medium">
                    {photoFile ? photoFile.name : 'Click to upload portrait (PNG/JPG)'}
                  </span>
                </label>
              </div>
            </div>

            {/* Voice Sample */}
            <div className="space-y-2">
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400">
                Voice Audio Sample (WAV / MP3)
              </label>
              <div className="border border-dashed border-border rounded-xl p-5 text-center bg-slate-900/30 hover:border-slate-500 transition-colors">
                <input
                  type="file"
                  accept="audio/wav,audio/mp3,audio/m4a"
                  onChange={(e) => setVoiceFile(e.target.files?.[0] || null)}
                  className="hidden"
                  id="voice-upload"
                />
                <label htmlFor="voice-upload" className="cursor-pointer space-y-2 block">
                  <Upload className="w-6 h-6 text-slate-400 mx-auto" />
                  <span className="text-xs text-slate-300 block font-medium">
                    {voiceFile ? voiceFile.name : 'Click to upload 10s voice clip'}
                  </span>
                </label>
              </div>
            </div>
          </div>

          <button
            type="submit"
            disabled={isEnrolling}
            className="w-full py-3.5 px-6 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-semibold text-sm shadow-lg shadow-emerald-500/20 transition-all flex items-center justify-center gap-2 disabled:opacity-60"
          >
            <Lock className="w-4 h-4" />
            {isEnrolling ? 'Verifying & Encrypting Biometric Profile...' : 'Sign Consent & Encrypt Profile'}
          </button>
        </form>

        {/* Verification Success Badge */}
        {enrollmentResult?.verified && (
          <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-400 flex-shrink-0" />
            <div>
              <div className="font-semibold text-sm text-emerald-300">Biometric Identity Verified</div>
              <div className="text-xs text-slate-400">
                Profile encrypted with AES-256-GCM. Digital twin authorized for meeting deployment.
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
