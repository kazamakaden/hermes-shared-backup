#!/usr/bin/env python3
"""GSC: open URL-prefix property verification and click ยืนยัน (Verify)."""
import asyncio, sys, os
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
            await inp.click(); await inp.fill(SITE); await inp.press("Enter")
            await page.wait_for_timeout(6000)
            print("STEP1 URL:", page.url)
            txt = await page.inner_text("body")
            print("HAS VERIFY PAGE:", "ยืนยันความเป็นเจ้าของ" in txt)
            # click the primary 'ยืนยัน' button (exact button, not text spans)
            clicked = await page.evaluate("""() => {
              const els = [...document.querySelectorAll('button, span, div[role=button]')];
              const cands = els.filter(e => e.offsetParent !== null && e.textContent.trim() === 'ยืนยัน');
              if (cands.length) { cands[cands.length-1].click(); return cands.length; }
              return 0;
            }""")
            print("verify clicks:", clicked)
            await page.wait_for_timeout(7000)
            out = (await page.inner_text("body"))[:1500].replace("\n", " | ")
            print("AFTER:", out)
            await page.screenshot(path="/tmp/gsc_after.png", full_page=True)
        finally:
            await ctx.close()

asyncio.run(main())
