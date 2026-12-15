# Providers & Model Aliases

Set via `hermes model` (picker) or `hermes setup`. 35+ provider profiles ship as
plugins under `plugins/model-providers/`; user plugins of the same name override.
Full docs: https://hermes-agent.nousresearch.com/docs/integrations/providers

### Providers

| Provider | Auth | Key env var(s) |
|----------|------|----------------|
| openrouter | API key | `OPENROUTER_API_KEY` |
| anthropic | API key | `ANTHROPIC_API_KEY` (also `CLAUDE_CODE_OAUTH_TOKEN`) |
| nous | OAuth device code | `hermes auth add nous` (or `NOUS_API_KEY`) |
| openai-codex | OAuth | `hermes auth add openai-codex` |
| qwen-oauth | OAuth | `hermes auth add qwen-oauth` |
| minimax-oauth | OAuth | `hermes auth add minimax-oauth` |
| gemini | API key | `GOOGLE_API_KEY` or `GEMINI_API_KEY` |
| xai | API key | `XAI_API_KEY` (SuperGrok OAuth also supported) |
| deepseek | API key | `DEEPSEEK_API_KEY` |
| zai (GLM) | API key | `GLM_API_KEY` / `ZAI_API_KEY` |
| minimax / minimax-cn | API key | `MINIMAX_API_KEY` / `MINIMAX_CN_API_KEY` |
| kimi-coding / -cn | API key | `KIMI_API_KEY` / `KIMI_CN_API_KEY` |
| alibaba (+coding-plan) | API key | `DASHSCOPE_API_KEY` / `ALIBABA_CODING_PLAN_API_KEY` |
| xiaomi | API key | `XIAOMI_API_KEY` |
| huggingface | Token | `HF_TOKEN` |
| fireworks / novita / nvidia / deepinfra / gmi / arcee / stepfun / upstage / kilocode / ai-gateway / opencode-zen / opencode-go / ollama-cloud | API key | `<NAME>_API_KEY` |
| bedrock / vertex / azure-foundry | Cloud SDK / key | AWS SDK creds / Vertex ADC / `AZURE_FOUNDRY_API_KEY` |
| custom | Config | `model.base_url` + `model.api_key` in config.yaml |

GitHub Copilot (`copilot`, `copilot-acp`) is a labs plugin, not core: `hermes plugins install github-copilot`, then `hermes auth add copilot` (https://github.com/NousResearch/hermes-labs-plugins/tree/main/github-copilot).

Multiple credentials per provider pool and rotate automatically (`hermes auth`).
Fallback chain when the primary fails: `hermes fallback add|remove|list`.

### User-defined model aliases

Work with `/model <name>` in CLI and every gateway platform. Resolved by
`hermes_cli/model_switch.py::resolve_alias()`; user aliases are checked BEFORE
the built-in table, so a user `sonnet`/`grok` shadows the built-in.

```yaml
# Full form
model_aliases:
  fav:
    model: claude-sonnet-4.6
    provider: anthropic
  local-qwen:
    model: qwen3.5:397b
    provider: custom
    base_url: "https://ollama.com/v1"
  theta:
    model: theta-1
    provider: custom
    base_url: "https://theta.example.com/v1"
    key_env: THETA_API_KEY        # or: api_key: "${THETA_API_KEY}"

# Short form ("provider/model"), also via CLI:
#   hermes config set model.aliases.fav openrouter/anthropic/claude-sonnet-4.6
model:
  aliases:
    fav: openrouter/anthropic/claude-sonnet-4.6
```

`/model fav` — session-scoped; add `--global` to persist as default.

An alias with its own `base_url` authenticates with its own credential
(`api_key`, which also accepts a `"${VAR}"` reference, or `key_env`). With
neither set the key is resolved from the alias HOST, never carried over from
the provider that was active before the switch.

### Switching the model the running agent uses

`model.provider` / `model.default` live in the host's `~/.hermes/config.yaml`, and a live gateway keeps the
model it loaded at startup. From inside a sandbox the agent therefore cannot switch itself: hand over the
sequence, then verify behaviourally (a fresh session's first reply comes from the new model) instead of
reporting the config value as proof.

Order that works, and the failure each step prevents:

1. Create the provider block **before** naming its model. `hermes config set` writes scalars, not nested
   maps, so `hermes config set providers.groq.api …` may be refused or silently skipped. When it is, run
   `hermes model` and pick *Other compatible* (base URL + key env) — the picker also fetches the model list,
   so the id is copied rather than guessed. Never hand-edit `config.yaml` to build the block.
2. Then set `model.provider custom:<name>` and `model.default <exact id from that list>`.
3. `/model custom:<name>:<id>` is **session-scoped** (works on every gateway platform, including Discord);
   `--global` persists it. New sessions and the gateway default only change after a gateway restart, which
   must be run from an owner shell — the in-process guard refuses it from inside the gateway.

- **"was not found in this provider's model listing" = the provider block, not the model id.** The check
  resolves the id against `providers.<name>`'s `/v1/models`; with no block (or a gateway that has not
  restarted since the block was written) the listing is empty and every id fails. Fix the block first, then
  re-try the same `/model` string — an id that already works from a plain `curl` to the same endpoint is
  correct and needs no renaming.
- **The conversation itself bills the main model.** `PAID_DISABLED`, a dead-listed engine, or a cron running
  on free engines says nothing about the session's own turns: a long multi-tool conversation with a growing
  context is usually the largest line item of the day. When reporting spend, quote team-engine cost and
  session cost separately, and do not call the day "$0" while the agent is running on a paid model — say the
  number you can measure and label the part you cannot.

### Verifying a provider switch when the key lives on the host

"Switch the model" is two halves with different owners — the **config** (host `config.yaml`) and the **credential**
(host `.env`). A containerized session holds neither, so it can change neither; report the half you could not reach
instead of implying the switch is live.

- **Separate network from auth with one probe that uses a deliberately invalid key.**
  `curl -s -o /dev/null -w '%{http_code}\n' -m 12 'https://generativelanguage.googleapis.com/v1beta/models?key=test'`
  answering `400` with `API_KEY_INVALID` proves DNS/TLS/path to the provider are fine and only the credential is
  unproven; `000` or a timeout means the endpoint is blocked and no key would help. Never spend the real key on this
  probe, and never print it.
- **Prove the real key from where it lives, in the owner's shell.** Prefer the repo's own wrapper over a hand-written
  curl — its output *is* the probe (e.g. `python3 bin/gemini.py text "ตอบสั้นๆ ว่าพร้อมใช้งาน"` on the host). If the
  agent must run it, the owner copies the value into a path the sandbox mounts (`/shared/kb/<provider>.key`, mode 600)
  and the agent reads it per-command then deletes it — hand-off shape in `secret-handling`.
- **A quota error and a billing error are different answers, and only a real call tells them apart.** `429 /
  RESOURCE_EXHAUSTED` = free tier or spent quota (heals); a key that authenticates but answers nothing usable = plan or
  billing state. Say which one the error text actually named.
- **The fastest legitimate switch on a gateway platform is the built-in alias, typed by the user.** `/model gemini`
  (or `deepseek`, `grok`, …) is session-scoped and needs no restart; `--global` moves the default and only takes effect
  after the owner restarts the gateway. The agent cannot type slash commands — hand it over as one copyable line plus
  the one-line way back (`/model deepseek-flash`).
- **Which model deserves to be the agent's main model is a cost question, not a quota question.** Agent loops re-send
  the transcript every turn, so weigh output $/M and cache-hit $/M and ignore free-tier RPD (sized for single calls):
  numbers and the break-even method are in `deepseek-cost-audit`.

Built-in aliases (catalog-resolved against the active provider): `sonnet`,
`opus`, `haiku`, `claude`, `gpt5`, `gpt`, `codex`, `o3`, `o4`, `gemini`,
`deepseek`, `grok`, `llama`, `qwen`, `minimax`, `nemotron`, `kimi`, `glm`,
`step`, `mimo`, `trinity`.
