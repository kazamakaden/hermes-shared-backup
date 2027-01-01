#!/usr/bin/env python3
"""Install/refresh the activity check-in service on the host:
- systemd unit hermes-checkin.service (python3 /root/hermes_shared/checkin/server.py 8801)
- nginx location /checkin/ -> 127.0.0.1:8801 (idempotent)
- enable + daemon-reload + nginx reload
"""
import subprocess
import pathlib

UNIT = pathlib.Path("/etc/systemd/system/hermes-checkin.service")
UNIT_TEXT = """[Unit]
Description=Hermes activity QR check-in web app
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 /root/hermes_shared/checkin/server.py 8801
Restart=always
RestartSec=3
WorkingDirectory=/root/hermes_shared/checkin

[Install]
WantedBy=multi-user.target
"""
NGINX = pathlib.Path("/etc/nginx/sites-available/00-hermes-line-preview.conf")
LOCATION = """
    location /checkin/ {
        proxy_pass http://127.0.0.1:8801/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
"""


def run(cmd, check=True):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print("$", cmd, "->", p.returncode, (p.stdout + p.stderr).strip()[:300])
    if check and p.returncode != 0:
        raise SystemExit(1)
    return p


def main():
    UNIT.write_text(UNIT_TEXT)
    conf = NGINX.read_text()
    if "location /checkin/" not in conf:
        assert "location / {" in conf
        conf = conf.replace("    location / {", LOCATION + "\n    location / {", 1)
        NGINX.write_text(conf)
        print("nginx: inserted /checkin/ location")
    else:
        print("nginx: /checkin/ already present")
    run("systemctl daemon-reload")
    run("systemctl enable --now hermes-checkin")
    run("systemctl restart hermes-checkin")
    run("nginx -t")
    run("systemctl reload nginx")
    run("systemctl is-active hermes-checkin")
    run("curl -s -m 5 http://127.0.0.1:8801/api/time")


if __name__ == "__main__":
    main()
