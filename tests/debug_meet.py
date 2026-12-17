import asyncio
from playwright.async_api import async_playwright

async def check_body():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://meet.google.com/wok-zvoa-nuk", wait_until="domcontentloaded")
        await asyncio.sleep(2)
        text = await page.inner_text("body")
        print("=== BODY TEXT ===")
        print(text)
        print("=================")

if __name__ == "__main__":
    asyncio.run(check_body())
