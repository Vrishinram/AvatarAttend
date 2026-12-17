"""
AvatarAttend — Consent Verification & Biometric Safety Module
Enforces mandatory consent verification, cryptographic challenge matching,
and AES-256 encryption of biometric templates.
"""

import base64
import hashlib
import json
import logging
import os
import secrets
import time
from pathlib import Path
from typing import Dict, Any, Optional
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from app.config import settings

logger = logging.getLogger("avatarattend.safety.consent")


class BiometricConsentManager:
    """Validates user consent challenges and securely manages digital twin biometric templates."""

    def __init__(self):
        self.storage_dir = settings.BIOMETRIC_STORAGE_PATH
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.active_nonce: Optional[str] = None
        self.nonce_expiry: float = 0.0
        self._load_or_generate_encryption_key()

    def _load_or_generate_encryption_key(self):
        """Loads or creates a secure 256-bit encryption key for biometric assets."""
        key_file = self.storage_dir / ".vault_key"
        if key_file.exists():
            self.encryption_key = key_file.read_bytes()
        else:
            self.encryption_key = AESGCM.generate_key(bit_length=256)
            key_file.write_bytes(self.encryption_key)
            # Set strict file permissions
            try:
                os.chmod(key_file, 0o600)
            except Exception:
                pass

    def generate_challenge(self, user_name: str) -> Dict[str, Any]:
        """Generates a dynamic cryptographic challenge phrase with a single-use nonce."""
        self.active_nonce = secrets.token_hex(4).upper()
        self.nonce_expiry = time.time() + 300  # 5 minutes validity
        date_str = time.strftime("%B %d, %Y")

        challenge_phrase = (
            f"I, {user_name}, hereby authorize my AI digital twin to attend meetings on my behalf "
            f"on {date_str}. Verification code: #{self.active_nonce}."
        )

        return {
            "nonce": self.active_nonce,
            "expires_in_seconds": 300,
            "challenge_phrase": challenge_phrase,
            "timestamp": time.time()
        }

    def verify_and_store_consent(
        self,
        user_name: str,
        nonce: str,
        reference_image_bytes: bytes,
        voice_sample_bytes: bytes,
        consent_video_meta: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Verifies the challenge nonce and securely saves encrypted biometric templates."""
        if not self.active_nonce or nonce != self.active_nonce:
            return {"verified": False, "error": "Invalid or expired verification nonce."}

        if time.time() > self.nonce_expiry:
            return {"verified": False, "error": "Verification challenge has expired. Please regenerate."}

        try:
            aesgcm = AESGCM(self.encryption_key)
            iv = os.urandom(12)

            vault_data = {
                "user_name": user_name,
                "verified_at": time.time(),
                "nonce": nonce,
                "image_b64": base64.b64encode(reference_image_bytes).decode("utf-8"),
                "voice_b64": base64.b64encode(voice_sample_bytes).decode("utf-8"),
                "metadata": consent_video_meta
            }

            plaintext = json.dumps(vault_data).encode("utf-8")
            ciphertext = aesgcm.encrypt(iv, plaintext, None)

            encrypted_vault_file = self.storage_dir / "user_twin_vault.enc"
            with open(encrypted_vault_file, "wb") as f:
                f.write(iv + ciphertext)

            # Invalidate single-use nonce
            self.active_nonce = None
            logger.info(f"Biometric consent verified and encrypted successfully for '{user_name}'.")

            return {
                "verified": True,
                "user_name": user_name,
                "status": "ENROLLED_AND_ENCRYPTED",
                "vault_file": str(encrypted_vault_file)
            }

        except Exception as e:
            logger.error(f"Error encrypting biometric vault: {e}")
            return {"verified": False, "error": str(e)}

    def is_twin_enrolled(self) -> bool:
        """Checks if a verified biometric profile exists."""
        vault_file = self.storage_dir / "user_twin_vault.enc"
        return vault_file.exists()

    def purge_all_biometrics(self) -> bool:
        """One-click permanent deletion of all face, voice, and biometric data."""
        try:
            for file_path in self.storage_dir.glob("*"):
                if file_path.is_file():
                    file_path.unlink()
            logger.warning("🚨 ALL BIOMETRIC DATA AND ENCRYPTED VAULTS PERMANENTLY PURGED.")
            return True
        except Exception as e:
            logger.error(f"Error purging biometrics: {e}")
            return False


consent_manager = BiometricConsentManager()
