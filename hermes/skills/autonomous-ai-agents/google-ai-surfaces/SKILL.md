---
name: google-ai-surfaces
description: "Use when trying Gemini/Antigravity/Flow/NotebookLM on VPS."
version: 1.0.0
author: Agent Ka
license: MIT
metadata:
  hermes:
    tags: [gemini, antigravity, notebooklm, google-flow, browser, vps]
    related_skills: [coding-team, computer-use, youtube-content]
---

# Google AI surfaces on Kamin's VPS

## When to use

Kamin asks to try/use Gemini Pro web features (Skills, Connectors, Canvas, Google Flow),
Antigravity, or Gemini Notebook (NotebookLM), or sends a Gemini-related video/claim to "try".

Pick the surface by what is reachable — three work, one does not:

| Surface | Reachable? | How |
|---|---|---|
| Antigravity | yes (signed in) | `agy` CLI on host via `bin/agy.sh` |
| Gemini Notebook (NotebookLM) | yes (auth valid) | `nlm.sh` CLI on host |
| Gemini web chat / code gen | yes, anonymous only | `browser_exec` -> gemini.google.com/app |
| Gemini web Skills/Connectors, Canvas panel, Google Flow | no | needs a signed-in Google session — see below |

## 1) Antigravity — agy CLI (host)

```bash
ssh -i /root/.ssh/id_ed25519_full -o StrictHostKeyChecking=no root@172.17.0.1 \
  'bash /root/hermes_shared/bin/agy.sh -C /root/hermes_shared/out/agy/<job> -t 240 "<prompt>"'
```

- Wrapper runs `agy -p ... --mode accept-edits --dangerously-skip-permissions`; signed in as the
  Google account (`agy login --status`). Output lands in `/root/hermes_shared/out/agy/<job>/`.
- Check the produced file (size, no external URLs, `node --check` on inline JS) and take a
  screenshot before reporting; agy's own summary is a self-report.

## 2) Gemini Notebook — NotebookLM CLI (host)

Wrapper `/root/hermes_shared/bin/nlm.sh` (venv `/root/.local/venvs/nlm/bin/notebooklm`, profile auth
is already valid; `nlm.sh auth check --test` shows `Notebooks: N`).

```bash
bash /root/hermes_shared/bin/nlm.sh create "<title>"            # uuid is in the output
bash /root/hermes_shared/bin/nlm.sh source add -n <id> --type youtube "<url>" --timeout 120
bash /root/hermes_shared/bin/nlm.sh source list -n <id>          # wait for status ready
bash /root/hermes_shared/bin/nlm.sh ask -n <id> --new --json "<question>"   # answer + references
bash /root/hermes_shared/bin/nlm.sh generate quiz -n <id> --quantity fewer --wait --json "<topic>"
```

- Run these from a small script on the host rather than a quoted one-liner when the text has Thai
  or quotes; write it to `/shared/bin/_x.py` and `ssh host python3 /root/hermes_shared/bin/_x.py`.
- `ask --json` returns `answer` (with `[1]`, `[2]` citations) plus a `references` array of cited_text.
- `artifact get <id>` returns only metadata (title/status), not the quiz text — say "generated
  (completed)" rather than quoting questions you did not read.
- Save the notebook id to a temp file so later calls in the same task can reuse it.

## 3) Gemini web anonymous — page/code generation (browser_exec)

`https://gemini.google.com/app` works signed-out for chat and code generation (no Skills/Connectors,
no Canvas panel, no Flow).

- Focus the input via JS on `rich-textarea`, then `cdp("Input.insertText", text=prompt)`.
- **Send button clicks often no-op.** If `click_at_xy` on the arrow does nothing, dispatch the whole
  sequence via JS on the button: `pointerdown, mousedown, pointerup, mouseup, click` with
  `{bubbles:true, cancelable:true, clientX, clientY, view:window}` — that is what actually sent
  Gemini's message and advanced Google's Next button.
- Wait for the reply by polling `document.body.innerText` for `Gemini said` / `</html>`, then read
  the code from `document.querySelector('pre').innerText` and strip zero-width chars
  (`\u200b-\u200d`, `\ufeff`). Write it to `/root/hermes_shared/out/<job>/index.html` from the
  browser_exec Python (it can write there even though Chrome cannot open `file://` on that path).
- Preview via `cdp("Page.navigate", url="data:text/html;base64," + b64)`; `file:///root/hermes_shared/...`
  answers ERR_FILE_NOT_FOUND in the harness browser.
- Screenshots land at `/tmp/hermes-bot-desktop/default/xdg/browser-harness/tmp/<id>/shot.png` in the
  harness env, which the sandbox terminal cannot see — copy to `/root/hermes_shared/out/<job>/preview.png`
  with a tiny script run on the host via ssh.
- Anonymous threads are NOT saved: navigating away drops the conversation — extract and store the
  code in the same call that saw it.
- CDP calls can time out (5 s) mid-navigation; `ensure_real_tab()` then re-query the URL instead of
  retrying the same call.

## 4) The sign-in wall (do not burn rounds on it)

Features that require a Google session (Skills, Connectors, Canvas panel, Google Flow, myaccount)
are not reachable from the harness browser:

- Google refuses sign-in inside the automation browser — after typing the email the flow lands on
  `/v3/signin/rejected` with visible text `Couldn't sign you in`.
- Cookie export from the user's own Chrome (Cookie-Editor JSON: `.google.com`, `gemini.google.com`,
  `myaccount.google.com`) injected with `Network.setCookie` makes `www.google.com` show the account
  name, but `accounts.google.com/ListAccounts?...` still returns an empty list and gemini/myaccount
  bounce to sign-in — the session is not accepted off the originating machine. Do not ask for more
  cookie files; the missing host-only `accounts.google.com` cookies (`LSID`, `ACCOUNT_CHOOSER`) do
  not change that. Confirmed with the full set (`.google.com` + `gemini.google.com` +
  `myaccount.google.com` + `accounts.google.com`: `LSID`, `ACCOUNT_CHOOSER`, `__Host-GAPS`,
  `__Host-1PLSID`, `SMSV`, `LSOLH`): ListAccounts then lists the account name, yet the chooser still
  marks it `Signed out` and clicking it lands on `/v3/signin/rejected` (`Couldn't sign you in`). A
  non-empty ListAccounts is not proof of a usable session — check the chooser/rejected URL.
- State the limit plainly and continue with agy + NotebookLM (both signed in and working).
- Clean up after any cookie test: delete the merged JSON from `/shared/tmp/`, then
  `cdp("Network.clearBrowserCookies")` and reset any `Network.setUserAgentOverride`.
- For the host's own Chrome profile (`/root/nlm-chrome`, NotebookLM auth) dump cookies with
  `/shared/tmp/dump_cookies.py` on the host (prints count + `has_SID`).

## Reporting

- Kamin wants verified output, not description: attach a screenshot (`MEDIA:/root/hermes_shared/out/.../preview.png`)
  and the absolute path of the file produced.
- Thai, short: what worked, what is blocked and why in one line, then the one decision he has to make.
