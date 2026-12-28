#!/usr/bin/env python3
"""Inspect GSC welcome page DOM (inputs/buttons) to automate property add."""
import asyncio, sys, os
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
            await page.wait_for_timeout(4000)
            inputs = await page.eval_on_selector_all(
                "input,textarea",
                "els => els.map(e => ({tag:e.tagName, ph:e.placeholder||'', name:e.name||'', id:e.id||'', label:e.getAttribute('aria-label')||'', type:e.type}))")
            print("INPUTS:", inputs)
            buttons = await page.eval_on_selector_all(
                "button,[role=button],a[role=button]",
                "els => els.map(e => (e.innerText||'').trim().slice(0,40)).filter(Boolean)")
            print("BUTTONS:", buttons[:25])
            await page.screenshot(path="/tmp/gsc_probe2.png")
            print("shot /tmp/gsc_probe2.png")
        finally:
            await ctx.close()

asyncio.run(main())
