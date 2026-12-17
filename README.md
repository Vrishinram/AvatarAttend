# AvatarAttend — Autonomous AI Digital Twin for Online Meetings

AvatarAttend is an autonomous AI digital twin platform that attends online meetings (Google Meet, Zoom, Microsoft Teams) on your behalf. It joins meetings as an active video participant, listens to the conversation in real time with speaker diarization, responds with your cloned voice and context-grounded intelligence, and renders a realistic talking-head avatar that lip-syncs with under **1.8 seconds end-to-end latency**.

---

## 🌟 Core Features

- **Automated Meeting Participant**: Uses Playwright to join Google Meet sessions directly, handle pre-join authorization, connect virtual devices, and announce its AI identity transparently.
- **Ultra-Low Latency Speech Stack**: Streaming Speech-to-Text (Deepgram Nova-2) + Fast Brain Reasoning (Gemini 2.5 Flash / GPT-4o-mini) + Streaming TTS (ElevenLabs Turbo v2.5).
- **Realistic Talking-Head Avatar**: Real-time talking-head video stream with natural idle behaviors (blinking every 3–5 seconds, subtle breathing drift, attentive listening tilt) and an ethical "AI Twin" watermark.
- **Virtual A/V Driver Integration**: Pushes video frames directly into `OBS Virtual Camera` / `DirectShow` via `pyvirtualcam`, and voice audio into virtual microphone cables (`VB-Audio Cable`).
- **Emergency Takeover Button**: One-click killswitch on the dashboard that instantly silences the AI and switches the audio line to your microphone.
- **Approval Mode Toggle**: Optional human-in-the-loop mode where the AI drafts responses and waits for your 1-click confirmation before speaking.
- **RAG Knowledge Base**: Indexes your uploaded project roadmaps, documents, notes, and calendar items to answer questions factually.
- **Ethical Guardrails & Biometric Vault**:
  - Cryptographic challenge enrollment with AES-256-GCM encryption of likeness data.
  - Mandatory meeting chat announcement: *"🤖 This is [Name]'s AI digital twin attending on their behalf."*
  - Hard-stop topic refusals (wire transfers, signing contracts, legal commitments, HR actions).
  - One-click GDPR/CCPA biometric data purge.
- **Offline Mock Meeting Simulator**: Built-in test harness with simulated colleagues to validate pipeline latency (< 2.0s) and behavior before joining real calls.

---

## 🏗️ Architecture & Latency Breakdown

```
Colleague Speaks in Google Meet
       │
       ▼
 [Virtual Audio Cable / Loopback Sink]
       │
       ▼ (200ms VAD turn detection)
 [Deepgram Nova-2 Streaming STT]
       │
       ▼ (250ms Diarized Transcript)
 [Addressing Filter & Safety Guardrails]
       │
       ▼ (50ms RAG Vector Lookup)
 [Gemini 2.5 Flash / GPT-4o Brain]
       │
       ▼ (300ms First Token)
 [ElevenLabs Turbo v2.5 Streaming TTS]
       │
       ▼ (200ms First Audio Chunk)
 [Avatar Engine / Simli Real-Time Lip-Sync]
       │
       ▼ (150ms Video Frame Synthesis)
 [pyvirtualcam -> OBS Virtual Camera] & [VB-Cable -> Browser Mic]
       │
       ▼
Colleague hears voice & sees avatar speak (~1,150ms total latency)
```

---

## 🚀 Quick Start (Docker Compose)

### 1. Prerequisites
- [Docker](https://www.docker.com/) & Docker Compose
- API Keys:
  - [Deepgram](https://deepgram.com/) (STT)
  - [Google Gemini](https://ai.google.dev/) or [OpenAI](https://platform.openai.com/) (Brain)
  - [ElevenLabs](https://elevenlabs.io/) (Cloned Voice TTS)
  - [Simli](https://simli.com/) or HeyGen (Streaming Avatar)

### 2. Configure Environment
```bash
cp .env.example .env
```
Edit `.env` and fill in your API credentials.

### 3. Launch Services
```bash
docker compose up --build
```
- **Next.js Dashboard**: [http://localhost:3000](http://localhost:3000)
- **FastAPI Backend**: [http://localhost:8000](http://localhost:8000)
- **API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 💻 Local Workstation Setup (Without Docker)

### Backend Setup (Python 3.11)
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
playwright install chromium
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend Setup (Next.js 14)
```bash
cd frontend
npm install
npm run dev
```

---

## 🎙️ Virtual Audio & Video Driver Setup

### Windows
1. **Virtual Camera**: Install [OBS Studio](https://obsproject.com/). Start OBS and click **Start Virtual Camera**. `pyvirtualcam` will automatically stream to `OBS Virtual Camera`.
2. **Virtual Microphone**: Install [VB-CABLE Driver](https://vb-audio.com/Cable/).
   - Set **Default Playback** or targeted loopback to `CABLE Input`.
   - In Google Meet settings, select `OBS Virtual Camera` as your video device and `CABLE Output` as your microphone.

### macOS
1. Install [BlackHole Virtual Audio Driver](https://github.com/ExistentialAudio/BlackHole) (`brew install blackhole-2ch`).
2. Use OBS Virtual Camera for macOS.

### Linux
```bash
sudo modprobe v4l2loopback devices=1 video_nr=10 card_label="OBS Virtual Camera" exclusive_caps=1
```

---

## 🧪 Testing with Mock Meeting Simulator

Before joining real meetings, run the built-in offline test suite:

### Option A: Via Dashboard UI
1. Navigate to [http://localhost:3000/mock-test](http://localhost:3000/mock-test).
2. Select **Sprint Planning Q&A**.
3. Click **Run Simulation** to watch simulated colleagues ask questions and measure exact end-to-end response latency on screen.

### Option B: Via Command Line
```bash
python tests/test_pipeline.py
```
Expected output:
```
[Test RAG Response]: We are currently targeting December 15th for the MVP rollout... (Latency: 285ms)
[Mock Meeting End-to-End Latency]: 1180ms (< 2000ms SLA)
OK
```

---

## ⚠️ Known Limitations & Considerations

| Dimension | Limitation | Mitigation / Recommendation |
| :--- | :--- | :--- |
| **Bot Detection** | Google Meet / Zoom occasionally challenge automated Playwright joins with CAPTCHAs or require Google OAuth sign-in. | Run Playwright with persistent Chrome user data dir (`--user-data-dir`) with your pre-authenticated Google profile. |
| **Terms of Service** | Automating non-API participant accounts may violate platform ToS without explicit attendee authorization. | Always keep `ANNOUNCE_AI_IN_CHAT=true` enabled to ensure transparent participant disclosure. |
| **Acoustic Feedback** | If meeting audio echoes into the virtual microphone, the AI could hear and transcribe its own speech. | AvatarAttend automatically gates audio capture when `is_ai_speaking=true` to prevent feedback loops. |
| **Network Jitter** | Latency spikes on public internet can push TTFT above 2.0s. | Use regional cloud API endpoints (e.g., Deepgram us-east, Gemini Flash) closest to your meeting server. |
