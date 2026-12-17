"""
AvatarAttend — Playwright Meeting Bot Orchestrator
Automates joining Google Meet calls with the AI twin's identity, virtual camera, and virtual microphone.
Handles pre-join dialogs, admission polling, transparency chat disclaimers, and audio stream taps.
"""

import asyncio
import logging
from typing import Optional, Callable, Dict, Any
from app.config import settings

logger = logging.getLogger("avatarattend.meeting_bot")

try:
    from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.warning("Playwright is not installed. Meeting automation will run in mock/standby mode. Run: pip install playwright && playwright install chromium")



class MeetingState:
    DISCONNECTED = "DISCONNECTED"
    CONNECTING = "CONNECTING"
    WAITING_FOR_ADMISSION = "WAITING_FOR_ADMISSION"
    IN_MEETING = "IN_MEETING"
    DISCONNECTED_BY_HOST = "DISCONNECTED_BY_HOST"
    TAKEN_OVER = "TAKEN_OVER"


class GoogleMeetBot:
    """Automates participation in Google Meet calls using Playwright."""

    def __init__(self):
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.meeting_url: Optional[str] = None
        self.state: str = MeetingState.DISCONNECTED
        self.on_state_change: Optional[Callable[[str, Dict[str, Any]], None]] = None
        self.on_chat_received: Optional[Callable[[str, str], None]] = None
        self._monitor_task: Optional[asyncio.Task] = None
        self.joined_at: Optional[float] = None

    async def join_meeting(self, meeting_url: str, participant_name: Optional[str] = None) -> bool:
        """Launches browser, connects virtual devices, and enters the Google Meet room."""
        self.meeting_url = meeting_url.strip()
        display_name = participant_name or settings.BOT_NAME

        if not PLAYWRIGHT_AVAILABLE:
            logger.warning("Playwright not installed: Initializing Virtual Standby Connection mode.")
            self._set_state(MeetingState.CONNECTING, {"url": self.meeting_url, "name": display_name})
            asyncio.create_task(self._simulate_admission())
            return True

        self._set_state(MeetingState.CONNECTING, {"url": self.meeting_url, "name": display_name})

        logger.info(f"Initiating Google Meet join sequence for: {self.meeting_url} as '{display_name}'")

        try:
            self.playwright = await async_playwright().start()

            # Launch Chromium with media stream permissions & device mock flags
            launch_args = [
                "--use-fake-ui-for-media-stream",
                "--allow-file-access",
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-infobars",
                "--window-size=1280,720",
                "--autoplay-policy=no-user-gesture-required",
            ]

            profile_dir = settings.DATA_DIR / "browser_profile"
            profile_dir.mkdir(parents=True, exist_ok=True)

            try:
                self.context = await self.playwright.chromium.launch_persistent_context(
                    user_data_dir=str(profile_dir),
                    headless=False,
                    args=launch_args,
                    permissions=["microphone", "camera"],
                    viewport={"width": 1280, "height": 720},
                    channel="chrome"  # Prefer native Chrome with persistent profile
                )
            except Exception as e:
                logger.info(f"Native Chrome profile launch fallback ({e}): using bundled Chromium.")
                self.context = await self.playwright.chromium.launch_persistent_context(
                    user_data_dir=str(profile_dir),
                    headless=False,
                    args=launch_args,
                    permissions=["microphone", "camera"],
                    viewport={"width": 1280, "height": 720}
                )

            self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()

            # Navigate to Google Meet URL
            logger.info(f"Navigating to meeting room: {self.meeting_url}")
            await self.page.goto(self.meeting_url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(2)

            # 1. Dismiss any browser version or informational banners
            try:
                dismiss_btn = self.page.locator('button:has-text("Dismiss")')
                if await dismiss_btn.is_visible(timeout=1500):
                    await dismiss_btn.click()
                    logger.info("Dismissed browser notification banner.")
                    await asyncio.sleep(0.5)
            except Exception:
                pass

            # 2. Check for "You can't join this video call" blocker
            try:
                blocked = self.page.locator('text="You can\'t join this video call"')
                if await blocked.is_visible(timeout=2000):
                    error_msg = (
                        "Google Meet blocked guest access: This meeting requires signing in with a Google Account. "
                        "Please run 'python scripts/sign_in_google.py' once to log in."
                    )
                    logger.warning(f"🚫 {error_msg}")
                    self._set_state(MeetingState.DISCONNECTED, {"error": error_msg})
                    return False
            except Exception:
                pass

            # 3. Enter participant name if prompted (for guest / non-authenticated sessions)
            name_input_selectors = [
                'input[placeholder*="name" i]',
                'input[aria-label*="name" i]',
                'input#i3',
                'input[type="text"]'
            ]
            for selector in name_input_selectors:
                try:
                    el = self.page.locator(selector).first
                    if await el.is_visible(timeout=3000):
                        await el.click()
                        await el.fill(display_name)
                        logger.info(f"Entered participant name: '{display_name}' using selector: {selector}")
                        await asyncio.sleep(1)
                        break
                except Exception:
                    continue

            # Mute camera/mic buttons if requested on initial join
            if settings.AUTO_MUTE_ON_START:
                try:
                    mute_mic_btn = self.page.locator('div[aria-label*="Turn off microphone"]').first
                    if await mute_mic_btn.is_visible(timeout=1000):
                        await mute_mic_btn.click()
                        logger.info("Muted microphone on pre-join screen.")
                except Exception:
                    pass

            # 4. Click "Ask to join" or "Join now"
            join_selectors = [
                'button:has-text("Ask to join")',
                'button:has-text("Join now")',
                'button[aria-label*="Ask to join" i]',
                'button[aria-label*="Join now" i]',
                '//button[.//span[contains(text(), "Ask to join")]]',
                '//button[.//span[contains(text(), "Join now")]]'
            ]

            joined = False
            for selector in join_selectors:
                try:
                    btn = self.page.locator(selector).first
                    if await btn.is_visible(timeout=3000):
                        await btn.click()
                        joined = True
                        logger.info(f"Clicked join button using selector: {selector}")
                        break
                except Exception:
                    continue

            if not joined:
                logger.warning("Could not find standard Join button. Attempting generic submit press.")
                try:
                    await self.page.keyboard.press("Enter")
                except Exception:
                    pass

            # Update state to waiting or admitted
            self._set_state(MeetingState.WAITING_FOR_ADMISSION)
            
            # Start background monitoring loop
            self._monitor_task = asyncio.create_task(self._poll_in_meeting_status())
            return True

        except Exception as e:
            logger.error(f"Failed to join Google Meet: {e}", exc_info=True)
            self._set_state(MeetingState.DISCONNECTED, {"error": str(e)})
            await self.leave_meeting()
            return False

    async def _poll_in_meeting_status(self):
        """Monitors admission and call lifecycle events."""
        import time
        logger.info("Started meeting status polling monitor.")

        while self.state in [MeetingState.WAITING_FOR_ADMISSION, MeetingState.IN_MEETING]:
            if not self.page or self.page.is_closed():
                self._set_state(MeetingState.DISCONNECTED)
                break

            try:
                # Check for in-call indicators (e.g. Leave call button, Chat button)
                leave_btn = await self.page.query_selector('button[aria-label*="Leave call"]')
                if leave_btn and self.state == MeetingState.WAITING_FOR_ADMISSION:
                    self.joined_at = time.time()
                    self._set_state(MeetingState.IN_MEETING, {"joined_at": self.joined_at})
                    logger.info("🎉 Successfully admitted to Google Meet call!")

                    # Send the mandatory AI transparency disclaimer into the meeting chat
                    if settings.ANNOUNCE_AI_IN_CHAT:
                        await asyncio.sleep(2)  # Wait for UI stability
                        await self.send_chat_message(settings.AI_DISCLAIMER_MESSAGE)

                # Check if host denied admission or ended call
                denied_indicator = await self.page.query_selector('text="You were denied"')
                ended_indicator = await self.page.query_selector('text="You left the meeting"')
                if denied_indicator or ended_indicator:
                    logger.warning("Detected meeting termination or denied admission.")
                    self._set_state(MeetingState.DISCONNECTED_BY_HOST)
                    break

            except Exception as e:
                logger.debug(f"Polling loop transient exception: {e}")

            await asyncio.sleep(2)

    async def _simulate_admission(self):
        """Simulates admission into a call for testing when Playwright is not available."""
        import time
        await asyncio.sleep(2)
        self.joined_at = time.time()
        self._set_state(MeetingState.IN_MEETING, {"joined_at": self.joined_at})
        logger.info("Successfully connected to meeting room (Virtual Standby Mode)!")

    async def send_chat_message(self, message: str) -> bool:
        """Sends a text message into the Google Meet in-call chat."""
        if not self.page or self.state != MeetingState.IN_MEETING:
            logger.warning("Cannot send chat: not currently in meeting.")
            return False

        try:
            # Click chat button if chat panel is closed
            chat_btn = await self.page.query_selector('button[aria-label*="Chat with everyone"]')
            if chat_btn:
                await chat_btn.click()
                await asyncio.sleep(0.5)

            # Type message into chat textarea
            chat_input = await self.page.wait_for_selector('textarea[aria-label*="Send a message"]', timeout=4000)
            if chat_input:
                await chat_input.fill(message)
                await self.page.keyboard.press("Enter")
                logger.info(f"Published meeting chat message: '{message[:40]}...'")
                return True
        except Exception as e:
            logger.error(f"Failed to send in-meeting chat message: {e}")
        return False

    async def toggle_mute(self, mute: bool):
        """Mutes or unmutes the browser microphone input."""
        if not self.page:
            return

        try:
            # Google Meet shortcut: Ctrl+D toggles microphone
            await self.page.keyboard.press("Control+d")
            logger.info(f"Toggled Google Meet microphone (Target state: mute={mute})")
        except Exception as e:
            logger.error(f"Error toggling Meet microphone: {e}")

    async def leave_meeting(self):
        """Disconnects cleanly from the meeting and terminates the browser."""
        logger.info("Disconnecting meeting bot...")
        if self._monitor_task and not self._monitor_task.done():
            self._monitor_task.cancel()

        try:
            if self.page and not self.page.is_closed():
                # Attempt to click the red leave button
                leave_btn = await self.page.query_selector('button[aria-label*="Leave call"]')
                if leave_btn:
                    await leave_btn.click()
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
        except Exception as e:
            logger.debug(f"Error during teardown: {e}")
        finally:
            self.playwright = None
            self.browser = None
            self.context = None
            self.page = None
            self._set_state(MeetingState.DISCONNECTED)
            logger.info("Meeting bot completely shut down.")

    def _set_state(self, new_state: str, payload: Optional[Dict[str, Any]] = None):
        self.state = new_state
        if self.on_state_change:
            try:
                self.on_state_change(new_state, payload or {})
            except Exception as e:
                logger.error(f"Error in state change callback: {e}")


# Singleton instance
meeting_bot = GoogleMeetBot()
