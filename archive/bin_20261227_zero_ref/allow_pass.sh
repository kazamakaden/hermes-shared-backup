#!/bin/bash
# allow_pass.sh — เปิด login ด้วย password (root) สำหรับ Kamin
# ใช้ใน Web Console/VNC ของ InterServer:  bash /root/hermes_shared/bin/allow_pass.sh
set -uo pipefail

TS=$(date +%Y%m%d-%H%M%S)
BK="/etc/ssh/backup-$TS"
mkdir -p "$BK"
cp -a /etc/ssh/sshd_config "$BK/" 2>/dev/null
[ -d /etc/ssh/sshd_config.d ] && cp -a /etc/ssh/sshd_config.d "$BK/" 2>/dev/null

echo "== backup: $BK"

# 1) พลิกทุก "no" ที่เกี่ยวข้องให้เป็น yes (ทั้งไฟล์หลักและ drop-in)
for f in /etc/ssh/sshd_config /etc/ssh/sshd_config.d/*.conf; do
  [ -f "$f" ] || continue
  sed -i -E 's/^[#[:space:]]*PasswordAuthentication[[:space:]]+no.*/PasswordAuthentication yes/I' "$f"
  sed -i -E 's/^[#[:space:]]*PermitRootLogin[[:space:]]+(prohibit-password|without-password|forced-commands-only|no).*/PermitRootLogin yes/I' "$f"
done

# 2) ถ้าไฟล์หลักไม่มีบรรทัดนี้เลย ให้ต่อท้าย
grep -qiE '^[[:space:]]*PasswordAuthentication' /etc/ssh/sshd_config || echo 'PasswordAuthentication yes' >> /etc/ssh/sshd_config
grep -qiE '^[[:space:]]*PermitRootLogin'      /etc/ssh/sshd_config || echo 'PermitRootLogin yes'      >> /etc/ssh/sshd_config

# 3) drop-in ที่ชื่อมาก่อน (เรียง a-z) เพื่อชนะค่าเดิมทุกไฟล์
mkdir -p /etc/ssh/sshd_config.d
printf 'PasswordAuthentication yes\nPermitRootLogin yes\nUsePAM yes\n' > /etc/ssh/sshd_config.d/00-allow-password.conf

# 4) ตรวจ syntax ก่อน reload — ไม่ผ่านให้คืนค่าเดิมทันที
if ! sshd -t; then
  echo "FAIL: sshd -t ไม่ผ่าน → คืนค่าเดิม"
  cp -a "$BK/sshd_config" /etc/ssh/sshd_config
  [ -d "$BK/sshd_config.d" ] && cp -a "$BK/sshd_config.d/." /etc/ssh/sshd_config.d/
  exit 1
fi

systemctl reload ssh 2>/dev/null || systemctl restart ssh 2>/dev/null || systemctl restart ssh.socket 2>/dev/null
sleep 1

echo "==== effective (sshd -T) ===="
sshd -T 2>/dev/null | grep -E '^(passwordauthentication|permitrootlogin|usepam) '
echo "==== root account ===="
passwd -S root
echo "==== port 22 ===="
ss -ltn 2>/dev/null | grep -E ':22\b' | head -3
echo "==== done ===="
