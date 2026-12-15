# SSH Access & Server Audit

## 1. Characterize the host from outside (no credentials needed)

```bash
# reverse DNS
getent hosts <IP>

# who owns the block (ARIN RDAP, works for any IP)
curl -s https://rdap.arin.net/registry/ip/<IP> | python3 -c \
  'import sys,json;d=json.load(sys.stdin);print(d.get("name"),d.get("startAddress"),d.get("endAddress"),[e.get("vcardArray",[None,[]])[1][1][3] for e in d.get("entities",[]) if e.get("vcardArray")][:3])'

# SSH banner -> OpenSSH + distro build
python3 - <<'EOF'
import socket
s=socket.socket(); s.settimeout(8)
s.connect(("<IP>",22)); print(s.recv(256).decode(errors="replace").strip())
EOF
```

Banner tells you the OS before you log in: `SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13.20`
means Ubuntu 24.04 LTS. `Permission denied (publickey,password)` on a bare probe
means the daemon is up, key auth is on, and password auth is also enabled — a
finding in itself.

Port probe without nmap:

```python
import socket
def probe(ip,p):
    s=socket.socket(); s.settimeout(5)
    try: s.connect((ip,p)); s.close(); return "OPEN"
    except Exception as e: return f"blocked ({type(e).__name__})"
```

## 2. Onboard your key

You run in a sandbox, so the key the user must trust is the sandbox's:

```bash
cat ~/.ssh/id_ed25519.pub     # ssh-ed25519 AAA... hermes-sandbox
```

Give the user this block to run **on the server**:

```bash
mkdir -p ~/.ssh && chmod 700 ~/.ssh
echo '<pubkey>' >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

Then test with a non-interactive probe so failures are instant:

```bash
ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 root@<IP> 'echo LOGIN_OK; whoami'
```

If it fails with `Permission denied (publickey)`, do not retry variations — ask for
the key to be re-appended (usual cause: CRLF from a Windows editor, wrong user, or
`~` expanding to a different home).

## 3. Audit batch A — identity, OS, network

```bash
ssh -o BatchMode=yes root@<IP> '
echo "=== WHOAMI/HOST ==="; whoami; hostname; hostnamectl 2>/dev/null | sed -n "1,8p"
echo; echo "=== OS ==="; . /etc/os-release; echo "$PRETTY_NAME (kernel $(uname -r))"
echo; echo "=== UPTIME ==="; uptime
echo; echo "=== ADDRS ==="; ip -brief addr show | grep -v "^lo"
echo; echo "=== ROUTE ==="; ip route | head -3'
```

## 4. Audit batch B — users, keys, effective sshd config

```bash
ssh -o BatchMode=yes root@<IP> '
echo "=== LOGIN USERS ==="
getent passwd | awk -F: "(\$3==0 || (\$3>=1000 && \$3<65534)) && \$7 !~ /nologin|false/ {print \$1\"  uid=\"\$3\"  shell=\"\$7}"
echo; echo "=== ROOT PW STATUS ==="; passwd -S root
echo; echo "=== AUTHORIZED KEYS ==="
for f in /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys; do [ -f "$f" ] && echo "--- $f" && ssh-keygen -lf "$f"; done
echo; echo "=== EFFECTIVE SSHD ==="
sshd -T | grep -Ei "^(port|listenaddress|permitrootlogin|passwordauthentication|pubkeyauthentication|kbdinteractiveauthentication|maxauthtries|x11forwarding)"
echo; echo "=== DROP-INS ==="; ls -1 /etc/ssh/sshd_config.d/ 2>/dev/null
echo; echo "=== WHO ==="; who'
```

`sshd -T` is the truth: it shows the merged result of `sshd_config` plus every
drop-in, so you never have to reason about precedence by hand.

## 5. Audit batch C — exposure, resources, attacks

```bash
ssh -o BatchMode=yes root@<IP> '
echo "=== PUBLIC LISTENERS ==="; ss -tlnp | awk "NR==1 || \$4 !~ /^(127\.|\[::1\]|172\.1[7-9]\.)/"
echo; echo "=== DISK ==="; df -h / | tail -1
echo; echo "=== MEM/CPU ==="; free -h | head -2; nproc
echo; echo "=== DOCKER ==="; docker ps --format "{{.Names}} | {{.Image}} | {{.Status}} | {{.Ports}}" 2>/dev/null || echo none
echo; echo "=== FAILED SSH 24h ==="; journalctl -u ssh --since "24 hours ago" -o cat | grep -c "Failed password" || true
echo "=== TOP ATTACKERS ==="; journalctl -u ssh --since "24 hours ago" -o cat | grep "Failed password" | grep -oE "from [0-9.]+" | awk "{print \$2}" | sort | uniq -c | sort -rn | head -8
echo; echo "=== FIREWALL ==="; ufw status 2>/dev/null | head -6 || echo "ufw not installed"'
```

## 6. Connect commands to hand the user

- **macOS / Linux** (nothing to install): `ssh root@<IP>` — `yes` on first fingerprint.
- **Windows 10/11** (OpenSSH built in): same command in PowerShell; if absent,
  Settings → Apps → Optional features → add **OpenSSH Client**. PuTTY: host, port 22, SSH.
- **Key setup on any OS**: `ssh-keygen -t ed25519` then `ssh-copy-id root@<IP>`
  (Windows: paste the `.pub` into `authorized_keys` over an existing session).
- **Portainer / admin UI behind loopback**:
  `ssh -L 9000:127.0.0.1:9000 root@<IP>` then browse `http://localhost:9000`.
  PuTTY: Connection → SSH → Tunnels → Source `9000`, Destination `127.0.0.1:9000`.
