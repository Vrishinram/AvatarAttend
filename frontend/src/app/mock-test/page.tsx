'use client'

import { useState, useEffect, useRef } from 'react'
import { Play, FlaskConical, CheckCircle, Clock, ShieldAlert, Sparkles, RefreshCw } from 'lucide-react'

export default function MockTestPage() {
  const [scenarios, setScenarios] = useState<any[]>([])
  const [selectedScenario, setSelectedScenario] = useState('sprint_planning')
  const [events, setEvents] = useState<any[]>([])
  const [isRunning, setIsRunning] = useState(false)
  const [testResult, setTestResult] = useState<any>(null)
  const socketRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    fetch('http://localhost:8000/api/test/scenarios')
      .then((res) => res.json())
      .then((data) => setScenarios(data))
      .catch(() => {})

    const ws = new WebSocket('ws://localhost:8000/ws/live')
    socketRef.current = ws

    ws.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data)
        setEvents((prev) => [...prev, payload])

        if (payload.type === 'test_complete') {
          setTestResult(payload.data)
          setIsRunning(false)
        }
      } catch (err) {
        console.error(err)
      }
    }

    return () => {
      ws.close()
    }
  }, [])

  const runSimulation = () => {
    if (!socketRef.current) return
    setEvents([])
    setTestResult(null)
    setIsRunning(true)

    socketRef.current.send(
      JSON.stringify({
        action: 'run_mock_scenario',
        scenario_id: selectedScenario,
      })
    )
  }

  return (
    <div className="space-y-6 py-4">
      <div>
        <h1 className="text-3xl font-bold text-white flex items-center gap-3">
          <FlaskConical className="w-8 h-8 text-accent-amber" />
          Mock Meeting Simulator & Latency Benchmark
        </h1>
        <p className="text-slate-400 text-sm mt-1">
          Validate the full STT &rarr; Brain &rarr; TTS &rarr; Avatar pipeline with interactive simulated colleagues.
        </p>
      </div>

      {/* Scenario Selector & Controls */}
      <div className="rounded-2xl border border-border bg-card p-6 flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          {scenarios.map((s) => (
            <button
              key={s.id}
              onClick={() => setSelectedScenario(s.id)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold border transition-all ${
                selectedScenario === s.id
                  ? 'bg-primary-600 border-primary-500 text-white shadow-md'
                  : 'bg-slate-900 border-border text-slate-300 hover:bg-slate-800'
              }`}
            >
              {s.name}
            </button>
          ))}
        </div>

        <button
          onClick={runSimulation}
          disabled={isRunning}
          className="py-2.5 px-6 rounded-xl bg-accent-amber hover:bg-amber-500 text-slate-950 font-bold text-xs shadow-lg shadow-amber-500/20 transition-all flex items-center gap-2 disabled:opacity-60"
        >
          <Play className="w-4 h-4 fill-slate-950" />
          {isRunning ? 'Running Scenario...' : 'Run Simulation'}
        </button>
      </div>

      {/* Result Metrics */}
      {testResult && (
        <div className="p-4 rounded-xl bg-emerald-950/30 border border-emerald-500/40 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <CheckCircle className="w-5 h-5 text-emerald-400" />
            <div>
              <div className="text-sm font-bold text-emerald-300">Simulation Complete</div>
              <div className="text-xs text-slate-400">{testResult.notes}</div>
            </div>
          </div>
          {testResult.total_latency_ms && (
            <div className="font-mono text-sm text-emerald-300 font-bold">
              Latency: {testResult.total_latency_ms} ms
            </div>
          )}
        </div>
      )}

      {/* Event Stream Log */}
      <div className="rounded-2xl border border-border bg-card p-6 h-[500px] overflow-y-auto space-y-3 font-mono text-xs">
        <div className="text-slate-500 border-b border-border pb-2">
          // Simulation Live Event Log Stream
        </div>

        {events.length === 0 && (
          <div className="text-center text-slate-500 py-20">
            Select a scenario and click &apos;Run Simulation&apos; to watch the real-time pipeline run.
          </div>
        )}

        {events.map((evt, idx) => (
          <div key={idx} className="p-3 rounded-lg bg-slate-900/60 border border-border/60 space-y-1">
            <div className="flex items-center justify-between text-slate-400">
              <span className="text-primary-400 font-bold">[{evt.type.toUpperCase()}]</span>
              <span>{new Date(evt.timestamp * 1000).toLocaleTimeString()}</span>
            </div>
            <pre className="text-slate-200 overflow-x-auto whitespace-pre-wrap">
              {JSON.stringify(evt.data, null, 2)}
            </pre>
          </div>
        ))}
      </div>
    </div>
  )
}
