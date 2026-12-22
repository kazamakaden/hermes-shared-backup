#!/usr/bin/env python3
import pathlib, shutil
src = pathlib.Path("/tmp/hermes-bot-desktop/default/xdg/browser-harness/tmp/p-953b57936f16/shot.png")
dst = pathlib.Path("/root/hermes_shared/out/gemini_canvas/preview.png")
dst.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(src, dst)
print(dst, dst.stat().st_size)
