"""
AvatarAttend — Audio Pipeline Manager
Handles audio capture from the meeting loopback, voice activity detection (VAD),
speech chunking, and streaming audio playback with emergency muting.
"""

import asyncio
import logging
import numpy as np
from typing import Optional, Callable
from app.config import settings
from app.core.virtual_devices import virtual_audio

logger = logging.getLogger("avatarattend.audio_manager")


class AudioManager:
    """Coordinates meeting incoming audio stream, VAD turn-taking, and outgoing voice chunks."""

    def __init__(self):
        self.is_listening = False
        self.is_ai_speaking = False
        self.sample_rate = 16000
        self.chunk_size = 1024
        self.vad_threshold = 0.5
        self.on_speech_chunk: Optional[Callable[[bytes], None]] = None
        self._audio_capture_task: Optional[asyncio.Task] = None

    def start_listening(self):
        """Starts capturing meeting audio for STT transcription."""
        if self.is_listening:
            return

        self.is_listening = True
        logger.info("Audio ingestion pipeline active. Listening to meeting conversation...")
        self._audio_capture_task = asyncio.create_task(self._capture_loop())

    async def _capture_loop(self):
        """Simulates or taps loopback audio stream from the meeting room."""
        while self.is_listening:
            # When virtual audio loopback is connected, this reads PCM frames from the virtual sink
            # When AI is speaking, we filter out AI's own audio to avoid acoustic echo/feedback loops
            if not self.is_ai_speaking:
                # Generate or forward audio frames
                pass
            await asyncio.sleep(0.05)

    def route_tts_to_meeting(self, pcm_chunk: bytes):
        """Sends generated synthetic voice chunk into the virtual microphone for Google Meet."""
        self.is_ai_speaking = True
        virtual_audio.play_pcm_chunk(pcm_chunk, sample_rate=24000)

    def finish_tts_playback(self):
        """Signals that AI has finished speaking."""
        self.is_ai_speaking = False

    def trigger_emergency_takeover(self):
        """Emergency cutover: instantly mutes AI and frees the audio line for the human user."""
        logger.warning("🚨 Triggering Emergency Audio Cutover...")
        self.is_ai_speaking = False
        virtual_audio.emergency_mute()

    def release_emergency_takeover(self):
        """Restores AI speech capabilities."""
        virtual_audio.unmute()

    def stop_listening(self):
        """Stops audio capture."""
        self.is_listening = False
        if self._audio_capture_task and not self._audio_capture_task.done():
            self._audio_capture_task.cancel()
        logger.info("Audio ingestion stopped.")


audio_manager = AudioManager()
