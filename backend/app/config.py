"""
AvatarAttend — Configuration Module
Typed settings with Pydantic for validation, safety thresholds, and credentials.
"""

from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # General
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    SECRET_KEY: str = "avatarattend_super_secret_development_key"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Server Ports
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    FRONTEND_PORT: int = 3000
    REDIS_URL: str = "redis://localhost:6379/0"

    # User & Bot Identity
    USER_NAME: str = "Vrishank"
    USER_EMAIL: str = "vrishank@example.com"
    BOT_NAME: str = "Vrishank's AI Twin"
    ANNOUNCE_AI_IN_CHAT: bool = True
    AI_DISCLAIMER_MESSAGE: str = (
        "🤖 Hello everyone, this is Vrishank's AI digital twin attending on their behalf. "
        "I am taking notes, can answer questions on current work, and Vrishank can take over at any moment."
    )
    AUTO_MUTE_ON_START: bool = False
    APPROVAL_MODE_DEFAULT: bool = False

    # STT Settings (Deepgram Nova-2)
    DEEPGRAM_API_KEY: Optional[str] = None
    DEEPGRAM_MODEL: str = "nova-2-meeting"
    STT_LANGUAGE: str = "en-US"

    # Brain LLM Provider & Keys
    DEFAULT_LLM_PROVIDER: str = "gemini"  # gemini | openai | anthropic
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    LLM_MODEL: str = "gemini-2.5-flash"

    # TTS Settings (ElevenLabs)
    ELEVENLABS_API_KEY: Optional[str] = None
    ELEVENLABS_VOICE_ID: Optional[str] = "21m00Tcm4TlvDq8ikWAM"  # Default clean voice ID
    ELEVENLABS_MODEL_ID: str = "eleven_turbo_v2_5"

    # Avatar Generation (Simli / HeyGen / Mock)
    AVATAR_PROVIDER: str = "simli"  # simli | heygen | mock
    SIMLI_API_KEY: Optional[str] = None
    SIMLI_FACE_ID: Optional[str] = "tmp_face_id"
    HEYGEN_API_KEY: Optional[str] = None
    HEYGEN_AVATAR_ID: Optional[str] = None

    # Virtual Media Hardware
    USE_VIRTUAL_DEVICES: bool = True
    VIRTUAL_CAMERA_NAME: str = "OBS Virtual Camera"
    VIRTUAL_MIC_NAME: str = "CABLE Input"
    VIRTUAL_SPEAKER_NAME: str = "CABLE Output"
    VIDEO_WIDTH: int = 1280
    VIDEO_HEIGHT: int = 720
    VIDEO_FPS: int = 30

    # Paths & Biometric Safety
    DATA_DIR: Path = Path("./data")
    BIOMETRIC_STORAGE_PATH: Path = Path("./data/biometrics")
    STORAGE_ENCRYPTION_KEY: Optional[str] = None
    ENFORCE_BIOMETRIC_CONSENT: bool = True

    # Conversation & Guardrails
    MAX_RESPONSE_WORDS: int = 60
    CONFIDENCE_THRESHOLD: float = 0.70
    HARD_STOP_KEYWORDS: List[str] = Field(default_factory=lambda: [
        "wire transfer", "payment", "bank account", "credit card", "salary",
        "sign contract", "execute agreement", "nda", "legal liability",
        "fire", "terminate", "layoff", "disciplinary",
        "password", "secret key", "api key", "access token"
    ])

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]


settings = Settings()
# Ensure data directories exist
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
settings.BIOMETRIC_STORAGE_PATH.mkdir(parents=True, exist_ok=True)
