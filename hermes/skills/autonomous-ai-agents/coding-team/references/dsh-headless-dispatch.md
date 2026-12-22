# Dispatching a code/build ORDER to `dsh headless` on the host

When the coding work is small-to-medium (1–3 stdlib files + tests), a single `dsh headless`
call with a fully specified ORDER file in the prompt is the cheapest verified path: no seat
hand-off, no re-plan round, and the acceptance commands live inside the ORDER so the worker
proves itself before reporting.

## Pre-flight (both checks cost one call)

- `which pi ness dsh` — the `pi.sh` / `ness.sh` wrappers source `/shared/bin/keylite.sh` and look for
  `/shared/kb/<name>.key`; if the binary or the key is missing on that host, the dispatch dies with
  `pi: not found` / empty key before any work. Fall back to `dsh headless` instead of debugging the wrapper.
- `ls /root/hermes_shared/kb` — if no `deepseek.key` there, do not try to export from it.

## The call that works

```bash
ssh -i /root/.ssh/id_ed25519_full root@172.17.0.1 "cd /root/hermes_shared && \
  set -a && . /root/.hermes/.env && set +a && \
  timeout 500 dsh headless 'อ่าน orders/<slug>.md แล้วทำตามทุกข้อ ... รายงาน: ไฟล์ที่สร้าง, ผลเทส, id'"
```

- **Export the host `.env` first.** `dsh` ships with no key of its own and exits on the spot with
  `MISSING_CREDENTIAL: llm-deepseek: no API key for provider route "deepseek-official"`. Sourcing
  `/root/.hermes/.env` under `set -a` is the whole fix; the API keys already live there.
- **Put the spec in a file, the reminder in the prompt.** Write the ORDER with `write_file` into
  `/shared/orders/<slug>.md` (sandbox path = host path), then keep the prompt short: read this file,
  do every item, run the acceptance commands until they pass, fix your own bugs, report the files,
  the per-test result, and the created ids.
- **Acceptance commands inside the ORDER are what make it verifiable.** End every ORDER with a
  `## คำสั่งทดสอบ` block listing literal commands and the expected exit code / output substring
  (e.g. "second `start` must exit 2", "`aging` exits 1 only when something is over threshold").
- Give the ssh call ≥ 480–540 s: a 3-file task with self-testing runs several minutes, and the tail
  of `dsh headless` output is reasoning plus the final report — tail the last 40 lines.
- Expect dsh's transcript to include its own gate run. Passing `--nums` as a comma list inside its
  report makes its `check_output.py` FAIL on the thousand-separator parse; space-separated tokens pass.

## Verify yourself (never forward the worker's report)

1. `wc -l` the new files and `cat` the state/JSON file the ORDER says it should leave behind.
2. Re-run 2–3 of the acceptance commands from the sandbox over ssh — including the negative case
   (the one that must exit non-zero or print nothing).
3. Only then run the output gate on the text you are about to send.

A `dsh headless` report is a self-report: file written + tests passed claims are worth exactly one
independent re-run, and the re-run is cheap because the acceptance commands are already written down.
