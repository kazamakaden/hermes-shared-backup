#!/usr/bin/env python3
"""Probe Google Search Console state with existing Chrome profile (nlm-chrome)."""
import asyncio, sys, time, os
_d = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if p and os.path.abspath(p) != os.path.abspath(_d)]
from playwright.async_api import async_playwright

PROFILE = "/root/nlm-chrome"

async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE, channel="chrome", headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--window-size=1280,900"],
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        try:
            await page.goto("https://search.google.com/search-console/welcome", timeout=45000)
            await page.wait_for_timeout(5000)
            print("URL:", page.url)
            print("TITLE:", await page.title())
            txt = await page.inner_text("body")
            print("TEXT:", txt[:800].replace("\n", " | "))
            await page.screenshot(path="/tmp/gsc_probe.png", full_page=False)
            print("SHOT:", "/tmp/gsc_probe.png")
        finally:
            await ctx.close()

asyncio.run(main())
