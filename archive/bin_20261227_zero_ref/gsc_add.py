#!/usr/bin/env python3
"""GSC: add URL-prefix property and dump verification page state."""
import asyncio, sys, os
_d = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if p and os.path.abspath(p) != os.path.abspath(_d)]
from playwright.async_api import async_playwright

PROFILE = "/root/nlm-chrome"
SITE = "https://162-35-23-55.sslip.io/agentka/"

async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE, channel="chrome", headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--window-size=1280,1000"],
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        try:
            await page.goto("https://search.google.com/search-console/welcome", timeout=45000)
            await page.wait_for_timeout(4000)
            inp = page.locator("input[aria-label='เพิ่มพร็อพเพอร์ตี้']")
            if await inp.count() == 0:
                inp = page.locator("input").last
            await inp.click()
            await inp.fill(SITE)
            await page.keyboard.press("Enter")
            await page.wait_for_timeout(6000)
            print("URL:", page.url)
            body = (await page.inner_text("body"))[:1800].replace("\n", " | ")
            print("TEXT:", body)
            await page.screenshot(path="/tmp/gsc_verify.png")
            print("SHOT /tmp/gsc_verify.png")
        finally:
            await ctx.close()

asyncio.run(main())
