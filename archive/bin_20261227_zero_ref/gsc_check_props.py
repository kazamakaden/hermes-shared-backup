#!/usr/bin/env python3
"""GSC probe: confirm only the GitHub Pages property remains in the account."""
import asyncio, sys, os, urllib.parse
_d = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if p and os.path.abspath(p) != os.path.abspath(_d)]
from playwright.async_api import async_playwright

PROFILE = "/root/nlm-chrome"
GH = "https://kazamakaden.github.io/agentka-hermes/"

async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE, channel="chrome", headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--window-size=1350,1000"],
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        try:
            # try property switcher on the github property home
            url = "https://search.google.com/search-console?resource_id=" + urllib.parse.quote(GH, safe="")
            await page.goto(url, timeout=60000)
            await page.wait_for_timeout(6000)
            txt = await page.inner_text("body")
            print("HAS_SSIP:", "162-35-23-55" in txt)
            print("HAS_GH:", "kazamakaden" in txt)
            # read the property switcher list via aria/json if present
            print("TEXT_HEAD:", txt[:500].replace("\n", " | "))
            # try opening the property switcher button (find by text)
            btn = page.locator("text=kazamakaden.github.io").first
            if await btn.count():
                await btn.click()
                await page.wait_for_timeout(2500)
                t2 = await page.inner_text("body")
                print("SWITCHER_HAS_SSIP:", "162-35-23-55" in t2)
                print("SWITCHER_HAS_GH:", "kazamakaden.github.io" in t2)
                print("SWITCHER_HEAD:", t2[:600].replace("\n", " | "))
        finally:
            await ctx.close()

asyncio.run(main())
