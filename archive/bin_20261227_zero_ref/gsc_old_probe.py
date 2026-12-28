#!/usr/bin/env python3
"""GSC: inspect the old sslip.io property settings page (then optionally remove)."""
import asyncio, sys, os, urllib.parse
_d = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if p and os.path.abspath(p) != os.path.abspath(_d)]
from playwright.async_api import async_playwright

PROFILE = "/root/nlm-chrome"
RES = "https://162-35-23-55.sslip.io/agentka/"

async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE, channel="chrome", headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--window-size=1350,1050"],
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        try:
            url = "https://search.google.com/search-console/settings?resource_id=" + urllib.parse.quote(RES, safe="")
            await page.goto(url, timeout=60000)
            await page.wait_for_timeout(6000)
            print("URL:", page.url)
            print("TEXT:", (await page.inner_text("body"))[:1500].replace("\n", " | "))
            await page.screenshot(path="/tmp/gsc_old_settings.png", full_page=True)
        finally:
            await ctx.close()

asyncio.run(main())
