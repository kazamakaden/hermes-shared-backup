#!/usr/bin/env python3
"""code_smoke.py — รันโค้ดที่ AI เขียนกับชุดเคสจริง ก่อนบันทึกผล/ก่อนส่งงาน
จุดประสงค์: จับบั๊กแบบ "รันไม่ผ่าน" (TypeError/NameError/logic) ที่ scorer เคยข้าม
usage: python3 bin/code_smoke.py <file.py> --cases <cases.json> [--fn parse_duration]
exit 0 = ผ่านทุกเคส · exit 1 = มีเคสพลาด (พิมพ์เคสที่พลาดให้เอาไปป้อนรอบซ่อม)
cases.json: {"fn": "parse_duration", "cases": [{"arg": "90m", "want": 5400},
                                                {"arg": "1x", "raises": "ValueError"}]}
"""
import argparse, importlib.util, json, pathlib, sys, traceback


def load_module(path):
    spec = importlib.util.spec_from_file_location("smoke_target", str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--cases", required=True)
    ap.add_argument("--fn", default="")
    a = ap.parse_args()

    src = pathlib.Path(a.src)
    if not src.is_file():
        print(f"FAIL: ไม่พบไฟล์ {src}")
        return 1
    cfg = json.loads(pathlib.Path(a.cases).read_text(encoding="utf-8"))
    fn_name = a.fn or cfg.get("fn") or "main"
    cases = cfg.get("cases") or []

    try:
        mod = load_module(src)
        fn = getattr(mod, fn_name)
    except Exception as exc:                       # import/attribute พัง = FAIL ทันที
        print(f"FAIL: นำเข้า {src.name} ไม่ได้ — {type(exc).__name__}: {exc}")
        traceback.print_exc(limit=2)
        return 1

    ok, bad = 0, []
    for c in cases:
        arg, want, raises = c.get("arg"), c.get("want"), c.get("raises")
        try:
            got = fn(arg)
        except Exception as exc:
            if raises and type(exc).__name__ == raises:
                ok += 1
            else:
                bad.append(f"{arg!r} -> raise {type(exc).__name__}: {exc}" +
                           (f" (ต้องเป็น {raises})" if raises else ""))
            continue
        if raises:
            bad.append(f"{arg!r} -> คืน {got!r} แต่ต้อง raise {raises}")
        elif got == want and isinstance(got, int):
            ok += 1
        else:
            bad.append(f"{arg!r} -> {got!r} (ต้องได้ {want!r})")

    total = len(cases)
    print(f"{src.name}: ผ่าน {ok}/{total}" + ("" if not bad else f" · พลาด {len(bad)}"))
    for b in bad:
        print("   FAIL", b)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
