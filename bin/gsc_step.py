#!/usr/bin/env python3
"""GSC: click 'เพิ่มเว็บไซต์' then inspect dialog."""
import asyncio, sys, os, json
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
            await page.get_by_text("เพิ่มเว็บไซต์", exact=True).first.click()
            await page.wait_for_timeout(3000)
            print("URL1:", page.url)
            print("TEXT1:", (await page.inner_text("body"))[:1200].replace("\n"," | "))
            vis_inputs = await page.evaluate("""() => [...document.querySelectorAll('input,textarea')].filter(e=>e.offsetParent!==null).map(e=>({ph:e.placeholder||'',al:e.getAttribute('aria-label')||'',id:e.id||'',cls:(e.className||'').toString().slice(0,30)}))""")
            print("VISINPUTS:", json.dumps(vis_inputs, ensure_ascii=False)[:1500])
            await page.screenshot(path="/tmp/gsc_dialog.png")
            print("SHOT /tmp/gsc_dialog.png")
        finally:
            await ctx.close()

asyncio.run(main())
