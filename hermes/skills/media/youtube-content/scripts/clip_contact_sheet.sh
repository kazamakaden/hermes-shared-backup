#!/usr/bin/env bash
# Download a YouTube clip and tile it into 6x5 contact sheets for vision reading.
# usage: clip_contact_sheet.sh <url|video-id> [outdir] [fps]
# Prints the sheet paths, then the mapping line to paste into the vision prompt.
set -euo pipefail

url=${1:?usage: clip_contact_sheet.sh <url|video-id> [outdir] [fps]}
out=${2:-/tmp/clipframes}
fps=${3:-1}

command -v ffmpeg >/dev/null || { echo "ffmpeg missing: apt-get install -y ffmpeg" >&2; exit 1; }
command -v yt-dlp >/dev/null || python3 -m pip install -q yt-dlp

mkdir -p "$out"
rm -f "$out"/clip.* "$out"/sheet*.jpg

yt-dlp -f "bv*[height<=720]+ba/b[height<=720]/b" --no-playlist \
  -o "$out/clip.%(ext)s" "$url" >/dev/null
src=$(ls "$out"/clip.* | head -1)
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$src")

# 30 cells per sheet at 6x5; one sheet per 30/fps seconds of source.
sheets=$(python3 -c "import math;print(max(1,math.ceil($dur*$fps/30)))")
ffmpeg -loglevel error -y -i "$src" \
  -vf "fps=$fps,scale=320:-1,tile=6x5" -frames:v "$sheets" \
  "$out/sheet%02d.jpg"

ls -1 "$out"/sheet*.jpg
echo "source=${src} duration=${dur}s fps=${fps} sheets=${sheets}"
echo "mapping: 6x5 grid per sheet, rows left-to-right then top-to-bottom, cell n = second $fps*n of the sheet start"
