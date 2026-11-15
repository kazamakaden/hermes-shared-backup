# รายงานตรวจความปลอดภัยรอบ 2 — authz, CVE, secrets, นอก /shared
วันที่: 2026-11-12 · ผู้ตรวจ: Hermes · ได้รับอนุญาตจาก Kamin ("i allown")

---

## 1. Authz / business logic — `/shared/webdemo/server.js`

ตรวจด้วยการรันจริงใน sandbox (คัดลอกไป `/tmp/wd`, รัน node, ยิง request) ไม่ใช่แค่อ่านโค้ด

### 1.1 🔴 DOOM — malformed URI ทำให้โปรเซสตาย (VERIFIED)

```bash
curl --path-as-is 'http://127.0.0.1:18080/%E0%A4%A'
# → connection dropped, process exited
```

สาเหตุ: `decodeURIComponent(p)` โยน `URIError` ที่บรรทัด 68 และไม่มี try/catch ใน request
listener → Node ปิดโปรเซสทั้งตัว **ใครก็ยิง URL เดียวก็ล้มทั้งเว็บ**

```js
let rel = decodeURIComponent(p === '/' ? '/index.html' : p);   // ← บรรทัด 68
```

### 1.2 🔴 อ่านไฟล์นอก public/ ผ่าน symlink (VERIFIED)

```bash
ln -s /etc/passwd public/link.txt
curl http://127.0.0.1:18081/link.txt   # → 200 + เนื้อหา /etc/passwd
```

`fs.readFile` ตาม symlink โดยไม่เช็ค `realpath` → ถ้ามี symlink ใต้ `public/`
(หรือ attacker อัปโหลดได้) อ่านไฟล์ระบบได้ทันที

### 1.3 ✅ path traversal ปกติถูกบล็อก (VERIFIED)

ทั้ง `../../etc/passwd` และ `%2e%2e%2f...` คืน **404** — การ normalize + `startsWith(ROOT)` ทำงาน
แต่ยัง fragile: ควรเทียบ `ROOT + path.sep` ไม่ใช่ prefix เปล่า ๆ (โฟลเดอร์ชื่อ `publicX` จะผ่าน)

### 1.4 🟡 ไม่มี auth และเปิดข้อมูลระบบ

- ทุก endpoint เปิดสาธารณะ (ไม่มี auth เลย — เป็น demo ก็ยอมรับได้)
- `/api/info` เผย `hostname`, `cpus`, `memory_total/free`, `loadavg`, `node version`, `uptime`
- `Access-Control-Allow-Origin: *` + bind `0.0.0.0` → ใครก็เรียกได้จากทุก origin
- ไม่มี rate limit บน `POST /api/visit`

### แพทช์ที่แนะนำ

```js
// 1) กัน crash
let rel;
try { rel = decodeURIComponent(p); } catch { return json(res, 400, { error: 'bad uri' }); }

// 2) กัน symlink + traversal
const target = path.resolve(ROOT, '.' + path.normalize(rel));
fs.realpath(target, (err, real) => {
  if (err || !(real === ROOT || real.startsWith(ROOT + path.sep)))
    return json(res, 403, { error: 'forbidden' });
  // ...readFile ต่อ
});
```

---

## 2. CVE ของ dependency (pip-audit 2.10.1)

สแกน environment ของ sandbox: **121 แพ็กเกจ · มีช่องโหว่ 7**

| แพ็กเกจ | เวอร์ชัน | จำนวน CVE |
|---|---|---|
| pillow | 12.3.0 | 43 |
| filelock | 4.0.12 | 13 |
| virtualenv | 21.14.5 | 13 |
| mcp | 1.29.0 | 4 |
| opentelemetry-api | 1.37.0 | 2 |
| setuptools | 84.0.0 | 1 |
| uv | 0.12.23 | 1 |

**ข้อควรระวังในการตีความ:** นี่คือ env ของ container (เครื่องมือ agent) ไม่ใช่แอปของคุณ
- **pillow** สำคัญจริงถ้ารับรูปจากภายนอกมาประมวลผล (vision/OCR) — ควรอัปเกรด
- **mcp** สำคัญเพราะเป็นตัวเชื่อม MCP server ทุกตัว
- ที่เหลือ (filelock, virtualenv, uv, setuptools) เป็น tooling — ความเสี่ยงต่ำ

อัปเกรด: `pip install --upgrade pillow mcp` แล้วรัน `pip-audit` ซ้ำเพื่อยืนยัน

---

## 3. Secrets ใน git history และบนดิสก์ (gitleaks 8.30.1)

| เป้าหมาย | ผล |
|---|---|
| `/root/repair-api-tester` (git history) | **0 findings** ✅ |
| `/shared` (ทั้งไดเรกทอรี) | **0 findings** ✅ |
| `/root/.hermes` | 199 hits — **ส่วนใหญ่เป็น false positive จาก cache** |

รายละเอียด `/root/.hermes`:
- `generic-api-key` 160 · `gcp-api-key` 36 · `curl-auth-header` 3
- **ของจริงที่ต้องสนใจ:**
  - `/root/.hermes/google_client_secret.json` — เดิมสิทธิ์ **644 (ใครบนเครื่องอ่านได้)** → **แก้เป็น 600 แล้ว** ✅
  - `/root/.hermes/google_token.json` — เดิม 644 → **แก้เป็น 600 แล้ว** ✅
  - สำเนา client secret ฝังอยู่ใน `cache/documents/` 3 จุด (ไฟล์ cache ไม่ควรมี credential)
- **ของปลอม:** `gcp-api-key` 36 จุดมาจากหน้าเว็บที่แคชไว้ (YouTube/docs ที่มี public API key)

แนะนำเพิ่ม: ล้าง cache 20 MB ที่มีสำเนา credential — `rm -rf /root/.hermes/cache/documents/*`

---

## 4. สถานะเครื่อง VPS (นอก /shared)

| หัวข้อ | สถานะ |
|---|---|
| ufw | **active** — เปิดแค่ 22, 80, 443 (v4+v6) ✅ |
| fail2ban | **active** — jail sshd, failed 86, แบน 2 IP (87.227.143.150, 193.141.127.102) ✅ |
| sshd `PasswordAuthentication` | **no** ✅ |
| sshd `PermitRootLogin` | `without-password` (key เท่านั้น) ✅ |
| พอร์ตสาธารณะ | 22, 80, 443 — เท่านั้น ✅ |
| services บน loopback | 9000 (Portainer), 61208 (glances), 8646, 9443, 40349, 40619 ✅ ไม่หลุดออกนอก |
| `.env` | 600 ✅ |
| `id_ed25519` | 600 ✅ |

**สรุป: ตัวเครื่อง VPS แข็งแรงดี** ช่องโหว่ที่เจออยู่ที่ "แอป" กับ "สิทธิ์ไฟล์" ไม่ใช่ที่ firewall

---

## 5. สิ่งที่ยังไม่ได้ตรวจ

- dependency CVE ของโปรเจกต์บนโฮสต์ (คนละ env กับ sandbox) — ต้องรัน `pip-audit` ใน venv ของโปรเจกต์นั้น
- Docker image CVE — ต้องใช้ `trivy image <image>`
- Business logic ของ `repair-api-tester` (ยังไม่ได้อ่านโค้ดเชิงลึก)
- TLS/certificate ของ 443 (ตรวจด้วย `openssl s_client` หรือ globalping)

## 6. ลำดับที่ควรทำต่อ

1. แพทช์ `server.js` 2 จุด (crash + symlink) — 15 นาที, ผลชัด
2. อัปเกรด `pillow` + `mcp` แล้วรัน pip-audit ซ้ำ
3. ล้าง cache ที่มีสำเนา credential
4. (ถ้าจะรัน `fight_test*.py` กับโมเดลภายนอก) ใส่ `--network none` + timeout
