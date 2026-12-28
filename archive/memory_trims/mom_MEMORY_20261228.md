Terminal backend is docker container hermes-51af2e25 (hostname 15ecb70c22bd, IP 172.17.0.3) on the VPS vps3823894 (public 162.35.23.55). The docker gateway 172.17.0.1 is that host; its sshd on port 22 accepts root key auth, and the container key pair at /root/.ssh/id_ed25519 is already authorized there.
§
Host Hermes CLI is /root/.local/bin/hermes (git install at /root/.hermes/hermes-agent, Python 3.14.9). It sits on the login-shell PATH only, so remote non-interactive invocations must prepend PATH=/root/.local/bin or they report command not found. A live gateway also runs there, bound to loopback only (127.0.0.1:35893); host port 9000 is Portainer, not an API.
§
Sandbox mounts: /root, /workspace (empty), /shared and /root/.hermes/skills are bind-mounted from the host VPS, so skills written in the sandbox land in the host profile too. No docker socket in the sandbox. Port scans from the container see only 22 (sshd) and 9000 (Portainer) on the gateway.
§
Kamin has no ANTHROPIC_API_KEY and does not plan to get one — only DeepSeek (DEEPSEEK_API_KEY in host /root/.hermes/.env). DeepSeek balance is low (~USD 1.07 + ¥4.50 granted), so cap delegated runs with --timeout/--max-budget.
§
DeepSeek Harness `dsh` v0.2.2-rc.1 is installed on the host at /usr/bin/dsh (npm @deepseek-ai/dsh); profiles under /root/.dsh/profiles, `web` auto-initialized on first `dsh web`. `dsh web --port 3080` binds loopback, boots in ~6s, prints an access URL with ?token= and returns 401 without it. No claude CLI and no ANTHROPIC key on host.
§
Host VPS lacks pdftotext, tesseract and ocrmypdf: text-layer PDFs are still read via Hermes's internal extractors, but scanned/image-only PDFs cannot be read. docx/xlsx/pptx parsing lives in Hermes itself (zip+XML), so python-docx/openpyxl are not needed in the host venv or the sandbox.
§
Sandbox: /root/.hermes/skills is read-only (use skill_manage); /shared=host /root/hermes_shared, /tmp is tmpfs; dsh is host-only via ssh root@172.17.0.1 (see coding-subagent-bridge). agent.reasoning_effort (agent: in config.yaml) needs /reasoning per session or a restart; gateway can't be restarted from inside.