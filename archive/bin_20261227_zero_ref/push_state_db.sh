#!/usr/bin/env bash
# push_state_db.sh — snapshot state.db (sqlite backup API) -> gzip -> push to orphan branch state-db
set -u
export GIT_SSH_COMMAND="ssh -i /root/.ssh/id_ed25519_github -o IdentitiesOnly=yes"
TMP=/tmp/statepush
rm -rf "$TMP"; mkdir -p "$TMP"
python3 - <<'PY'
import sqlite3
src = sqlite3.connect("/root/.hermes/state.db")
dst = sqlite3.connect("/tmp/statepush/state.db")
src.backup(dst)
dst.close(); src.close()
print("snapshot ok")
PY
gzip -1 -c "$TMP/state.db" > "$TMP/state.db.gz"
ls -la "$TMP/state.db.gz" | awk '{print "gz bytes:", $5}'
cd "$TMP" || exit 1
git init -q -b state-db
git config user.name kazamakaden
git config user.email 69319010015@users.noreply.github.com
printf 'state.db.gz\n' > .gitignore
git add .gitignore
git commit -q -m "state-db backup pointer"
git add -f state.db.gz
git commit -q -m "backup: state.db snapshot $(date +%F) (gzip)"
git remote add origin git@github.com:kazamakaden/hermes-shared-backup.git
git push origin state-db 2>&1 | tail -6
git rev-parse HEAD
