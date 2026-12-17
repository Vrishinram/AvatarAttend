"""
AvatarAttend — Streaming STT & Speaker Diarization Module
Integrates with Deepgram Nova-2 streaming WebSocket API for ultra-low latency (<250ms) speech recognition.
"""

import asyncio
import json
import logging
from typing import Optional, Callable, Dict, Any
from app.config import settings

logger = logging.getLogger("avatarattend.stt")

try:
    from deepgram import (
        DeepgramClient,
        LiveTranscriptionEvents,
        LiveOptions,
        DeepgramClientOptions,
    )
    DEEPGRAM_AVAILABLE = True
except ImportError:
    DEEPGRAM_AVAILABLE = False
    logger.warning("deepgram-sdk not installed. Falling back to software STT mock.")


class STTStreamManager:
    """Manages real-time audio streaming to Deepgram Nova-2 with diarization."""

    def __init__(self):
        self.client = None
        self.connection = None
        self.is_connected = False
        self.on_transcript_callback: Optional[Callable[[Dict[str, Any]], None]] = None

    async def connect(self, on_transcript: Callable[[Dict[str, Any]], None]):
        """Connects streaming WebSocket to Deepgram Nova-2."""
        self.on_transcript_callback = on_transcript

        if not settings.DEEPGRAM_API_KEY or not DEEPGRAM_AVAILABLE:
            logger.info("Using Simulated / In-Memory STT Engine (No Deepgram API key provided).")
            self.is_connected = True
            return

        try:
            config = DeepgramClientOptions(options={"keepalive": "true"})
            self.client = DeepgramClient(settings.DEEPGRAM_API_KEY, config)

            self.connection = self.client.listen.asyncwebsocket.v("1")

            # Register event handlers
            self.connection.on(LiveTranscriptionEvents.Transcript, self._handle_transcript)
            self.connection.on(LiveTranscriptionEvents.Error, self._handle_error)

            options = LiveOptions(
                model=settings.DEEPGRAM_MODEL,
                language=settings.STT_LANGUAGE,
                smart_format=True,
                diarize=True,  # Enables speaker identification
                interim_results=True,
                endpointing=300,  # 300ms pause indicates end of turn
                utterance_end_ms=1000,
                vad_events=True
            )

            await self.connection.start(options)
            self.is_connected = True
            logger.info("Connected to Deepgram Nova-2 streaming STT with speaker diarization.")

        except Exception as e:
            logger.error(f"Failed to connect to Deepgram STT: {e}")
            self.is_connected = False

    async def send_audio_chunk(self, pcm_chunk: bytes):
        """Sends raw audio buffer to Deepgram."""
        if self.connection and self.is_connected:
            try:
                await self.connection.send(pcm_chunk)
            except Exception as e:
                logger.error(f"Error sending audio chunk to STT: {e}")

    async def _handle_transcript(self, *args, **kwargs):
        """Processes transcript event from Deepgram."""
        try:
            result = kwargs.get("result")
            if not result:
                return

            channel = result.channel
            alternatives = channel.alternatives
            if not alternatives:
                return

            alt = alternatives[0]
            transcript = alt.transcript
            if not transcript or not transcript.strip():
                return

            is_final = result.is_final
            words = alt.words or []
            speaker = words[0].speaker if words else 0

            payload = {
                "transcript": transcript.strip(),
                "is_final": is_final,
                "speaker": f"Speaker {speaker}",
                "confidence": alt.confidence,
                "timestamp": asyncio.get_event_loop().time()
            }

            if self.on_transcript_callback:
                self.on_transcript_callback(payload)

        except Exception as e:
            logger.error(f"Error parsing Deepgram transcript payload: {e}")

    async def _handle_error(self, *args, **kwargs):
        logger.error(f"Deepgram WebSocket Error: {kwargs.get('error')}")

    async def disconnect(self):
        """Closes STT WebSocket stream."""
        if self.connection:
            try:
                await self.connection.finish()
            except Exception:
                pass
            self.connection = None
        self.is_connected = False
        logger.info("STT stream disconnected.")


stt_stream = STTStreamManager()
