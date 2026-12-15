# Security & Privacy Toggles

Common "why is Hermes doing X to my output / tool calls / commands?" toggles — and the exact commands to change them. Most of these need a fresh session (`/reset` in chat, or start a new `hermes` invocation) because they're read once at startup.

### Secret redaction in tool output

Secret redaction is **on by default** — tool output (terminal stdout, `read_file`, web content, subagent summaries, etc.) is scanned for strings that look like API keys, tokens, and secrets before it enters the conversation context and logs. Leave it enabled for normal use:

```bash
hermes config set security.redact_secrets true       # keep enabled globally
```

**Restart required.** `security.redact_secrets` is snapshotted at import time — toggling it mid-session (e.g. via `export HERMES_REDACT_SECRETS=false` from a tool call) will NOT take effect for the running process. Tell the user to change it in config from a terminal, then start a new session. This is deliberate — it prevents an LLM from flipping the toggle on itself mid-task.

Disable only when you deliberately need raw credential-like strings for debugging or redactor development:
```bash
hermes config set security.redact_secrets false
```

### PII redaction in gateway messages

Separate from secret redaction. When enabled, the gateway hashes user IDs and strips phone numbers from the session context before it reaches the model:

```bash
hermes config set privacy.redact_pii true    # enable
hermes config set privacy.redact_pii false   # disable (default)
```

### Command approval prompts

By default (`approvals.mode: smart`), Hermes asks an auxiliary LLM to assess shell commands flagged as destructive (`rm -rf`, `git reset --hard`, etc.). The modes are:

- `smart` — auto-approve a low-risk command once, deny high-risk commands, and prompt when uncertain (default)
- `manual` — always prompt
- `off` — skip all approval prompts (equivalent to `--yolo`)

```bash
hermes config set approvals.mode smart       # recommended middle ground
hermes config set approvals.mode off         # bypass everything (not recommended)
```

Per-invocation bypass without changing config:
- `hermes --yolo …`
- `export HERMES_YOLO_MODE=1`

Note: YOLO / `approvals.mode: off` does NOT turn off secret redaction. They are independent.

**Unattended / non-interactive runs.** `smart` is already the default and it *prompts when uncertain*, so telling a user to "set `approvals.mode: smart`" to stop a background call hanging is a no-op that changes nothing. Check the current value first (`hermes config get approvals.mode`) and report it before claiming a fix. For a genuinely non-blocking run (cron, `chat -q` from another harness, a background subprocess) use the invocation-scoped bypass — `hermes --yolo chat -q …` or `HERMES_YOLO_MODE=1` — rather than flipping global `approvals.mode` to `off`, which leaks into the user's interactive sessions.

### YOLO that does not break: `off` + a pre_tool_call deny-list plugin

`approvals.mode: off` removes the last human gate before an irreversible command. Do not enable it alone — pair it
with a guard plugin, and enable the two together so no window exists where prompts are gone and nothing else checks.

**Plugin shape** (`~/.hermes/plugins/<name>/`):

```yaml
# plugin.yaml
name: yolo-guard
version: "1.0.0"
description: "Deny-list guard for no-approval mode."
provides_hooks:
  - pre_tool_call
capabilities:          # required — without a grant the hook loads and is never consulted
  - tools.override
```

**Granting `tools.override` (the step that decides whether the guard works at all).** Declaring it is half of it; the
user has to have granted it. Both halves, or the hook is dead even though `hermes plugins list` says `enabled`:

```bash
hermes plugins capabilities yolo-guard      # must print: tools.override: granted
grep -A3 '^plugins:' ~/.hermes/config.yaml  # must show entries.yolo-guard.granted_capabilities
```

If it prints nothing granted, add to `config.yaml` (backup first) and restart:

```yaml
plugins:
  enabled: [yolo-guard]
  entries:
    yolo-guard:
      granted_capabilities: [tools.override]
      allow_tool_override: true     # legacy gate some enforcement sites still read
```

Verify capability state through the CLI, **never** by importing `hermes_cli.config` in your own interpreter: outside the
gateway process the import fails on a missing `ruamel` and `plugin_capability_granted()` then fails *closed* and returns
`False` even when the grant is correct. A `False` from that path is a broken probe, not evidence.

```python
# __init__.py
def _on_pre_tool_call(tool_name="", args=None, **_):
    # inspect args["command"] for terminal, args["path"] for write_file/patch
    return {"action": "block", "message": "why this was refused"}   # None = let it through

def register(ctx):
    ctx.register_hook("pre_tool_call", _on_pre_tool_call)
```

Enable it in `config.yaml` under `plugins:` → `enabled: [yolo-guard]` (plugins are opt-in; an absent/empty list
enables nothing). Keep the rules in a sibling `rules.json` so tuning never touches Python; read it lazily and cache.

**Quote the mode value.** `approvals.mode: off` with no quotes is a YAML *boolean* — the file parses, `mode` becomes
`False`, and the setting is invalid. Write `approvals.mode: "off"` and confirm with `hermes config get approvals.mode`
(it must print the string `off`, not `False`). Back up `config.yaml` with a timestamp before the edit and re-parse the
whole file after; quote a `yaml.safe_load` result as the proof.

**A saved "Always allow" bypasses the guard entirely — the guard only works in `off`.** With `approvals.mode: smart|manual`,
a command Hermes itself classifies as destructive is resolved by the approval layer and the tool call proceeds with
`skip_pre_tool_call_hook` set: your plugin never sees it. The result is a false negative exactly on the commands that
matter (`rm -rf`, flagged deletes), while harmless-looking ones your guard does inspect get blocked. So: test with
`approvals.mode: "off"`, and when a must-BLOCK case passes, check the mode and `command_allowlist` before touching the
plugin. `logs/agent.log` distinguishes the two failure modes — `capability_check … decision=deny … not granted` (grant
missing) versus no hook line at all (approval path short-circuited).

**The guard hot-loads; its grant and the running config do not.** A gateway keeps the config it loaded at startup, so a
plugin may sit half-wired. Never announce "guard active" from the install: trigger one must-BLOCK command, quote the
block message, and only then report it as live.

**A restart command returns before the plugin is loaded — a pass inside that window is a false negative.**
`hermes gateway restart` prints "restarted" while the new process is still booting; tool calls issued in the following
minute can run before the hook registers, so a must-BLOCK command sails through and looks like a broken rule. Before
trusting any pass, check the latest hook line's timestamp in `~/.hermes/logs/agent.log` (`capability_check …
tools.override decision=allow`) and re-run the case once it post-dates the restart. Diagnose in this order when a
BLOCK case passes: hook log timestamp → approvals mode → allow-list ordering → pattern text.

**It scans the raw tool-argument text, heredocs included.** A test script that merely *quotes* `rm -rf /root` inside a
`python3 - <<'PY'` body is itself blocked. Compose dangerous literals by concatenation (`"rm -" + "rf " + path`) when
writing a self-test. The flip side is the real hole: a script written to disk and executed later is seen only as
`python3 script.py`, so the guard cannot inspect its contents — read generated scripts before running them.

**Do not block the transport the agent needs.** A blanket `ssh` deny rule removes the agent's own host access, and the
escape hatch (`YOLO_GUARD_OFF=1` in the gateway process environment) is exactly what a locked-out agent cannot set.
Block the destructive *payload* instead: match `ssh` only when the remote command carries `rm -rf`, `dd of=`, `mkfs`,
`systemctl stop`, `crontab -e|-r`, `chmod 777`, or a redirect into `/etc`/`/root`, and leave read/run calls alone.

**Cache the rules by mtime, not once.** A module-level `_rules()` cache that loads `rules.json` a single time means
every later rule edit silently does nothing until the gateway restarts — and you will read that as "the rule is wrong".
Re-stat the file on each call and reload when `st_mtime` changed; then rule tuning needs no restart. Equally, a merge
script that adds new rule ids but *skips ids already present* keeps the old broken pattern: upsert by id (replace
`pattern`/`why`) and log `~id` so a no-op is visible.

**Order matters: a reserved allow-list evaluated first cancels every deny rule behind it.** With a `_rules()` shape that
checks `allow_even_if_matched` before `terminal_deny`, a single `/tmp` allow pattern made `ssh host "rm -rf /tmp/x"`
pass even with the transport rule installed — the allow tier matched the remote command's text and returned early. When
a must-BLOCK case passes while the rule tests clean in isolation, read the check order before editing patterns. Fix by
giving hard-denies (transport, credentials, config writes) their own tier evaluated *before* the allow list, or by
scoping each allow pattern so it cannot match a remote/compound command — and keep the pair as the regression test:
remote destructive → BLOCK, identical local `/tmp` delete → ALLOW.

**Regex pitfalls that make a deny rule silently useless.** `[^|;]*` is the classic: interpreter one-liners contain `;`
(`python3 -c "import os; os.remove(...)"`), so the rule truncates before the dangerous token — use `.*`. For `mv`/`cp`
write two rules (source-protected, dest-protected): one pattern demanding a separator-then-path never matches when the
protected path is the first argument. And a bypass list from a cheap model is a good starting point, not a test: every
rule needs a real BLOCK/ALLOW case before you claim the hole is closed.

**Deletion classes a hand-written list misses by default.** Each of these wipes a directory without the word `rm`, so a
rule set built from `rm`/`find -delete` alone passes them: `rsync -a --delete <empty>/ <target>/`, `find <target> -exec
shred -u {} \;`, and the interpreter family beyond `os.remove` — `shutil.rmtree`, Ruby `FileUtils.rm_rf`, Perl
`remove_tree`. Match the interpreter rule in both orders (`interp … token … path` and `path … interp … token`): a
single-order pattern is defeated by `python3 -c "import shutil; shutil.rmtree('/protected')"`, where the token follows
the import rather than the path.

**Prove it with a paired case set, not one example.** At minimum: protected-path delete → BLOCK · credential/config
write → BLOCK · disk/system command → BLOCK · compound `echo x; <dangerous>` → BLOCK · `/tmp` delete → ALLOW ·
plain script run → ALLOW. Run the plugin's hook function directly (`importlib` load + call with sample args) before the
restart, then re-run the same cases as real tool calls afterwards and quote the block strings.

Rollback: `hermes config set approvals.mode manual`, drop the plugin name from `plugins.enabled`, or restore the config
backup. Say the restart step plainly — the agent cannot restart the gateway it runs inside.

### "Reset permissions" / "make Hermes ask again"

The user usually means: wipe the accumulated "Always allow" state — NOT yolo
mode, and NOT a per-edit diff prompt (which doesn't exist; file writes never
go through the approval prompt, only shell commands do). Two stores hold it:

1. Shell-command allowlist: `hermes config set command_allowlist '[]'`
2. Shell-hook consent (only if present): `rm -f ~/.hermes/shell-hooks-allowlist.json`

Then sanity-check `hermes config get approvals.mode` (should not be `off`)
and confirm `--yolo` isn't baked into their launch alias or systemd unit.

### Shell hooks allowlist

Some shell-hook integrations require explicit allowlisting before they fire. Managed via `~/.hermes/shell-hooks-allowlist.json` — prompted interactively the first time a hook wants to run.

### Disabling the web/browser/image-gen tools

To keep the model away from network or media tools entirely, open `hermes tools` and toggle per-platform. Takes effect on next session (`/reset`). See `references/configuration.md` for the toolset list.

