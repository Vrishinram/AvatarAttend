"""
AvatarAttend — Streaming TTS Module
Interacts with ElevenLabs WebSocket / Streaming API to produce realistic cloned voice chunks.
"""

import asyncio
import logging
from typing import AsyncGenerator, Optional
import httpx
from app.config import settings

logger = logging.getLogger("avatarattend.tts")


class TTSStreamManager:
    """Streams synthesized voice chunks from ElevenLabs or synthetic generator."""

    def __init__(self):
        self.api_key = settings.ELEVENLABS_API_KEY
        self.voice_id = settings.ELEVENLABS_VOICE_ID
        self.model_id = settings.ELEVENLABS_MODEL_ID

    async def stream_speech_chunks(self, text: str) -> AsyncGenerator[bytes, None]:
        """Yields audio PCM/MP3 chunks for virtual mic playback and avatar lip-sync."""
        if not self.api_key:
            logger.info("ElevenLabs API Key not configured. Using synthesized audio wave generator for test mode.")
            # Generate a 1-second synthesized audio tone burst for offline testing
            import numpy as np
            sample_rate = 24000
            t = np.linspace(0, 0.8, int(sample_rate * 0.8), False)
            audio = (np.sin(2 * np.pi * 440 * t) * 0.3 * 32767).astype(np.int16)
            pcm_bytes = audio.tobytes()

            chunk_size = 4096
            for i in range(0, len(pcm_bytes), chunk_size):
                yield pcm_bytes[i:i + chunk_size]
                await asyncio.sleep(0.04)
            return

        # Stream from ElevenLabs HTTP streaming endpoint
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}/stream"
        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg"
        }
        payload = {
            "text": text,
            "model_id": self.model_id,
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.8,
                "style": 0.0,
                "use_speaker_boost": True
            }
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                async with client.stream("POST", url, json=payload, headers=headers) as response:
                    if response.status_code != 200:
                        logger.error(f"ElevenLabs TTS failed: HTTP {response.status_code}")
                        return

                    async for chunk in response.aiter_bytes(chunk_size=2048):
                        if chunk:
                            yield chunk
        except Exception as e:
            logger.error(f"Error during ElevenLabs streaming: {e}")


tts_stream = TTSStreamManager()
