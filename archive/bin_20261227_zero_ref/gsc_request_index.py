#!/usr/bin/env python3
"""GSC: URL inspection -> request indexing. usage: gsc_request_index.py <url>"""
import asyncio, sys, os, json, urllib.parse
_d = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if p and os.path.abspath(p) != os.path.abspath(_d)]
from playwright.async_api import async_playwright

PROFILE = "/root/nlm-chrome"
RES = "https://162-35-23-55.sslip.io/agentka/"
TARGET = sys.argv[1] if len(sys.argv) > 1 else RES

async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE, channel="chrome", headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--window-size=1350,1100"],
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        try:
            url = "https://search.google.com/search-console?resource_id=" + urllib.parse.quote(RES, safe="")
            await page.goto(url, timeout=60000)
            await page.wait_for_timeout(5000)
            inp = page.locator(f"input[aria-label^='ตรวจสอบ URL']").first
            await inp.click(); await inp.fill(TARGET); await inp.press("Enter")
            await page.wait_for_timeout(8000)
            body = await page.inner_text("body")
            print("INSPECT TEXT:", body[-900:].replace("\n", " | "))
            clicked = await page.evaluate("""() => {
              const els = [...document.querySelectorAll('span,button,div[role=button]')];
              const c = els.filter(e => e.offsetParent !== null && /ขอการจัดทำดัชนี|Request indexing/.test(e.textContent.trim()));
              if (c.length) { c[c.length-1].click(); return c.length; }
              return 0;
            }""")
            print("request clicks:", clicked)
            await page.wait_for_timeout(8000)
            print("AFTER:", (await page.inner_text("body"))[-700:].replace("\n", " | "))
            await page.screenshot(path="/tmp/gsc_index_req.png", full_page=True)
        finally:
            await ctx.close()

asyncio.run(main())
