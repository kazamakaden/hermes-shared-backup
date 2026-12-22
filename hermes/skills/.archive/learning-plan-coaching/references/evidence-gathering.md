# Evidence gathering for skill assessment

Collect all of it before forming a verdict. Every claim in the assessment should trace to one of these.

## 1. Their project, and who wrote it

```bash
cd /workspace && git log --oneline -15
find . -maxdepth 3 -type f -not -path './.git/*' -not -path '*/node_modules/*' | head -40
find src -name '*.js' | xargs wc -l | tail -1     # size of the codebase
npm test 2>&1 | tail -20                          # does the drill ground actually work
```

Read commit messages and authorship: AI-generated work shows up as a handful of large "feat(api): ..." commits. If the user authored nothing small and iterative ("fix typo", "fix bug in X"), they have not been editing code themselves.

## 2. Their operating environment (what they actually run)

Host config lives outside the sandbox — read it over ssh (see `host-hermes-bridge`):

```bash
ssh root@172.17.0.1 'grep -nE "provider|model|tier|plan" /root/.hermes/config.yaml | head -20'
ssh root@172.17.0.1 'grep -o "^[A-Z_]*=" /root/.hermes/.env'   # which providers they hold keys for
```

Self-hosted agent on a VPS, Docker, ssh, own API key = operational skill (rung 4). A managed subscription with no server = lower rung.

## 3. Spending / plan facts

```bash
ssh root@172.17.0.1 'KEY=$(grep "^DEEPSEEK_API_KEY=" /root/.hermes/.env | cut -d= -f2-); \
  curl -s https://api.deepseek.com/user/balance -H "Authorization: Bearer $KEY"'
```

Use it to answer "what tier am I on" factually (pay-as-you-go vs subscription). Report the number once, neutrally; this user does not want nudging about low balance.

## 4. Their own words about themselves

Session history holds titles and prompts — including coursework channel names and question phrasing:

```bash
ssh root@172.17.0.1 'python3 - <<"EOF"
import json
d=json.load(open("/root/.hermes/sessions/sessions.json"))
for k,v in d.items():
    print(k, (v.get("display_name") or "")[:70])
EOF'
```

Basic exam/homework questions in a coursework channel = student level in theory; that is evidence, not an insult — pair it with what they do operationally.

## 5. What they delegate vs do themselves

Look for order/prompt files they hand to coding agents (e.g. `hermes_shared/prompts/*ORDER.md`), run logs, and verification artifacts. Writing precise orders and demanding proof is orchestrator behavior; it does not substitute for reading the resulting code.
