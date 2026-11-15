# รายงานสแกนความปลอดภัย — /shared
วันที่: 2026-11-12 · เครื่องมือ: Semgrep CLI 1.185.0 (ติดตั้งใน sandbox)

## คำสั่งที่ใช้

```bash
semgrep scan --config p/default --config p/secrets --json --quiet \
  --exclude node_modules --exclude .git --exclude coder-logs --exclude archive --exclude chunks \
  /shared > /tmp/sg2.json
```

## ผลรวม

- ไฟล์ที่สแกน: **257**
- Findings: **6** — ERROR 0 / WARNING 6 / INFO 0
- Parse error: **0** (หลัง exclude โฟลเดอร์ log)
- กฎที่เจอ: `exec-detected` ×4, `dynamic-urllib-use-detected` ×1, `using-http-server` ×1

## รายละเอียดและคำตัดสิน

### 1. `exec-detected` ×4 — `/shared/bin/fight_test.py:36`, `fight_test2.py:45`, `fight_test3.py:38`, `fight_test4.py:78`

```python
ns = {}
exec(compile(code, "<model>", "exec"), ns)   # ← รันโค้ดที่โมเดลสร้าง
```

**คำตัดสิน: จริง แต่ยอมรับได้เฉพาะในเครื่องนี้** — เป็น benchmark harness ที่ตั้งใจรันโค้ดจาก LLM เพื่อให้คะแนน
ความเสี่ยงจริง: โค้ดจากโมเดลอาจลบไฟล์/ยิงเน็ต/อ่าน `.env` ได้ เพราะรันด้วยสิทธิ์ root ในคอนเทนเนอร์

ถ้าจะใช้งานระยะยาว แนะนำ:
- รันใน container ที่ไม่มี network (`--network none`) และ mount แบบ read-only
- จำกัดเวลารัน (`timeout`) และ memory
- ห้ามรันกับโมเดล/ซัพพลายเออร์ที่ไม่ไว้ใจ

### 2. `dynamic-urllib-use-detected` ×1 — `/shared/bench/harness.py:42`

```python
req = urllib.request.Request("https://api.deepseek.com/chat/completions", ...)
with urllib.request.urlopen(req, timeout=300) as r:
```

**คำตัดสิน: false positive (SSRF)** — URL เป็นค่าคงที่ ไม่ได้มาจากผู้ใช้ กฎนี้จับเพราะใช้ `urlopen` กับตัวแปร `req`
ไม่ต้องแก้

### 3. `using-http-server` ×1 — `/shared/webdemo/server.js:32`

```js
const server = http.createServer(...)
res.setHeader('Access-Control-Allow-Origin', '*')
```

**คำตัดสิน: ใช้ได้ถ้าเป็น dev เท่านั้น** — เป็น HTTP ไม่เข้ารหัส และ CORS เปิดกว้างทุก origin
ก่อนเปิดสู่สาธารณะต้อง:
- วางหลัง reverse proxy ที่มี TLS (nginx/caddy) หรือ Cloudflare
- เปลี่ยน `Access-Control-Allow-Origin` เป็นโดเมนจริง
- ใส่ rate limit

## สิ่งที่ยังไม่ได้ตรวจ

- Business logic / สิทธิ์การเข้าถึง (authz) — semgrep มองไม่เห็น
- Dependency CVE — ต้องใช้ `pip-audit` / `npm audit` แยก
- Git history ว่ามี secret หลุดหรือไม่ — ต้องใช้ `gitleaks`
- ซอร์สที่อยู่นอก `/shared` (เช่น `/root/.hermes`)

## หมายเหตุ

- Semgrep MCP (hosted) ยังไม่ได้ authorize — **ไม่จำเป็น** เพราะ CLI ใช้ได้ครบและเร็วกว่า
- Skill ที่บันทึกไว้ใช้ซ้ำ: `semgrep-security-scan`
