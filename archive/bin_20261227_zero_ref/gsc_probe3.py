#!/usr/bin/env python3
"""GSC welcome page: click URL-prefix option, fill URL, continue."""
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
            vis = await page.evaluate("""() => {
              const out = [];
              const all = [...document.querySelectorAll('*')];
              for (const e of all) {
                if (e.offsetParent === null) continue;
                const t = (e.childElementCount === 0 ? e.textContent : '').trim();
                if (!t || t.length > 80) continue;
                out.push({tag:e.tagName, t, role:e.getAttribute('role')||'', cl:(e.className||'').toString().slice(0,40)});
              }
              return out.slice(0, 80);
            }""")
            print("VISIBLE:", json.dumps(vis, ensure_ascii=False)[:3000])
            await page.screenshot(path="/tmp/gsc_welcome.png")
            print("SHOT /tmp/gsc_welcome.png")
        finally:
            await ctx.close()

asyncio.run(main())
