---
name: repo-adoption-triage
description: "Use when asked if an external repo is worth adopting."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [evaluation, oss, spike, verification, thai]
    related_skills: [codebase-inspection, spike, delivery-gates]
---

# Repo adoption triage ("go get this GitHub — what does it help us?")

Kamin sends a repository (often a screenshot of the URL) and asks what it is good for. The answer is a verdict
backed by one stage actually run, not a README summary. Anyone can write a README; the question is whether it runs
on *this* box and whether the job it does is one we have.

## When to Use

- Kamin pastes a repo URL or a screenshot of one and asks "what does this help us / go download this".
- A tool, model or pipeline is proposed for the team and the question is whether it runs on this VPS.
- Not for our own codebase (that is `codebase-inspection`) and not for validating an idea of ours (`spike`).

## Procedure

1. **Clone shallow into a scratch dir, not the working tree.**
   ```bash
   mkdir -p /workspace/repos && cd /workspace/repos
   git clone --depth 1 <url> && cd <name>
   ```
   Read `README.md` **and the main entry file end to end** — a 130-line pipeline is one pass and tells you the real
   contract. Note LOC, licence, and every runtime requirement it names.
2. **List the hard requirements before installing anything**: model weights (GB), GPU, RAM, API keys, OS-specific
   steps (Homebrew-only instructions), and what it does *not* handle (its limits section is usually the most honest
   part of the repo).
3. **Size the box against those requirements** — `nproc`, `free -m`, `df -h <target>`. If it needs a multi-GB local
   model and the box is 1 core / ~2 GB RAM / no GPU, say so at once and plan to substitute the model stage with an
   API; never download weights you cannot run.
4. **Install and run only the stage that is cheap and self-contained** (classic OCR / parse / pre-processing). Use
   the repo's own bundled sample. Measure it: elapsed time, output units, garbage rate. That measurement is what
   makes the verdict honest.
5. **Prove the remaining plumbing with a substituted stage** when the real one cannot run here — see
   `references/plumbing-verification.md`. The claim you may make is "the pipeline produces the artifact", not "the
   model works".
6. **Write the verdict file** at `/shared/engines/<repo-name>.md`: what it does, verified vs unverified (with the
   numbers), licence (repo and weights separately), the reusable part (usually a rule layer or a format, not the
   whole repo), and a worth-it clause tied to frequency ("worth it several times a day; not for a few a month").
7. **Reply short**: 5–6 lines with measured numbers, the blocker, the reusable part, and one offer ("I can give Pi
   an ORDER to swap the model stage to the API and run a real sample"). Attach the verdict file path.
8. **Close the loop when the verdict is "no use".** Put the decision at the top of the verdict file (who decided, and
   the trigger that would make it worth revisiting — "if receipts reach ~3/day, pull it back"), then delete the clone
   and every downloaded weight, keeping only what is reusable (entry file, README, licence) under
   `/shared/engines/<repo-name>/`. Kamin tracks disk waste; a scratch clone left in `/workspace/repos` after a decline
   reads as an adoption that happened.

## Rules

- **Name the reusable part, not just the verdict.** In an image→Excel pipeline the value is often the number-check
  layer (a figure must appear in the OCR text, checksum on the tax id, Buddhist-era date parsing) — portable; the
  rest is a thin wrapper over two models.
- **A mocked stage is not a tested stage.** Say "verified with a mock" in the same sentence as the pass and list
  the real stage as unverified. Blurring the two is the fabrication class the delivery gate exists for.
- **Download only the files the stage needs.** `huggingface_hub.snapshot_download(..., allow_patterns=[...])`
  skips a `pytorch/` directory that would otherwise dwarf the actual ONNX runtime.
- **Do not propose a build before the verdict.** The integration offer is one line at the end; a plan written before
  the user asked to adopt it is wasted work.
- **Keep the repo out of the working tree** unless adoption is approved — `/workspace/repos/<name>` stays scratch.

## References

- `references/plumbing-verification.md` — mock an unavailable model stage to prove a pipeline end to end, plus the
  process-kill and port pitfalls that come with it.
