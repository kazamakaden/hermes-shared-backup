#!/usr/bin/env python3
"""GSC: submit sitemap for the verified URL-prefix property."""
import asyncio, sys, os, json
_d = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if p and os.path.abspath(p) != os.path.abspath(_d)]
from playwright.async_api import async_playwright

PROFILE = "/root/nlm-chrome"
RES = "https://162-35-23-55.sslip.io/agentka/"
SITEMAP = "https://162-35-23-55.sslip.io/sitemap.xml"

async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE, channel="chrome", headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--window-size=1350,1100"],
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        try:
            url = ("https://search.google.com/search-console/sitemaps?resource_id="
                   + __import__("urllib.parse").parse.quote(RES, safe=""))
            await page.goto(url, timeout=60000)
            await page.wait_for_timeout(6000)
            print("URL:", page.url)
            print("TEXT:", (await page.inner_text("body"))[:1200].replace("\n", " | "))
            vis = await page.evaluate("""() => [...document.querySelectorAll('input,textarea')].filter(e=>e.offsetParent!==null).map(e=>({al:e.getAttribute('aria-label')||'',ph:e.placeholder||'',id:e.id||''}))""")
            print("INPUTS:", json.dumps(vis, ensure_ascii=False)[:800])
            await page.screenshot(path="/tmp/gsc_sitemap.png", full_page=True)
        finally:
            await ctx.close()

asyncio.run(main())
