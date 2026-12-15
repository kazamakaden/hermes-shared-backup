# Hardening: sshd, ufw, fail2ban, loopback-only services

Order matters: keys → ufw → fail2ban → sshd. Each step is verified before the next.

## 1. `authorized_keys` cleanup (dedupe + strip CRLF)

```bash
cp -a /root/.ssh/authorized_keys /root/.ssh/authorized_keys.bak.$(date +%Y%m%d-%H%M%S)
python3 - <<'EOF'
p="/root/.ssh/authorized_keys"
seen=[]
for line in open(p,"r",newline="").read().splitlines():
    line=line.replace("\r","").strip()
    if not line or line.startswith("#"): continue
    parts=line.split()
    if len(parts)<2: continue
    blob=" ".join(parts[:2])          # keytype + key material = identity
    if blob in [s[0] for s in seen]: continue
    seen.append((blob,line))
open(p,"w").write("\n".join(s[1] for s in seen)+"\n")
print("kept",len(seen),"unique key(s)")
EOF
chmod 600 /root/.ssh/authorized_keys
ssh-keygen -lf /root/.ssh/authorized_keys          # every expected key must parse
python3 -c 'print("CR bytes:",open("/root/.ssh/authorized_keys","rb").read().count(b"\x0d"))'
```

Dedupe on key material, not on the comment — the same key appended twice with
different comments is still one key. Always keep the agent's own key in the result
and re-verify login before moving on.

## 1b. Extra `AuthorizedKeysFile` paths

```bash
sshd -T | grep -i authorizedkeysfile     # default on Debian/Ubuntu: .ssh/authorized_keys .ssh/authorized_keys2
for f in /root/.ssh/authorized_keys /root/.ssh/authorized_keys2 /home/*/.ssh/authorized_keys2; do
  [ -f "$f" ] && echo "--- $f" && ssh-keygen -lf "$f"
done
```

Every key in every listed file can log in as root. A 4096-bit RSA labelled after
the provider's own host (`root@<provider-box>`) is vendor support access: report it
as a finding with the fingerprint, then offer the reversible fix — add
`AuthorizedKeysFile .ssh/authorized_keys` to the hardening drop-in so the legacy
file is ignored but preserved — or a backup-then-delete. Counting only
`authorized_keys` understates root access and is the audit's easiest miss.

## 2. ufw (Docker-safe)

```bash
grep -q '^DEFAULT_FORWARD_POLICY="ACCEPT"' /etc/default/ufw || \
  sed -i 's/^DEFAULT_FORWARD_POLICY=.*/DEFAULT_FORWARD_POLICY="ACCEPT"/' /etc/default/ufw

ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp comment "ssh"
ufw --force enable
ufw status verbose
```

`DEFAULT_FORWARD_POLICY="ACCEPT"` first: with the default DROP, Docker's container
networking breaks and you can lose the very container you are working from.

State truths that look wrong:

- `systemctl is-active ufw` → `inactive (dead)` is **normal** (oneshot loader).
- Real check: `ufw status` says `Status: active`, `iptables -L INPUT -n` shows policy `DROP`.
- `systemctl is-enabled ufw` should say `enabled` so rules return after reboot.

## 3. fail2ban with the ufw action

```bash
apt-get update -qq && apt-get install -y -qq fail2ban ufw
cat > /etc/fail2ban/jail.local <<'EOF'
[DEFAULT]
bantime  = 1h
findtime = 10m
maxretry = 5
banaction = ufw
backend  = systemd

[sshd]
enabled = true
port    = 22
maxretry = 3
bantime  = 24h
EOF
systemctl enable --now fail2ban
fail2ban-client status sshd
ufw status | grep -i fail2ban     # ban shows up as a REJECT rule
```

- `backend = systemd` is required on modern Ubuntu (no `/var/log/auth.log`).
- `banaction = ufw` keeps one source of truth; the plain iptables action fights
  ufw's rule ordering.
- Enable ufw **before** this, or the action fails silently and nothing is blocked.
- After any fail2ban restart, re-read `fail2ban-client status sshd`: the
  `Currently banned` list can come back empty even though `Total banned` persists.

## 4. Key-only SSH (do this last)

```bash
cat > /etc/ssh/sshd_config.d/99-hardening.conf <<'EOF'
# key-only root login
PermitRootLogin prohibit-password
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitEmptyPasswords no
MaxAuthTries 3
X11Forwarding no
ClientAliveInterval 30
ClientAliveCountMax 10
EOF
sshd -t && echo CONFIG OK                       # abort here if this fails
sshd -T | grep -Ei '^(port|permitrootlogin|passwordauthentication|maxauthtries)'
systemctl reload ssh
```

Why a drop-in: `Include /etc/ssh/sshd_config.d/*.conf` is the first directive in
`sshd_config`, and OpenSSH honours the **first** value it sees — so the drop-in wins
over `PasswordAuthentication yes` further down the main file, and over cloud-init
files. `sshd -T` proves which value won.

## 5. Verification suite

```bash
# key login still works (new connection)
ssh -o BatchMode=yes root@<IP> 'echo OK_KEY_LOGIN'

# password auth must now be refused
ssh -o PubkeyAuthentication=no -o PreferredAuthentications=password -o NumberOfPasswordPrompts=1 root@<IP> true
#   expect: Permission denied (publickey).   <- only publickey offered

# which methods the daemon advertises at all
ssh -o PreferredAuthentications=none root@<IP> true
```

External port probe from your own side is the only proof the firewall works:

```python
for p in (22, 9000, 9443, 3306, 8080): print(p, probe(IP, p))
```

## 6. Loopback-only admin UI (replaces "allow port 9000")

Docker publishes ports through its own iptables chain, so a ufw rule does not
protect them. Move the binding to loopback and tunnel instead:

```bash
docker rename portainer portainer_public_old
docker stop portainer_public_old
docker run -d --name portainer --restart=always \
  -p 127.0.0.1:9000:9000 -p 127.0.0.1:9443:9443 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v portainer_data:/data \
  portainer/portainer-ce:lts
sleep 8; docker ps --format '{{.Names}} | {{.Status}} | {{.Ports}}'
# prove the data survived, then remove the old container
docker rm -f portainer_public_old
ufw delete allow 9000/tcp; ufw status      # confirm both v4 and v6 rules gone
```

Data-intact proofs, in order of cheapness:

- same named volume mounted (`docker inspect` → `Mounts`).
- `GET /api/system/status` through the tunnel returns the same `InstanceID`.
- container `Up`, then `docker rm -f` the renamed old one.

Tunnel test (use a free local port if the app port is taken locally):

```bash
ssh -N -f -L 19000:127.0.0.1:9000 root@<IP>
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:19000/
curl -s http://127.0.0.1:19000/api/system/status
pkill -f '19000:127.0.0.1:9000'
```

## 7. Package updates on a container host

`containerd.io` / `docker-*` upgrades are safe for running containers but do churn
the stack — recreate containers first, upgrade second, then verify:

```bash
export DEBIAN_FRONTEND=noninteractive
apt-get -y -o Dpkg::Options::="--force-confold" upgrade
apt-get -s upgrade | grep -c '^Inst'        # 0 = clean
docker ps; systemctl is-active docker containerd fail2ban ssh
```

## 8. Recovering a locked admin console (Portainer)

Identify before touching anything: the `#!/auth` fragment the user pastes is the
SPA's own login route, not a second service; `<title>Portainer</title>` plus
`/api/system/status` name the app, `/api/endpoints` → `401` proves auth is on, and
`GET /api/users/admin/check` → `204` means the admin account already exists (so it
is the sign-in form, not first-run setup).

Reset the admin password without losing environments or stacks:

```bash
cp -a /var/lib/docker/volumes/portainer_data/_data/portainer.db /root/portainer.db.bak.$(date +%Y%m%d-%H%M%S)
docker stop portainer
docker run --rm -v portainer_data:/data portainer/helper-reset-password | tee /root/portainer-reset.log
docker start portainer
```

- The image is distroless: `docker exec portainer ls` fails with `executable file
  not found in $PATH`. Inspect the data dir from the host path
  `/var/lib/docker/volumes/portainer_data/_data` instead; `file portainer.db`
  showing a bbolt header (8 leading zero bytes) is the format the helper handles.
- The printed password is full of shell metacharacters (`$ ! [ < % ~`), so never
  echo it back into a shell to test it. POST JSON from Python
  (`{"Username":"admin","Password":...}`) and require `200` + a `jwt`, then
  `GET /api/endpoints` with `Authorization: Bearer <jwt>`; unchanged `InstanceID`
  from `/api/system/status` is the data-intact proof.
- Hand the password over and tell the user to change it in **My account → Change
  password** — a random reset password is not meant to be kept.
