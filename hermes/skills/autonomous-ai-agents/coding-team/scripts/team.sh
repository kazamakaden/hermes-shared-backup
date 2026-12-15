#!/usr/bin/env bash
# Fan-out one message to every bot holding TEAM_ROLE: one single-mention message per bot.
# Why not one message with all mentions: each bot's gateway wakes on its OWN id only, and a
# multi-mention message wakes nobody. Why the Agent Ka token: a bot ignores its own messages.
# Ship to /root/hermes_shared/out/team.sh and run on the host: bash team.sh "<message>"
set -uo pipefail
ROLE="${TEAM_ROLE:-1571916872285290607}"
GUILD="${TEAM_GUILD:-1470423367868747837}"
CH="${TEAM_CHANNEL:-1571785879230611458}"
SELF="${TEAM_SELF:-1570299806666981558}"   # Agent Ka bot id — never mention itself

MSG="${*:-ทีมตอบรับหน่อย}"
MY=$(sed -n 's/^DISCORD_BOT_TOKEN=//p' /root/.hermes/.env | head -1 | tr -d '"' | tr -d '\r')
[ -z "$MY" ] && { echo "no Agent Ka token in /root/.hermes/.env"; exit 1; }

curl -s -H "Authorization: Bot $MY" "https://discord.com/api/v10/guilds/$GUILD/members?limit=200" -o /tmp/team_mem.json
IDS=$(python3 - "$ROLE" "$SELF" <<'PY'
import json, sys
role, self_id = sys.argv[1], sys.argv[2]
for m in json.load(open('/tmp/team_mem.json')):
    u = m.get('user', {})
    if role in m.get('roles', []) and u.get('bot') and u.get('id') != self_id:
        print(u['id'])
PY
)
[ -z "$IDS" ] && { echo "no bot members in role $ROLE"; exit 1; }

for uid in $IDS; do
  python3 - "$uid" "$MSG" > /tmp/team_p.json <<'PY'
import json, sys
uid, msg = sys.argv[1], sys.argv[2]
print(json.dumps({"content": (f"<@{uid}> {msg}")[:1900],
                  "allowed_mentions": {"users": [uid]}}, ensure_ascii=False))
PY
  curl -s -X POST "https://discord.com/api/v10/channels/$CH/messages" \
    -H "Authorization: Bot $MY" -H "Content-Type: application/json" \
    -d @/tmp/team_p.json -o /tmp/team_s.json
  python3 -c "import json;d=json.load(open('/tmp/team_s.json'));print('$uid ->', d.get('id') or d.get('message'))"
done
