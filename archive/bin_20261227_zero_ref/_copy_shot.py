#!/usr/bin/env python3
import shutil, pathlib
src = pathlib.Path("/tmp/hermes-bot-desktop/default/xdg/browser-harness/tmp/p-953b57936f16/shot.png")
dst = pathlib.Path("/shared/out/agy/yt_try/preview.png")
shutil.copyfile(src, dst)
print(dst, dst.stat().st_size)
