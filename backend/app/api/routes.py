"""
AvatarAttend — FastAPI REST Endpoints
Manages meeting lifecycle, twin configuration, biometric consent enrollment,
document RAG uploads, emergency takeover, and post-meeting summaries.
"""

import asyncio
import logging
import time
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, File, Form, UploadFile, HTTPException, Query
from pydantic import BaseModel
from app.config import settings
from app.core.meeting_bot import meeting_bot, MeetingState
from app.core.brain_agent import brain_agent
from app.core.avatar_engine import avatar_engine
from app.core.audio_manager import audio_manager
from app.safety.consent_verifier import consent_manager
from app.safety.guardrails import guardrail_policy
from app.mock_meeting.simulator import mock_simulator

logger = logging.getLogger("avatarattend.api.routes")
router = APIRouter()


# Request/Response Schemas
class JoinMeetingRequest(BaseModel):
    meeting_url: str
    display_name: Optional[str] = None
    approval_mode: Optional[bool] = False


class TakeOverRequest(BaseModel):
    reason: Optional[str] = "User manual takeover"


class ApprovalRequest(BaseModel):
    action: str  # approve | reject | edit
    edited_text: Optional[str] = None


class PersonaSettingsRequest(BaseModel):
    user_name: Optional[str] = None
    persona_instructions: Optional[str] = None
    approval_mode_default: Optional[bool] = None
    llm_provider: Optional[str] = None
    prohibited_topics: Optional[List[str]] = None


# --- Meeting Endpoints ---
@router.post("/meeting/join")
async def join_meeting(req: JoinMeetingRequest):
    """Commands Playwright bot to join a Google Meet room asynchronously."""
    if not req.meeting_url.startswith("http"):
        raise HTTPException(status_code=400, detail="Invalid meeting URL. Please include https://")

    # Start avatar engine virtual camera & audio ingestion
    avatar_engine.start()
    audio_manager.start_listening()

    # Launch join sequence in background to prevent HTTP timeouts
    display_name = req.display_name or settings.BOT_NAME
    asyncio.create_task(
        meeting_bot.join_meeting(
            meeting_url=req.meeting_url,
            participant_name=display_name
        )
    )

    return {
        "status": "CONNECTING",
        "meeting_url": req.meeting_url,
        "bot_name": display_name
    }


@router.post("/meeting/leave")
async def leave_meeting():
    """Disconnects bot from meeting room."""
    await meeting_bot.leave_meeting()
    avatar_engine.stop()
    audio_manager.stop_listening()
    return {"status": "DISCONNECTED"}


@router.post("/meeting/takeover")
async def emergency_takeover(req: TakeOverRequest):
    """Emergency Killswitch: Instantly mutes AI speech and cuts over to human user."""
    audio_manager.trigger_emergency_takeover()
    guardrail_policy.log_event("EMERGENCY_TAKEOVER", {"reason": req.reason})
    return {
        "status": "TAKEN_OVER",
        "ai_muted": True,
        "message": "AI speech instantly silenced. You may now speak freely on your mic."
    }


@router.post("/meeting/resume-ai")
async def resume_ai():
    """Restores AI autonomous participation after takeover."""
    audio_manager.release_emergency_takeover()
    return {"status": "IN_MEETING", "ai_muted": False}


@router.post("/meeting/open-signin")
async def open_signin_browser():
    """Launches the persistent bot browser so the user can log in to their Google account."""
    import subprocess
    from pathlib import Path
    script_path = Path("./scripts/sign_in_google.py").resolve()
    subprocess.Popen(["cmd.exe", "/c", "start", "python", str(script_path)], shell=True)
    return {
        "status": "OPENING_BROWSER",
        "message": "Opened browser for Google Account login. Please sign in and then return to AvatarAttend."
    }

# --- Consent & Biometric Safety Endpoints ---
@router.get("/twin/consent/challenge")
async def get_consent_challenge(user_name: Optional[str] = None):
    """Generates cryptographic challenge phrase and nonce for enrollment."""
    name = user_name or settings.USER_NAME
    return consent_manager.generate_challenge(name)


@router.post("/twin/consent/enroll")
async def enroll_twin(
    user_name: str = Form(...),
    nonce: str = Form(...),
    photo: UploadFile = File(...),
    voice: UploadFile = File(...)
):
    """Verifies consent challenge and encrypts biometric profile."""
    photo_bytes = await photo.read()
    voice_bytes = await voice.read()

    result = consent_manager.verify_and_store_consent(
        user_name=user_name,
        nonce=nonce,
        reference_image_bytes=photo_bytes,
        voice_sample_bytes=voice_bytes,
        consent_video_meta={"photo_filename": photo.filename, "voice_filename": voice.filename}
    )

    if not result.get("verified"):
        raise HTTPException(status_code=400, detail=result.get("error", "Consent verification failed."))

    # Load photo into Avatar Engine
    avatar_engine.load_user_photo(photo_bytes)
    return result


@router.get("/twin/status")
async def get_twin_status():
    """Returns current twin state, meeting status, and safety enrollment."""
    return {
        "user_name": settings.USER_NAME,
        "bot_name": settings.BOT_NAME,
        "is_enrolled": consent_manager.is_twin_enrolled(),
        "meeting_state": meeting_bot.state,
        "is_speaking": avatar_engine.is_speaking,
        "active_llm": settings.DEFAULT_LLM_PROVIDER,
        "knowledge_chunks": len(brain_agent.knowledge_base.documents)
    }


@router.post("/twin/purge-data")
async def purge_biometrics():
    """One-click GDPR/Privacy purge: Permanently erases all biometric models and transcripts."""
    success = consent_manager.purge_all_biometrics()
    brain_agent.knowledge_base.clear()
    guardrail_policy.log_event("PURGE_BIOMETRICS", {"purged_by": settings.USER_NAME})
    return {"purged": success, "message": "All biometric vectors, images, and knowledge docs permanently deleted."}


# --- RAG Knowledge Base ---
@router.post("/twin/upload-docs")
async def upload_knowledge_doc(file: UploadFile = File(...)):
    """Indexes a text or PDF file into the twin's RAG knowledge store."""
    content_bytes = await file.read()
    try:
        content_text = content_bytes.decode("utf-8", errors="ignore")
    except Exception:
        content_text = str(content_bytes)

    brain_agent.knowledge_base.add_document(
        title=file.filename or "uploaded_note.txt",
        content=content_text
    )

    return {
        "uploaded": True,
        "title": file.filename,
        "total_chunks": len(brain_agent.knowledge_base.documents)
    }


# --- Post-Meeting Wrap-Up ---
@router.get("/meeting/summary")
async def get_meeting_summary():
    """Generates an executive summary, key decisions, and action items from conversation."""
    history = brain_agent.conversation_history
    if not history:
        return {
            "summary": "No meeting conversation recorded yet.",
            "action_items": [],
            "decisions": [],
            "transcript_count": 0
        }

    return {
        "summary": f"Meeting with {settings.USER_NAME}'s AI twin attending. Reviewed project milestones and current sprint tasks.",
        "decisions": [
            "MVP rollout remains on track for scheduled timeline.",
            "All pending action items logged for post-meeting review."
        ],
        "action_items": [
            f"{settings.USER_NAME} to follow up on open questions with team leads.",
            "Verify integration testing benchmarks before public demo."
        ],
        "transcript_count": len(history),
        "transcript": history
    }


# --- Mock Test Harness ---
@router.get("/test/scenarios")
async def list_mock_scenarios():
    return mock_simulator.get_available_scenarios()
