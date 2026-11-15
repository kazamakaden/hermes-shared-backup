# Python 3.13 — มาตรฐานการเขียนโค้ด (ทีม Agent Ka)

> สร้างโดย engine `groq` · 2026-11-15 15:01 · ใช้กับ bin/gen_code.py

## 1) เวอร์ชันที่ล็อก — ระบุเวอร์ชันและเครื่องมือมาตรฐาน (build/test/lint)

- **Python**: `3.13.*` (ใช้ `pyproject.toml` ระบุ `requires-python = ">=3.13,<3.14"` )
- **Build**: `hatchling` หรือ `flit` (กำหนดใน `pyproject.toml`)
- **Test runner**: `pytest >=8.0`
- **Lint/Static analysis**: `ruff >=0.6`, `mypy >=1.12`
- **Formatter**: `black >=24.0` (ใช้ `--target-version=py313`)

```toml
[project]
requires-python = ">=3.13,<3.14"
...

[tool.hatch.build]
...
```

---

## 2) กติกาบังคับ — 5‑8 ข้อ ที่ห้าม/ต้องทำ

1. **ห้าม**ใช้ `import *` หรือ wildcard import ใด ๆ  
2. **ต้อง**กำหนด type hints ให้กับฟังก์ชันสาธารณะ (public) อย่างเต็มรูปแบบ  
3. **ห้าม**ใช้ mutable default argument (`def f(x=[]): …`) ต้องใช้ `None` แล้วสร้างใหม่ภายใน  
4. **ต้อง**จับข้อยกเว้นเฉพาะประเภทที่คาดว่าจะเกิด (`except ValueError:`) ไม่ใช้ `except:` หรือ `except BaseException:`  
5. **ห้าม**ใช้ `print` ในโค้ด production; ใช้ `logging` แทนและกำหนดระดับ (DEBUG/INFO/ERROR)  
6. **ต้อง**ตั้งค่า `__all__` ในโมดูลที่ต้องการ export ชัดเจน  
7. **ห้าม**ใช้ `eval` / `exec` เว้นแต่มีการ sandbox อย่างเข้มงวด  
8. **ต้อง**ใช้ f‑string (`f"{var}"`) แทนการต่อสตริงแบบ `%` หรือ `str.format`  

---

## 3) โครงสร้างโปรเจกต์ — โฟลเดอร์/ไฟล์มาตรฐาน พร้อมหน้าที่สั้น ๆ

```
my_project/
│
├─ src/                     # โค้ดแอปพลิเคชัน
│   └─ my_project/          # package หลัก
│       ├─ __init__.py      # กำหนด version, __all__
│       ├─ core.py          # ฟังก์ชันและคลาสหลัก
│       ├─ utils.py         # ฟังก์ชันช่วยเหลือ (private)
│       └─ cli.py           # entry‑point command line
│
├─ tests/                   # เทสต์หน่วย
│   ├─ __init__.py
│   └─ test_core.py
│
├─ docs/                    # เอกสาร
│   └─ index.md
│
├─ .gitignore
├─ pyproject.toml           # ข้อมูล build, lint, type‑check, formatter
├─ requirements.txt        # dependencies ที่จำเป็น (runtime)
├─ requirements-dev.txt    # dev‑dependencies (pytest, ruff, mypy, black)
└─ README.md                # คำอธิบายสั้น ๆ ของโปรเจกต์
```

---

## 4) การจัดการข้อผิดพลาด — วิธีที่ถูกของภาษานี้ 1 วิธีหลัก + ตัวอย่างรูปแบบ (pseudo หรือสั้น)

**หลักการ:** ใช้ `try … except … else … finally` เพื่อแยกส่วนที่อาจเกิดข้อผิดพลาดจากส่วนปกติ และให้ข้อมูลข้อผิดพลาดที่ชัดเจนผ่าน `logging`.

```python
import logging

def read_config(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError as exc:
        logging.error("Config file not found: %s", path)
        raise exc
    except json.JSONDecodeError as exc:
        logging.error("Invalid JSON in config: %s", exc.msg)
        raise ValueError("Config file is malformed") from exc
    else:
        return data
    finally:
        logging.debug("read_config finished for %s", path)
```

---

## 5) เทสต์ — เฟรมเวิร์กที่ใช้ + ข้อกำหนดขั้นต่ำ (จำนวนเคส/สิ่งที่ต้องครอบ)

- **Framework:** `pytest >=8.0`
- **Minimum coverage:** 90 % ของโค้ด (รวม branch coverage) – ตรวจสอบด้วย `pytest-cov`
- **Test case requirements:**
  1. **Unit tests** ครอบคลุมทุกฟังก์ชันสาธารณะอย่างน้อย 1 เคสต่อเส้นทาง (happy path)
  2. **Edge case tests** สำหรับค่าขอบเขต, `None`, empty containers
  3. **Exception tests** ตรวจสอบว่าข้อยกเว้นที่คาดว่าจะเกิดถูกจับและแสดงข้อความที่เหมาะสม
  4. **Integration test** อย่างน้อย 1 เคสที่เชื่อมต่อหลายโมดูล (เช่น CLI → core)
  5. **Performance guard** (optional) ตรวจสอบว่าอัลกอริทึมที่สำคัญไม่เกินเวลา O‑notation ที่กำหนด

```bash
pytest -q --cov=src --cov-fail-under=90
```

---

## 6) คุณภาพโค้ด — lint/format/type-check ที่ต้องผ่านก่อน merge

| เครื่องมือ | กฎ/ตั้งค่า | สถานะที่ต้องผ่าน |
|-----------|------------|-----------------|
| **ruff** | `ruff check .` (รวม `E`, `F`, `B`, `C90`) | ไม่มี error, warning ที่ระดับ `error` |
| **black** | `black --check . --target-version=py313` | ต้องเป็น `0%` การเปลี่ยนแปลง |
| **mypy** | `mypy src --strict` | ไม่มี error (strict mode) |
| **pytest** | `pytest -q` | ทั้งหมดต้องผ่าน (`exit code 0`) |
| **pre‑commit** | รัน `ruff`, `black`, `mypy` ก่อน commit | ต้องผ่านทั้งหมด |

---

## 7) เช็กลิสต์ก่อนส่งงาน — 6 ข้อ เป็น checkbox

- [ ] โค้ดทั้งหมดรันบน Python 3.13 ได้โดยไม่มี warning จาก `ruff`
- [ ] `black` ผ่านการตรวจสอบ (`--check`) ทุกไฟล์
- [ ] `mypy --strict` ไม่แสดง error หรือ missing type hints
- [ ] ครอบคลุมเทสต์ขั้นต่ำ 90 % coverage (รวม branch)
- [ ] ไม่มี `print` หรือ `pdb.set_trace()` ปรากฏในโค้ด production
- [ ] `README.md` มีคำอธิบายสั้น ๆ วิธีติดตั้งและรันเทสต์อย่างครบถ้วน
