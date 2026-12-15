# The 7-level AI-usage ladder (used to answer "what level am I at?")

A frame the user adopted from a Thai tech video (Tech & AI Inside Out, "ไต่ระดับการใช้ AI"). He will ask
"which tier am I on now?" after each capability is added, so answer from **live config and tested
behaviour**, never from what the team docs claim.

| Level | Name | What proves it |
|---|---|---|
| 1 | Web chat | The user talks to a chat model at all |
| 2 | Connectors | MCP/connector accounts actually connected and answering (`manage_connections status`) |
| 3 | Agent takes action | Runs commands, edits files, drives a browser or desktop — not just answers |
| 4 | Context | Persistent `.md` context files + memory + skills that carry the user's rules |
| 5 | Always-on | Runs on a VPS 24/7 and is reachable from a phone (Discord/LINE bot) |
| 6 | Team of agents | An orchestrator seat plus specialist seats sharing the same context files, with routing and failover |
| 7 | Bot-to-bot | Specialists talk to each other directly to close a task without the orchestrator relaying every step |

## How to answer

1. Walk the levels in order and quote the artifact that proves each one (a script path, a connected
   account, a run log, a message id).
2. Name the highest level that is *fully* satisfied, then list the specific gaps holding back the next one.
3. Do not treat L7 as the goal. Direct agent-to-agent chatter multiplies token spend and can loop
   without a stop condition; the video's own advice is that L6 (orchestrator → specialists) is the
   efficient ceiling for most work. Only build L7 for a narrow pair, with an explicit stop condition and
   a per-round token cap.
4. The three design keys worth repeating: stay model-agnostic (routing over loyalty), keep context in
   plain `.md` so it survives a provider switch, and add one rung at a time.

## Known gaps on this stack (re-verify before quoting)

- **L2 is partial**: MCP connectors exist for a few services, but Google Drive/Gmail/Calendar need the
  user's own OAuth client (Google Cloud → OAuth consent → Desktop client → `setup.py --client-secret`); no
  hosted Google connector exists in the connector list to shortcut it.
- **L3 is covered both ways**: shell + Docker + headless browser, plus `computer_use` on the machine's own
  Xvnc desktop (see the `computer-use` skill's `references/linux-virtual-desktop.md`).
- **L6 is covered**: PLANNER plus CODER/WORKER/ADVISOR/IMAGE/RESEARCH seats, shared `.md` context, and a
  routing/failover chain.
- **L7 is built and verified (14 Nov 2026)**: `bin/b2b.sh` closed a real three-round CODER↔ADVISOR loop
  (`VERDICT: OK`, $0.028, 368 s) under a per-round char cap, wall cap and cost cap. Quote the transcript path as
  the artifact — and still say L6 is the efficient ceiling for ordinary work.

## There is no tier 8 in the source video

Recount it before answering: the video says "ทั้ง 7 เลเวล" (0:47), calls L7 the highest level and a *bonus* (6:38),
and warns at 7:27 that bot-to-bot burns tokens and loops without a stop condition. So when Kamin asks "are we tier 8
yet?", state that the ladder ends at 7 and that any eighth rung has to be defined by us.

Proposed L8 (ours, not the video's): **an agent organisation that measures, repairs and improves itself inside the
limits its owner set** — daily automated scoring, regression detection, self-repair/failover, learning that ships as
working files, and hard budget/permission rails. Answer as a dated candidate, never as achieved:
`L8 = contender, day N/60`, passing only on 60 consecutive days of ≥95% pass rate, ≥95% availability, ≤$0.60/month,
≥20 studied topics with ≥50% shipped, and zero regressions missed by the detector. Declaring L8 after one day is the
same dishonesty the breakage research documents in providers — give the day count instead.

## Two ladders — name which one he means

He now quotes a second video whose tiers are **classes of model**, not levels of use. Answer both in one reply,
one line each, never blended:

- **Usage ladder (above, ours):** how well *we* operate AI — 7 rungs, L8 defined by us.
- **AI-class ladder (his second video):** rule-based → context-based → narrow/weak → reasoning → AGI →
superintelligent → self-aware → transcendent → cosmic → godlike.

On the class ladder this stack sits at **tier 3, narrow AI**, with a fair shorthand of **3.5** because it adds real
tool use, orchestration, evals and failover. State plainly that every LLM is narrow however clever it feels (the
video says the same: it seems to reason but is still narrow), and that composing many narrow models into a team does
**not** lift you up that ladder — orchestration is not AGI. Tiers 5–10 have no artifact anyone can produce, so never
claim one: when he asks "are we tier 8?", tier 8 on that ladder is Transcendent AI, a speculative class rather than an
operating rung, and saying so is what keeps the tier-1-to-4 answers credible.
