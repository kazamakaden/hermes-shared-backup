# Operating Loop — running the team from terse chat commands

Kamin often drives the team with two or three words per message: `go on`, `go make it done`,
`keep reaching more`, `go`. The command refers to whatever queue you ended your previous turn with,
so the queue is part of the deliverable, not politeness.

## What a terse command means

- **`go on` / `go` = execute the top open item now.** Do not ask which one, do not re-confirm, do not
  summarise the plan again. Pick the item you named last turn, do it, report the measured result.
- **`go make it done` = stop explaining the blocker and finish it** — find a route that does not need the
  user's hands (another tool, another path, an existing whitelisted script), and if the only route genuinely
  needs their shell, produce a single paste-able line and continue with everything else meanwhile.
- **`keep reaching / find way` = research or discover, with no artefact expected yet.** Return findings with
  sources and a hire/no-hire style verdict, not a proposal for what you might research next.

## End every turn with a numbered queue

Close with 2–3 numbered items, the one you would do next first, each with the tool or command it needs. That
is what the next `go on` executes. A turn that ends with a question instead of a queue stalls the whole loop;
a low-stakes default you state out loud beats a question.

## Report shape

Short, number-first, mobile-readable (he usually reads on a phone): result line with the measurement, then the
before → after, the commit id when files changed, then the queue. Avoid wide tables — bullets or `key: value`
lines survive a phone screen. When a script supports it, print the one command that reproduces the result.

## Work that needs the host shell

Anything the sandbox cannot reach (installing `~/.hermes/scripts` files, `crontab`, `.env`, vendor keys) becomes
one line in a `HOST_OPS_*.md` file under `/shared` and gets mentioned once per turn, never repeated as a blocker.
Shape the line so it can be pasted from a phone: one command, no heredoc, no secret pasted into chat — write the
key to `/root/hermes_shared/kb/<name>.key` and let the tool read it from there.

## Honesty rules inside the loop

- **Correct your own earlier claim first, then give the new number.** When a benchmark turns out to have been
  measuring a one-line runtime bug, or a "missing harness" already existed, say that in the first sentence.
- **Never present a proposal as a measurement.** If a number came from a paper, name the paper and the figure; if it
  came from our own run, name the command. Anything else is a guess and gets labelled as one.
- **Say the peak-price window once** when a paid engine is about to run (08:00–11:00 and 13:00–17:00 ICT, double
  price), then either defer it or state the cost — do not re-raise it every turn.
