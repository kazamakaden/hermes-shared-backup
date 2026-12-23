#!/usr/bin/env python3
"""GSC: remove the old sslip.io property from Search Console."""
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
            await page.wait_for_timeout(5000)
            n1 = await page.evaluate("""() => {
              const els = [...document.querySelectorAll('span,button,div[role=button],a')].filter(e => e.offsetParent !== null && e.textContent.trim() === 'นำพร็อพเพอร์ตี้ออก');
              if (els.length) { els[els.length-1].click(); return els.length; }
              return 0;
            }""")
            print("clicked remove:", n1)
            await page.wait_for_timeout(2500)
            print("DIALOG:", (await page.inner_text("body"))[-500:].replace("\n", " | "))
            await page.screenshot(path="/tmp/gsc_remove_dialog.png")
            n2 = await page.evaluate("""() => {
              const els = [...document.querySelectorAll('button,span,div[role=button]')].filter(e => e.offsetParent !== null && /^(นำพร็อพเพอร์ตี้ออก|ลบ|ยืนยัน|Remove property)$/.test(e.textContent.trim()));
              if (els.length) { els[els.length-1].click(); return els.map(e=>e.textContent.trim()); }
              return 0;
            }""")
            print("confirm clicks:", n2)
            await page.wait_for_timeout(5000)
            print("AFTER URL:", page.url)
            print("AFTER:", (await page.inner_text("body"))[:400].replace("\n", " | "))
            await page.screenshot(path="/tmp/gsc_remove_after.png")
        finally:
            await ctx.close()

asyncio.run(main())
