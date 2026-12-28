#!/usr/bin/env python3
"""GSC: fill sitemap URL and submit; report result text."""
import asyncio, sys, os, json, urllib.parse
_d = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if p and os.path.abspath(p) != os.path.abspath(_d)]
from playwright.async_api import async_playwright

PROFILE = "/root/nlm-chrome"
RES = "https://kazamakaden.github.io/agentka-hermes/"
SITEMAP = "https://kazamakaden.github.io/agentka-hermes/sitemap.xml"

async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE, channel="chrome", headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--window-size=1350,1100"],
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        try:
            url = "https://search.google.com/search-console/sitemaps?resource_id=" + urllib.parse.quote(RES, safe="")
            await page.goto(url, timeout=60000)
            await page.wait_for_timeout(5000)
            inp = page.locator("input[aria-label^='ป้อน URL Sitemap']").first
            await inp.click(); await inp.fill(SITEMAP)
            await page.wait_for_timeout(500)
            # click visible 'ส่ง' submit
            n = await page.evaluate("""() => {
              const els = [...document.querySelectorAll('span,button,div[role=button]')].filter(e => e.offsetParent !== null && e.textContent.trim() === 'ส่ง');
              if (els.length) { els[els.length-1].click(); return els.length; }
              return 0;
            }""")
            print("submit clicks:", n)
            await page.wait_for_timeout(6000)
            body = await page.inner_text("body")
            print("TEXT AFTER:", body[:1500].replace("\n", " | "))
            print("OK?", "ส่ง Sitemap แล้ว" in body or "สำเร็จ" in body)
            await page.screenshot(path="/tmp/gsc_sitemap_done.png", full_page=True)
        finally:
            await ctx.close()

asyncio.run(main())
