#!/usr/bin/env python3
"""agy_score.py — ask Antigravity (agy CLI) 5 rounds: re-score the public site/system, say what to update or stop."""
import os, pathlib, subprocess, time

BIN = "/root/.local/bin/agy"
OUT = pathlib.Path("/root/hermes_shared/out/agy/agentka_score")
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://kazamakaden.github.io/agentka-hermes/"
CTX = f"""Project: Agent Ka - Hermes. Public site (Thai/English): {URL}
What changed since the last review (you scored 8.5 -> 9, then gave 5 rough edges that were fixed):
- Accordions for the 12-seat table, Skills, Permissions, Quick start
- Redacted real output samples: money_guard alert, 07:30 daily brief, replay_room old-vs-new table with takeaway line
- Redacted Bot-to-Bot Discord thread (Luna/Geo/Ami/Red-Teamer) with colored avatars and role caption
- Removed duplicate sections, removed a real file name (ETHRIX), added 23 Dec timeline entry, EN left clean
- New automations shipped and listed: decision_ledger, health_log, bill_watch, doc_vault, fineprint_guard, voice_action intents
- Changelog v0.1 - v0.4, cb-breaker (MIT) open-source module, llms.txt, JSON-LD, sitemap, GSC + IndexNow
"""


def run_round(i, prev):
    prompt = CTX + f"""
Round {i} of 5. Act as a strict but fair reviewer.
1) Give a score out of 10 for the public project (one line why).
2) Name the top 3 things still worth updating, if any (with S/M/L effort).
3) Say clearly: is it worth keeping on updating, or is it good enough to stop and just do real-life work?
Keep the answer compact and different from your previous rounds; avoid repeating suggestions.
{prev[-1200:] if prev else '(round 1: no previous rounds)'}
"""
    t0 = time.time()
    r = subprocess.run([BIN, "-p", prompt, "--mode", "accept-edits", "--dangerously-skip-permissions"],
                       capture_output=True, text=True, timeout=240)
    out = (r.stdout or "").strip() or (r.stderr or "").strip()
    (OUT / f"round_{i}.md").write_text(out)
    print(f"=== ROUND {i} ({time.time()-t0:.0f}s, {len(out)} chars) ===")
    print(out[:1200])
    return out


def main():
    prev = ""
    for i in range(1, 6):
        try:
            o = run_round(i, prev)
            prev += "\n" + o
        except Exception as e:
            print("round", i, "ERR", e)


if __name__ == "__main__":
    main()
