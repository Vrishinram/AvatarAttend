<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:090D1F,50:1E3A8A,100:06B6D4&height=210&section=header&text=AvatarAttend&fontSize=50&fontColor=FFFFFF&fontAlignY=38&desc=Autonomous%20AI%20Digital%20Twin%20for%20Real-Time%20Online%20Meetings&descAlignY=58&descSize=16" width="100%" alt="AvatarAttend Banner"/>

<p>
  <strong>An autonomous AI digital twin that joins Google Meet, Zoom &amp; Teams as a lip-synced talking-head participant — listening via Deepgram, reasoning via Gemini/OpenAI with RAG, and speaking in your cloned voice with ~1.15s end-to-end latency.</strong>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11"/>
  <img src="https://img.shields.io/badge/Next.js-14-000000?style=for-the-badge&logo=nextdotjs&logoColor=white" alt="Next.js 14"/>
  <img src="https://img.shields.io/badge/FastAPI-WebSockets-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/>
  <img src="https://img.shields.io/badge/Latency-~1.15s-06B6D4?style=for-the-badge" alt="Latency"/>
</p>

<p>
  <a href="#-overview">Overview</a> &bull;
  <a href="#-key-features">Features</a> &bull;
  <a href="#-architecture--latency-budget">Architecture</a> &bull;
  <a href="#-tech-stack">Tech Stack</a> &bull;
  <a href="#-quick-start">Quick Start</a> &bull;
  <a href="#-project-structure">Structure</a>
</p>

</div>

---

## 🎯 Overview

**AvatarAttend** is a full-stack autonomous AI meeting assistant. It connects through virtual A/V drivers (`OBS Virtual Camera` + `VB-Audio Cable` / `BlackHole` / `v4l2loopback`), announces its AI identity transparently in chat, answers context-grounded questions from your RAG knowledge base, and gives you **human-in-the-loop approval mode** plus a **1-click emergency takeover killswitch**.

---

## ✨ Key Features

| Feature | Capability |
| :--- | :--- |
| **Automated Meeting Bot** | Playwright joins Google Meet sessions, connects virtual devices &amp; announces AI identity |
| **Ultra-Low-Latency Speech Stack** | Streaming **Deepgram Nova-2 STT** + **Gemini 2.5 Flash / GPT-4o-mini** + **ElevenLabs Turbo v2.5 TTS** |
| **Talking-Head Lip-Sync Avatar** | Real-time Simli/HeyGen streaming avatar with blinking, breathing &amp; ethical "AI Twin" watermark |
| **Virtual A/V Driver Pipeline** | Streams video to `OBS Virtual Camera` (`pyvirtualcam`) and audio to virtual mic cables |
| **Safety &amp; Biometric Vault** | Emergency takeover killswitch, Approval Mode, AES-256-GCM likeness vault, hard-stop topic refusals &amp; GDPR/CCPA purge |
| **Offline Mock Meeting Simulator** | Stress-test Q&amp;A latency (`< 2.0s` SLA) via `/mock-test` or `python tests/test_pipeline.py` before live calls |

---

## 🏗️ Architecture &amp; Latency Budget

```mermaid
flowchart LR
    M["Google Meet Audio"] -->|"200ms VAD"| STT["Deepgram Nova-2 STT"]
    STT -->|"250ms Diarized"| GUARD["Addressing Filter & Guardrails"]
    GUARD -->|"50ms Vector Lookup"| RAG["RAG Knowledge Base"]
    RAG --> LLM["Gemini 2.5 Flash / GPT-4o"]
    LLM -->|"300ms TTFT"| TTS["ElevenLabs Turbo v2.5 TTS"]
    TTS -->|"200ms First Chunk"| AV["Simli Lip-Sync Avatar"]
    AV -->|"150ms Frame"| OUT["OBS Virtual Cam + VB-Cable (~1,150ms Total)"]
```

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python 3.11, FastAPI, Uvicorn, WebSockets, Playwright, Redis 7 |
| **AI &amp; Voice Pipeline** | Deepgram Nova-2, Google Gemini / OpenAI / Anthropic, ElevenLabs, Simli |
| **A/V &amp; Crypto** | `pyvirtualcam`, `sounddevice`, `scipy`, `numpy`, `pillow`, `cryptography` (AES-256-GCM) |
| **Frontend Dashboard** | Next.js 14, React 18, TypeScript, Tailwind CSS, `lucide-react` |
| **Deployment** | Docker Compose (`backend`, `frontend`, `redis`), `start.ps1`, `start.bat` |

---

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# 1. Clone & configure keys (Deepgram, Gemini/OpenAI, ElevenLabs, Simli)
git clone https://github.com/Vrishinram/AvatarAttend.git
cd AvatarAttend
cp .env.example .env

# 2. Launch backend, frontend & Redis
docker compose up --build
```

- **Next.js Dashboard**: `http://localhost:3000`
- **FastAPI Backend**: `http://localhost:8000`
- **API Docs**: `http://localhost:8000/docs`

### Option 2: Local Workstation

```bash
# Backend (Python 3.11)
cd backend
python -m venv venv
# Windows: venv\Scripts\activate | macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Frontend (Next.js 14)
cd frontend
npm install
npm run dev
```

### Virtual A/V Driver Setup
- **Windows**: Install [OBS Studio](https://obsproject.com/) (Start Virtual Camera) + [VB-CABLE](https://vb-audio.com/Cable/). Select `OBS Virtual Camera` and `CABLE Output` in Google Meet.
- **macOS**: Install `blackhole-2ch` (`brew install blackhole-2ch`) + OBS Virtual Camera.
- **Linux**: `sudo modprobe v4l2loopback devices=1 video_nr=10 card_label="OBS Virtual Camera" exclusive_caps=1`

### Offline Mock Meeting Test

```bash
python tests/test_pipeline.py
```
Or open `http://localhost:3000/mock-test`, select **Sprint Planning Q&amp;A**, and click **Run Simulation**.

---

## ⚠️ Known Limitations &amp; Safeguards

| Dimension | Limitation | Mitigation |
| :--- | :--- | :--- |
| **Bot Detection** | Meet/Zoom may challenge automated joins | Use persistent Chrome profile (`--user-data-dir`) |
| **Terms of Service** | Always obtain participant awareness | Keep `ANNOUNCE_AI_IN_CHAT=true` enabled |
| **Acoustic Feedback** | AI hearing its own mic output | Auto-gates capture when `is_ai_speaking=true` |
| **Network Jitter** | Latency spikes above 2.0s | Choose regional cloud API endpoints |

---

## 📁 Project Structure

```text
AvatarAttend/
├── backend/
│   ├── app/
│   │   ├── api/             # REST routes & live WebSocket server
│   │   ├── core/            # Audio, avatar, brain, meeting bot, STT, TTS & virtual devices
│   │   ├── mock_meeting/    # Offline simulator & latency profiler
│   │   ├── safety/          # Consent verifier & topic guardrails
│   │   └── main.py          # FastAPI entry point
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/src/app/        # Dashboard: /, /live, /mock-test, /post-meeting, /settings, /setup
├── scripts/sign_in_google.py
├── tests/                   # Pipeline & Meet debug tests
├── docker-compose.yml       # Backend + Frontend + Redis stack
└── start.ps1 / start.bat    # Windows convenience launchers
```

---

<div align="center">

<p><strong>Built with 🤖 by Vrishin Ram K</strong></p>

<p>
  <a href="https://github.com/Vrishinram"><img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"/></a>
  <a href="https://linkedin.com/in/vrishin-ram-k"><img src="https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"/></a>
  <a href="https://portfolio-vrishinrams-projects.vercel.app"><img src="https://img.shields.io/badge/Portfolio-00D4AA?style=for-the-badge&logo=googlechrome&logoColor=black" alt="Portfolio"/></a>
</p>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:090D1F,50:1E3A8A,100:06B6D4&height=90&section=footer" width="100%" alt="Footer Wave"/>

</div>
