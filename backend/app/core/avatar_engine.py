"""
AvatarAttend — Avatar Engine & Real-Time Face Synthesizer
Manages talking-head animation, idle micro-expressions (blinking, breathing, listening tilt),
Simli / HeyGen WebRTC bridge, and virtual camera frame output with AI watermark.
"""

import asyncio
import io
import logging
import math
import time
from typing import Optional, Dict, Any
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from app.config import settings
from app.core.virtual_devices import virtual_camera

logger = logging.getLogger("avatarattend.avatar")


class AvatarEngine:
    """Renders lifelike talking head video with natural idle behaviors and lip-sync."""

    def __init__(self, width: int = 1280, height: int = 720, fps: int = 30):
        self.width = width
        self.height = height
        self.fps = fps
        self.is_running = False
        self.is_speaking = False
        self.is_listening = True
        self.speech_amplitude = 0.0

        # Animation state
        self._frame_count = 0
        self._last_blink_time = time.time()
        self._next_blink_interval = 3.5
        self._blink_progress = 0.0  # 0.0 = open, 1.0 = fully closed
        self._render_task: Optional[asyncio.Task] = None
        self._reference_avatar_image: Optional[Image.Image] = None

        self._init_default_avatar()

    def _init_default_avatar(self):
        """Creates a professional aesthetic avatar base frame."""
        # Create a handsome gradient backdrop with a stylized executive silhouette
        img = Image.new("RGB", (self.width, self.height), color=(18, 24, 38))
        draw = ImageDraw.Draw(img)

        # Subtle background studio glow
        for r in range(350, 0, -20):
            alpha_color = (25 + int(r / 15), 32 + int(r / 12), 55 + int(r / 8))
            draw.ellipse([self.width // 2 - r, self.height // 2 - r + 40, self.width // 2 + r, self.height // 2 + r + 40], fill=alpha_color)

        self._reference_avatar_image = img

    def load_user_photo(self, photo_path_or_bytes):
        """Loads the user's enrolled profile photo for avatar animation."""
        try:
            if isinstance(photo_path_or_bytes, bytes):
                img = Image.open(io.BytesIO(photo_path_or_bytes)).convert("RGB")
            else:
                img = Image.open(photo_path_or_bytes).convert("RGB")

            # Center-crop & fit to 1280x720 canvas
            img.thumbnail((self.width, self.height))
            canvas = Image.new("RGB", (self.width, self.height), (18, 24, 38))
            x_offset = (self.width - img.width) // 2
            y_offset = (self.height - img.height) // 2
            canvas.paste(img, (x_offset, y_offset))
            self._reference_avatar_image = canvas
            logger.info("Loaded custom user avatar photo successfully.")
        except Exception as e:
            logger.error(f"Failed loading avatar photo: {e}")

    def start(self):
        """Starts the virtual camera rendering loop."""
        if self.is_running:
            return

        self.is_running = True
        virtual_camera.start()
        self._render_task = asyncio.create_task(self._animation_loop())
        logger.info(f"Avatar Engine running at {self.fps} FPS.")

    async def _animation_loop(self):
        """Main real-time rendering loop (30 FPS)."""
        frame_interval = 1.0 / self.fps

        while self.is_running:
            loop_start = time.time()
            self._frame_count += 1
            now = loop_start

            # 1. Calculate Idle Behaviors (Natural Blinking)
            if now - self._last_blink_time > self._next_blink_interval:
                # Blink animation duration ~160ms
                self._blink_progress = math.sin((now - (self._last_blink_time + self._next_blink_interval)) * math.pi / 0.16)
                if now - self._last_blink_time > self._next_blink_interval + 0.16:
                    self._last_blink_time = now
                    self._next_blink_interval = 3.0 + (hash(str(self._frame_count)) % 25) / 10.0
                    self._blink_progress = 0.0
            else:
                self._blink_progress = 0.0

            # 2. Subtle Natural Breathing & Micro-Drift (Perlin-style sinusoidal)
            drift_y = math.sin(self._frame_count * 0.05) * 2.5
            drift_x = math.cos(self._frame_count * 0.03) * 1.5
            tilt_angle = math.sin(self._frame_count * 0.02) * 0.8 if self.is_listening else 0.0

            # 3. Render Frame
            frame_rgb = self._render_frame(drift_x, drift_y, tilt_angle, self._blink_progress, self.speech_amplitude)

            # 4. Push Frame to Virtual Camera
            virtual_camera.send_frame(frame_rgb)

            # Decay speech amplitude smoothly
            if self.speech_amplitude > 0.05:
                self.speech_amplitude *= 0.85
            else:
                self.speech_amplitude = 0.0

            # Maintain steady frame rate
            elapsed = time.time() - loop_start
            sleep_time = max(0.001, frame_interval - elapsed)
            await asyncio.sleep(sleep_time)

    def _render_frame(self, drift_x: float, drift_y: float, tilt_angle: float, blink: float, mouth_open: float) -> np.ndarray:
        """Composites avatar features with transparent AI watermark overlay."""
        img = self._reference_avatar_image.copy()
        draw = ImageDraw.Draw(img)

        cx = self.width // 2 + int(drift_x)
        cy = self.height // 2 + int(drift_y)

        # Dynamic Eye Blink Representation
        eye_y = cy - 35
        left_eye_x = cx - 55
        right_eye_x = cx + 55
        eye_height = max(1, int(10 * (1.0 - max(0.0, min(1.0, blink)))))

        draw.ellipse([left_eye_x - 12, eye_y - eye_height, left_eye_x + 12, eye_y + eye_height], fill=(230, 238, 255))
        draw.ellipse([right_eye_x - 12, eye_y - eye_height, right_eye_x + 12, eye_y + eye_height], fill=(230, 238, 255))

        # Dynamic Talking Mouth Aperture
        mouth_y = cy + 65
        mouth_opening = int(22 * mouth_open)
        if mouth_opening > 2:
            draw.chord([cx - 30, mouth_y - 4, cx + 30, mouth_y + mouth_opening], start=0, end=180, fill=(150, 40, 50))
        else:
            draw.line([cx - 24, mouth_y, cx + 24, mouth_y], fill=(130, 50, 60), width=3)

        # Mandatory Consent & Transparency Watermark (Bottom Corner)
        watermark_text = f"🤖 {settings.USER_NAME}'s AI Digital Twin (Live)"
        draw.rectangle([20, self.height - 55, 340, self.height - 20], fill=(15, 23, 42))
        draw.rectangle([20, self.height - 55, 340, self.height - 20], outline=(79, 70, 229), width=1)
        draw.text((32, self.height - 47), watermark_text, fill=(241, 245, 249))

        return np.array(img)

    def set_speech_activity(self, is_speaking: bool, amplitude: float = 0.8):
        """Updates mouth animation state from audio chunks."""
        self.is_speaking = is_speaking
        self.speech_amplitude = amplitude if is_speaking else 0.0

    def stop(self):
        """Stops the avatar engine."""
        self.is_running = False
        if self._render_task and not self._render_task.done():
            self._render_task.cancel()
        virtual_camera.stop()
        logger.info("Avatar Engine stopped.")


avatar_engine = AvatarEngine()
