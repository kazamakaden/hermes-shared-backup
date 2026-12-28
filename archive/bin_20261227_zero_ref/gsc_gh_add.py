#!/usr/bin/env python3
"""GSC: add URL-prefix property https://162-35-23-55.sslip.io/agentka/ and reach verification page."""
import asyncio, sys, os, json
_d = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if p and os.path.abspath(p) != os.path.abspath(_d)]
from playwright.async_api import async_playwright

PROFILE = "/root/nlm-chrome"
SITE = "https://kazamakaden.github.io/agentka-hermes/"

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
            await page.wait_for_timeout(2500)
            inp = page.locator("input[aria-label='https://www.example.com']").first
            await inp.click(); await inp.fill(SITE)
            await page.wait_for_timeout(500)
            # click the Continue button in the URL-prefix card (last visible 'ดำเนินการต่อ')
            await inp.press("Enter")
            await page.wait_for_timeout(1500)
            vis_btns = await page.evaluate('''() => [...document.querySelectorAll('span')].filter(e=>e.offsetParent!==null && e.textContent.trim()==='ดำเนินการต่อ').length''')
            print("visible continue:", vis_btns)
            if vis_btns:
                await page.evaluate('''() => { const b=[...document.querySelectorAll('span')].filter(e=>e.offsetParent!==null && e.textContent.trim()==='ดำเนินการต่อ').pop(); b.click(); }''')
            await page.wait_for_timeout(6000)
            print("URL2:", page.url)
            print("TEXT2:", (await page.inner_text("body"))[:2000].replace("\n"," | "))
            await page.screenshot(path="/tmp/gsc_verify.png", full_page=True)
            print("SHOT /tmp/gsc_verify.png")
        finally:
            await ctx.close()

asyncio.run(main())
