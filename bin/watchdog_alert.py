#!/usr/bin/env python3
"""watchdog_alert.py — รัน guard_watchdog.py แล้วแจ้ง Discord เฉพาะเมื่อมีปัญหา
- ปกติ (stdout ว่าง) = เงียบ ไม่โพสต์อะไร
- มีปัญหา = โพสต์เข้า Discord + จำ signature ไว้ ไม่สแปมซ้ำ (แจ้งซ้ำเมื่อข้อความเปลี่ยน หรือผ่าน 24 ชม.)
usage: python3 bin/watchdog_alert.py [--dry] [--test]
  --dry   แค่บอกว่าจะแจ้งหรือเงียบ (ไม่โพสต์)
  --test  บังคับโพสต์เพื่อทดสอบช่องทาง
env: WATCHDOG_ALERT_CHANNEL (default = ช่อง ops เดิมของ agentka_check)
"""
import hashlib, json, os, pathlib, subprocess, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ENVF = pathlib.Path("/root/.hermes/.env")
STATE = SH / "growth" / "quota" / "watchdog_state.json"
CH = os.environ.get("WATCHDOG_ALERT_CHANNEL", "1571003475179868270")
DRY = "--dry" in sys.argv
TEST = "--test" in sys.argv


def env(k, d=""):
    if os.environ.get(k):
        return os.environ[k]
    try:
        found = d
        for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith(k + "="):
                found = line.split("=", 1)[1].strip().strip('"').strip("'")
        return found
    except FileNotFoundError:
        return d


def post(msg):
    token = env("DISCORD_BOT_TOKEN")
    if not token:
        raise SystemExit("DISCORD_BOT_TOKEN missing")
    body = pathlib.Path("/tmp/wd_alert.json")
    body.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False),
                    encoding="utf-8")
    r = subprocess.run(["curl", "-sS", "-X", "POST",
                        f"https://discord.com/api/v10/channels/{CH}/messages",
                        "-H", "Authorization: Bot " + token,
                        "-H", "Content-Type: application/json", "-d", "@" + str(body)],
                       capture_output=True, text=True)
    return (r.stdout or r.stderr).strip()[:200]


def cron_health():
    """ตรวจ Hermes cron jobs: ส่งไม่ถึง/รันพลาด/ค้างคิว → คืนข้อความเตือน (ว่าง = ปกติ)"""
    import datetime as _dt
    p = pathlib.Path("/root/.hermes/cron/jobs.json")
    if not p.is_file():
        return ""
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:                                        # noqa: BLE001
        return f"hermes cron: อ่าน jobs.json ไม่ได้ ({type(e).__name__})"
    jobs = raw.get("jobs", []) if isinstance(raw, dict) else raw
    now = _dt.datetime.now(_dt.timezone.utc)
    bad = []
    for j in jobs if isinstance(jobs, list) else []:
        if not isinstance(j, dict) or not j.get("enabled", True):
            continue
        st = j.get("last_status")
        if st and st != "ok":
            lr = str(j.get("last_run_at") or "")[:19]
            try:
                age_h = (now - _dt.datetime.fromisoformat(lr).replace(tzinfo=_dt.timezone.utc)).total_seconds() / 3600
            except Exception:
                age_h = 0
            if age_h <= 72:
                err = str(j.get("last_delivery_error") or j.get("last_error") or j.get("last_fire_error") or "")[:90]
                bad.append(f"{j.get('name')} ({j.get('job_id') or j.get('id')}): {st} — {err}")
    if not bad:
        return ""
    return "hermes cron ผิดปกติ:\n" + "\n".join("  • " + b for b in bad[:6])


def backup_health():
    """log backup ล่าสุด: ถ้าล้มเหลวหลังสำเร็จครั้งสุดท้าย หรือไม่มี kept สำเร็จเกิน 26 ชม. → เตือน"""
    import re as _re
    p = SH / "logs" / "backup.log"
    try:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()[-300:]
        mtime = p.stat().st_mtime
    except OSError:
        return ""
    ok_idx = [i for i, l in enumerate(lines) if l.startswith("kept ") and not l.startswith("kept 0 ")]
    last_ok = max(ok_idx or [-1])
    fails = [l for l in lines[last_ok + 1:]
             if "BACKUP FAILED" in l or _re.match(r"^upload: [1-9]", l) or l.startswith("kept 0 ")
             or "Traceback" in l or l.startswith("SystemExit")]
    if fails:
        return "backup ล้มเหลว: " + fails[-1][:160]
    age_h = (time.time() - mtime) / 3600
    if age_h > 26:
        return f"backup ไม่มีบันทึกใหม่มา {age_h:.0f} ชม. (คาดว่าควรมีทุกคืน) — ตรวจ cron backup_nightly"
    return ""


def gateway_health():
    """สถานะ gateway/adapter จาก gateway_state.json (needs_attention / ไม่ได้ running)"""
    p = pathlib.Path("/root/.hermes/gateway_state.json")
    if not p.is_file():
        return ""
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:                                        # noqa: BLE001
        return f"gateway_state อ่านไม่ได้ ({type(e).__name__})"
    bad = []
    gs = d.get("gateway_state")
    if gs == "running":
        try:
            os.kill(int(d.get("pid") or 0), 0)
        except OSError:
            bad.append(f"pid {d.get('pid')} ตายแล้วแต่ state ยัง running")
    elif gs:
        bad.append(f"state={gs}")
    for name, st in (d.get("platforms") or {}).items():
        if isinstance(st, dict) and st.get("needs_attention"):
            bad.append(f"{name}: {st.get('error_code') or st.get('error_message') or st.get('state')}")
    if not bad:
        return ""
    return "gateway ผิดปกติ: " + "; ".join(bad[:5])


def disk_health():
    """ดิสก์เหลือ < 12% → เตือน (รวมถึง /root/.hermes ที่ disk_guard ครอบแล้ว)"""
    try:
        s = os.statvfs("/root/.hermes" if pathlib.Path("/root/.hermes").is_dir() else "/")
        tot = s.f_blocks * s.f_frsize / 2**30
        free = s.f_bavail * s.f_frsize / 2**30
    except OSError:
        return ""
    if tot and free / tot < 0.12:
        return f"ดิสก์ใกล้เต็ม: เหลือ {free:.1f}G/{tot:.0f}G ({free / tot * 100:.0f}%)"
    return ""


def memory_health():
    """MEMORY.md (>=96% ของ 2200) / USER.md (>=96% ของ 1375) ใกล้เพดาน → เตือน"""
    import glob as _glob
    groups = [("main", pathlib.Path("/root/.hermes/memories/MEMORY.md"), 2200),
              ("main", pathlib.Path("/root/.hermes/memories/USER.md"), 1375)]
    for f in _glob.glob("/root/.hermes/profiles/*/memories/MEMORY.md"):
        groups.append((pathlib.Path(f).parent.parent.name, pathlib.Path(f), 2200))
    for f in _glob.glob("/root/.hermes/profiles/*/memories/USER.md"):
        groups.append((pathlib.Path(f).parent.parent.name, pathlib.Path(f), 1375))
    bad = []
    for name, f, lim in groups:
        try:
            n = len(f.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if n >= 0.96 * lim:
            bad.append(f"{name}/{f.name} {n}/{lim}")
    if not bad:
        return ""
    return "memory ใกล้เต็ม: " + ", ".join(bad[:6])


def autogit_health():
    """autogit: บรรทัดล่าสุด BLOCKED/ล้ม → เตือน · มีไฟล์เปลี่ยนแต่ commit เก่าเกิน 36 ชม. → เตือน"""
    p = SH / "logs" / "autogit.log"
    if p.is_file():
        try:
            lines = [l.strip() for l in p.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
        except OSError:
            lines = []
        if lines and (lines[-1].startswith("BLOCKED") or "fail" in lines[-1].lower()):
            return "autogit ถูกบล็อก/ล้ม: " + lines[-1][:150]
    try:
        last = subprocess.run(["git", "-C", str(SH), "log", "-1", "--format=%ct"],
                              capture_output=True, text=True, timeout=20).stdout.strip()
        st = subprocess.run(["git", "-C", str(SH), "status", "--porcelain"],
                            capture_output=True, text=True, timeout=30).stdout.strip()
        age_h = (time.time() - float(last)) / 3600 if last else 0
    except Exception:
        return ""
    if st and age_h > 36:
        return f"autogit: มีไฟล์เปลี่ยนแต่ commit ล่าสุด {age_h:.0f} ชม.ก่อน — ตรวจ logs/autogit.log"
    return ""


def runtime_health():
    """เช็ค env ที่ Hermes ใช้จริง (facts.json → venv): deps สำคัญ import ได้ไหม"""
    import glob as _glob
    facts = sorted(_glob.glob("/root/.hermes/installs/*/facts.json"), key=os.path.getmtime)
    if not facts:
        return ""
    try:
        d = json.loads(pathlib.Path(facts[-1]).read_text(encoding="utf-8"))
        py = pathlib.Path(d["packages"]["venv"]["environment"]) / "bin" / "python"
    except Exception as e:                                        # noqa: BLE001
        return f"Hermes env: อ่าน facts.json ไม่ได้ ({type(e).__name__})"
    if not py.exists():
        return f"Hermes env: ไม่พบ python ที่ {py}"
    code = "import googleapiclient, requests, ruamel.yaml, edge_tts"
    p = subprocess.run([str(py), "-c", code], capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        err = ((p.stderr or "").strip().splitlines() or ["?"])[-1]
        return "Hermes env: import ไม่ผ่าน — " + err[:140]
    return ""


def cron_host_absence():
    """alert on absence สำหรับ Linux crontab (host) — เช็คไฟล์ log ที่บรรทัด cron เขียนว่า >> path"""
    import datetime as _dt
    import re as _re
    try:
        out = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=15).stdout
    except Exception:
        return ""
    now = _dt.datetime.now().timestamp()
    bad = []
    for line in out.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = _re.match(r"^([\d*/,\-]+)\s+([\d*/,\-]+)\s+([\d*/,\-]+)\s+([\d*/,\-]+)\s+([\d*/,\-]+)\s+(.*)$", s)
        if not m:
            continue
        mi, hr, dom, mon, dow, cmd = m.groups()
        lp = _re.search(r">>\s*(\S+\.log)", cmd)
        if not lp:
            continue
        path = pathlib.Path(lp.group(1))
        try:
            age = now - path.stat().st_mtime
        except OSError:
            continue
        if dom != "*":
            w = 35 * 86400
        elif dow != "*":
            w = 8 * 86400
        elif mi.startswith("*/"):
            w = int(mi[2:]) * 60 * 3
        elif hr.startswith("*/"):
            w = int(hr[2:]) * 3600 * 3
        else:
            w = 26 * 3600
        if age > w:
            bad.append(f"{path.name}: ไม่อัปเดตมา {age / 3600:.0f} ชม. (คาด ≤ {w / 3600:.0f} ชม.)")
    if not bad:
        return ""
    return "crontab host ไม่อัปเดต:\n" + "\n".join("  • " + b for b in bad[:6])


def _expected_window(e):
    """อายุสูงสุดที่ยอมให้ last_run เก่าได้ (วินาที) ตาม schedule · None = ไม่ตรวจ"""
    k = e.get("kind") if isinstance(e, dict) else None
    if k == "interval":
        try:
            return float(e.get("minutes", 60)) * 60 * 2.5
        except Exception:
            return None
    if k != "cron":
        return None
    parts = str(e.get("expr") or "").split()
    if len(parts) != 5:
        return None
    dom, dow = parts[2], parts[4]
    if dom.startswith("*/"):
        try:
            return (int(dom[2:]) + 1) * 86400
        except Exception:
            return None
    if dom != "*":
        return 35 * 86400
    if dow != "*":
        return 8 * 86400
    return 26 * 3600


def cron_absence():
    """alert on absence — job ที่ enabled แต่ last_run เก่ากว่าที่ควร = แจ้ง"""
    import datetime as _dt
    p = pathlib.Path("/root/.hermes/cron/jobs.json")
    if not p.is_file():
        return ""
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return ""
    jobs = raw.get("jobs", []) if isinstance(raw, dict) else raw
    now = _dt.datetime.now(_dt.timezone.utc)
    bad = []
    for j in jobs if isinstance(jobs, list) else []:
        if not isinstance(j, dict) or not j.get("enabled", True):
            continue
        w = _expected_window(j.get("schedule") or {})
        lr = j.get("last_run_at")
        if not w or not lr:
            continue
        try:
            t = _dt.datetime.fromisoformat(str(lr))
            if t.tzinfo is None:
                t = t.replace(tzinfo=_dt.timezone.utc)
            age = (now - t).total_seconds()
        except Exception:
            continue
        if age > w:
            bad.append(f"{j.get('name')} ({j.get('job_id') or j.get('id')}): ไม่รันมา {age / 3600:.0f} ชม. (คาด ≤ {w / 3600:.0f} ชม.)")
    if not bad:
        return ""
    return "hermes cron ไม่ทำงานตามกำหนด:\n" + "\n".join("  • " + b for b in bad[:6])


def notes_fresh():
    """freshness — notes.md ที่เก่าเกิน 30 วัน ควร archive"""
    import datetime as _dt
    import re as _re
    p = SH / "notes.md"
    try:
        lines = [l for l in p.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
    except OSError:
        return ""
    now = _dt.datetime.now(_dt.timezone.utc)
    old = 0
    for l in lines:
        m = _re.search(r"\[(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})\]", l)
        if not m:
            continue
        try:
            t = _dt.datetime.strptime(m.group(1) + " " + m.group(2), "%Y-%m-%d %H:%M").replace(tzinfo=_dt.timezone.utc)
        except ValueError:
            continue
        if (now - t).days > 30:
            old += 1
    return f"notes.md มี {old} รายการเก่าเกิน 30 วัน — ควร archive" if old else ""


def main():
    p = subprocess.run([sys.executable, str(SH / "bin" / "guard_watchdog.py")],
                       capture_output=True, text=True)
    out = (p.stdout or "").strip()
    ch = cron_health()
    if ch:
        out = (out + "\n" if out else "") + ch
    ab = cron_absence()
    if ab:
        out = (out + "\n" if out else "") + ab
    ha = cron_host_absence()
    if ha:
        out = (out + "\n" if out else "") + ha
    nf = notes_fresh()
    if nf:
        out = (out + "\n" if out else "") + nf
    bh = backup_health()
    if bh:
        out = (out + "\n" if out else "") + bh
    rh = runtime_health()
    if rh:
        out = (out + "\n" if out else "") + rh
    ag = autogit_health()
    if ag:
        out = (out + "\n" if out else "") + ag
    gw = gateway_health()
    if gw:
        out = (out + "\n" if out else "") + gw
    mh = memory_health()
    if mh:
        out = (out + "\n" if out else "") + mh
    dh = disk_health()
    if dh:
        out = (out + "\n" if out else "") + dh
    if TEST and not out:
        out = "TEST: watchdog ปกติ (ทดสอบช่องทางแจ้งเตือน)"
    sig = hashlib.sha256(out.encode()).hexdigest()[:12]
    prev = {}
    if STATE.is_file():
        try:
            prev = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:                                  # noqa: BLE001
            prev = {}
    should = bool(out) and (TEST or sig != prev.get("sig") or time.time() - float(prev.get("ts", 0)) > 86400)

    if not out:
        STATE.write_text(json.dumps({"sig": "clean", "ts": time.time()}), encoding="utf-8")
        print("silent: watchdog ปกติ")
        return 0
    if DRY:
        print("DRY:", "จะแจ้ง" if should else "ซ้ำ ไม่แจ้ง", "|", out[:160].replace("\n", " "))
        return 0
    if not should:
        print(f"silent: แจ้งไปแล้ว (sig={sig})")
        return 0
    msg = "⚠️ **integrity watchdog — พบปัญหา**\n" + out[:1500] + f"\n_จะไม่แจ้งซ้ำจนกว่าข้อความจะเปลี่ยน หรือ 24 ชม. (sig={sig})_"
    print("posted:", post(msg)[:160])
    STATE.write_text(json.dumps({"sig": sig, "ts": time.time()}), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
