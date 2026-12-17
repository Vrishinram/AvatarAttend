"""
AvatarAttend — Virtual Device Abstraction Layer
Manages Virtual Camera (pyvirtualcam / OBS DirectShow) and Virtual Audio Devices (VB-Cable / Loopback).
Provides graceful fallback to memory/network streaming if virtual hardware is uninstalled.
"""

import logging
import numpy as np
import time
from typing import Optional, Tuple
from app.config import settings

logger = logging.getLogger("avatarattend.virtual_devices")

try:
    import pyvirtualcam
    PYVIRTUALCAM_AVAILABLE = True
except ImportError:
    PYVIRTUALCAM_AVAILABLE = False
    logger.warning("pyvirtualcam is not installed. Camera frames will be buffered in-memory/streamed via WebSocket.")

try:
    import sounddevice as sd
    SOUNDDEVICE_AVAILABLE = True
except ImportError:
    SOUNDDEVICE_AVAILABLE = False
    logger.warning("sounddevice is not installed. Virtual mic output will operate in mock/software mode.")


class VirtualCameraManager:
    """Manages virtual camera output stream for Google Meet."""
    
    def __init__(self, width: int = 1280, height: int = 720, fps: int = 30, device_name: Optional[str] = None):
        self.width = width
        self.height = height
        self.fps = fps
        self.device_name = device_name or settings.VIRTUAL_CAMERA_NAME
        self.cam: Optional[object] = None
        self.is_active = False
        self._latest_frame: Optional[np.ndarray] = None

    def start(self) -> bool:
        """Initializes the virtual camera output."""
        if not PYVIRTUALCAM_AVAILABLE:
            logger.info("Virtual camera running in Mock/Software Framebuffer mode.")
            self.is_active = True
            return True

        try:
            # Attempt to open virtual camera with fallback
            self.cam = pyvirtualcam.Camera(
                width=self.width,
                height=self.height,
                fps=self.fps,
                device=self.device_name,
                fmt=pyvirtualcam.PixelFormat.RGB
            )
            self.is_active = True
            logger.info(f"Virtual camera active on device: '{self.cam.device}' ({self.width}x{self.height} @ {self.fps}fps)")
            return True
        except Exception as e:
            logger.warning(f"Could not initialize physical virtual camera '{self.device_name}': {e}. Falling back to software buffer.")
            self.is_active = True
            return False

    def send_frame(self, frame_rgb: np.ndarray):
        """Sends an RGB numpy frame to the virtual camera device."""
        if not self.is_active:
            return

        # Store latest frame for dashboard preview
        self._latest_frame = frame_rgb

        if self.cam:
            try:
                # Ensure frame matches camera dimensions
                if frame_rgb.shape[0] != self.height or frame_rgb.shape[1] != self.width:
                    # Resize if mismatched
                    from PIL import Image
                    img = Image.fromarray(frame_rgb).resize((self.width, self.height))
                    frame_rgb = np.array(img)
                
                self.cam.send(frame_rgb)
                self.cam.sleep_until_next_frame()
            except Exception as e:
                logger.error(f"Error pushing frame to virtual camera: {e}")

    def get_latest_frame(self) -> Optional[np.ndarray]:
        """Returns the most recent frame for web preview monitoring."""
        return self._latest_frame

    def stop(self):
        """Releases virtual camera."""
        if self.cam:
            try:
                self.cam.close()
            except Exception as e:
                logger.warning(f"Error closing virtual camera: {e}")
            self.cam = None
        self.is_active = False
        logger.info("Virtual camera stopped.")


class VirtualAudioManager:
    """Manages audio routing to virtual microphone (VB-Cable) and loopback speaker capture."""

    def __init__(self, mic_device_name: Optional[str] = None, sample_rate: int = 24000):
        self.mic_device_name = mic_device_name or settings.VIRTUAL_MIC_NAME
        self.sample_rate = sample_rate
        self.output_device_id: Optional[int] = None
        self.is_muted = False
        self._resolve_device()

    def _resolve_device(self):
        """Finds audio device index matching the virtual cable input."""
        if not SOUNDDEVICE_AVAILABLE:
            return

        try:
            devices = sd.query_devices()
            for idx, dev in enumerate(devices):
                if dev['max_output_channels'] > 0 and self.mic_device_name.lower() in dev['name'].lower():
                    self.output_device_id = idx
                    logger.info(f"Resolved Virtual Mic Output to device #{idx}: {dev['name']}")
                    return
            logger.info(f"Virtual Mic '{self.mic_device_name}' not detected in system audio devices. Using default speaker.")
        except Exception as e:
            logger.warning(f"Failed querying audio devices: {e}")

    def play_pcm_chunk(self, pcm_data: bytes, sample_rate: Optional[int] = None):
        """Streams raw PCM audio chunks into the virtual microphone for Google Meet."""
        if self.is_muted:
            logger.debug("Audio playback suppressed due to active mute / emergency takeover.")
            return

        rate = sample_rate or self.sample_rate
        if not SOUNDDEVICE_AVAILABLE:
            return

        try:
            # Convert 16-bit PCM bytes to float32 numpy array
            audio_array = np.frombuffer(pcm_data, dtype=np.int16).astype(np.float32) / 32768.0
            sd.play(audio_array, samplerate=rate, device=self.output_device_id, blocking=False)
        except Exception as e:
            logger.error(f"Error playing audio chunk to virtual mic: {e}")

    def emergency_mute(self):
        """Instantly cuts all outgoing audio when user presses 'Take Over'."""
        self.is_muted = True
        if SOUNDDEVICE_AVAILABLE:
            try:
                sd.stop()
            except Exception:
                pass
        logger.warning("🚨 EMERGENCY MUTE ACTIVATED: Virtual microphone immediately silenced.")

    def unmute(self):
        """Restores AI speech output."""
        self.is_muted = False
        logger.info("Virtual microphone unmuted.")


# Singleton instances
virtual_camera = VirtualCameraManager()
virtual_audio = VirtualAudioManager()
