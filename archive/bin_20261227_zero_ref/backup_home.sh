#!/usr/bin/env bash
# backup_home.sh — stage ~/.hermes (skills, sessions, config, cron, memories) + ~/.dsh
# into /root/hermes_shared/hermes/ for GitHub backup. NO secrets.
set -u
B=/root/hermes_shared/hermes
rm -rf "$B"
mkdir -p "$B"/{skills,sessions,cron,memories,dsh}
cp -a /root/.hermes/skills/. "$B/skills/" 2>/dev/null
cp -a /root/.hermes/sessions/. "$B/sessions/" 2>/dev/null
cp -a /root/.hermes/config.yaml "$B/config.yaml" 2>/dev/null
cp -a /root/.hermes/cron/. "$B/cron/" 2>/dev/null
cp -a /root/.hermes/memories/. "$B/memories/" 2>/dev/null
cp -a /root/.dsh/. "$B/dsh/" 2>/dev/null
# strip obvious secret-bearing files from the staged copy
find "$B" -type f \( -name ".env" -o -name "*.key" -o -name "*cookie*" -o -name "storage_state*" -o -name "*.pem" -o -name "google_token.json" -o -name ".credentials.yaml" -o -name "secrets.json" -o -name "request_dump_*" \) -delete 2>/dev/null
rm -rf "$B/dsh/storages/session_projcache" 2>/dev/null
echo "== pattern hits after clean =="
grep -rhoE "(AIza[0-9A-Za-z_-]{20,}|CF_API_TOKEN=|DEEPSEEK_API_KEY=|BRAVE_API_KEY=|BEGIN [A-Z ]*PRIVATE KEY)" "$B" 2>/dev/null | sort | uniq -c | head -8
echo "size: $(du -sh $B | cut -f1)"
echo "--- secret scan (files matching key patterns) ---"
grep -rIlE "(sk-[A-Za-z0-9]{16,}|gsk_[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_-]{20,}|CF_API_TOKEN=|DEEPSEEK_API_KEY=|BRAVE_API_KEY=|BEGIN [A-Z ]*PRIVATE KEY)" "$B" 2>/dev/null | head -20
echo "scan_done"
