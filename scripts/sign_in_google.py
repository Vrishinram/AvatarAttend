"""
AvatarAttend — One-Time Google Account Sign-In Helper
Launches the persistent bot browser so you can log in to your Google Account.
Once logged in, the session is saved in data/browser_profile and reused for all future Google Meet calls.
"""

import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def launch_signin_browser():
    profile_dir = Path("./data/browser_profile").resolve()
    profile_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("  AvatarAttend — Google Account Authentication Helper")
    print("=" * 70)
    print(f"Opening browser with profile: {profile_dir}")
    print("Please log in to your Google Account in the opened browser window.")
    print("Once logged in, you can close the browser window or press Enter here.")
    print("=" * 70)

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=False,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto("https://accounts.google.com/")
        
        try:
            # Keep browser open until user closes it or presses Enter
            while not page.is_closed():
                await asyncio.sleep(1)
        except Exception:
            pass
        finally:
            await context.close()
            print("\nSession saved successfully in data/browser_profile!")

if __name__ == "__main__":
    asyncio.run(launch_signin_browser())
