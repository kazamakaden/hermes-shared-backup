#!/usr/bin/env python3
"""agy_ideas.py — ask Antigravity (agy CLI) 5 rounds for real-life system ideas for Agent Ka."""
import os, pathlib, subprocess, sys, time

BIN = "/root/.local/bin/agy"
OUT = pathlib.Path("/root/hermes_shared/out/agy/agentka_ideas")
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://kazamakaden.github.io/agentka-hermes/"
CTX = """Project: Agent Ka - Hermes, a personal AI agent on a tiny VPS (1 vCPU, 1.9 GB RAM, 13 GB disk).
It runs 24/7 via cron + webhooks with SQLite state (memory.db, tasks.db, cost.db, money.db), talks via Discord/LINE,
has a Bot-to-Bot v2 debate loop (blind round -> blackboard [F#] -> cross-family Red-Teamer -> NEED_TOOL -> Decision Card),
12 seats (PLANNER, CODER, WORKER, ADVISOR, GROQ, IMAGE, GOOGLE, BRAVE, SANDBOX, RESEARCHER, WRITER, FRONTEND),
91 skills, cb-breaker open-source circuit breaker, and automations: money guard + slip OCR, daily brief 07:30,
study_coach (spaced repetition), life_vault (trials/warranty/renewals), crm_lite (follow-ups), devlog,
radar (opportunities), replay_room (Bot-to-Bot replay), notify_router (P0/P1/P2 + quiet hours), proof card.
Public page (Thai/English): """ + URL + """
"""

def run_round(i, prev):
    prompt = CTX + f"""
Round {i} of 5. Propose NEW systems/capabilities Agent Ka should add or could use in real life.
Prioritise: high real-life value, low RAM (must fit 1 vCPU/1.9GB), cheap or free APIs, low maintenance.
Give exactly 5 concrete ideas. For each: name, what it does, why it matters, rough effort (S/M/L).
Do NOT repeat ideas from previous rounds:
{prev[-1500:] if prev else '(none yet)'}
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
