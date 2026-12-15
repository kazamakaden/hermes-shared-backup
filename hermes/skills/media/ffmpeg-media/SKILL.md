---
name: ffmpeg-media
description: "Trim, compress, convert video/audio with ffmpeg."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ffmpeg, video, audio, gif, compression, subtitles, thumbnails, discord]
---

# ffmpeg Media Processing

Probe first, then one command per intent, then verify the output file. Most bad
ffmpeg results come from not knowing the source codec before choosing flags.

## When to Use

- Trim, join, compress, resize, rotate, speed up, or mute a video.
- Extract or convert audio; burn in subtitles; make a GIF; grab a thumbnail.
- A file is too large to upload (Discord: 10 MB free / 25 MB typical / 50–500 MB boosted).

## Setup

```bash
command -v ffmpeg || (apt-get update && apt-get install -y ffmpeg)
```

## 1. Always probe

```bash
ffprobe -v error -show_entries format=duration,size,bit_rate:stream=index,codec_name,codec_type,width,height,r_frame_rate,sample_rate,channels \
  -of default=noprint_wrappers=1 input.mp4
```

Know: duration, container, video codec, audio codec, resolution, fps. `-c copy`
is only safe when the container and codecs already match the target.

## 2. Recipes

**Trim** (fast, keyframe-accurate — cut points snap to the nearest keyframe):
```bash
ffmpeg -ss 00:01:30 -i in.mp4 -t 00:00:20 -c copy out.mp4
```
Accurate cut (re-encodes): put `-ss` after `-i`.

**Compress for upload** (H.264 + AAC, browser-safe):
```bash
ffmpeg -i in.mp4 -vf "scale='min(1280,iw)':-2" -c:v libx264 -preset medium -crf 26 \
  -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart out.mp4
```
CRF 18 ≈ near-lossless, 23 default, 26–28 small. Raise CRF before lowering resolution.

**Hit a target size** (e.g. 9 MB for a 60 s clip):
```bash
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 in.mp4)
br=$(python3 -c "print(max(150,int($dur and (9*8192/$dur) - 96)))")
ffmpeg -i in.mp4 -c:v libx264 -b:v ${br}k -maxrate ${br}k -bufsize $((br*2))k \
  -c:a aac -b:a 96k -pix_fmt yuv420p out.mp4
```
Then check `ls -lh out.mp4`; if still large, drop to 720p and retry once.

**Extract audio**: `ffmpeg -i in.mp4 -vn -c:a libmp3lame -q:a 2 out.mp3`
**Audio only, mono podcast**: `-ac 1 -ar 44100 -b:a 64k`
**Loudness normalise** (social/voice): `-af loudnorm=I=-16:TP=-1.5:LRA=11`
**Speed 2×** (video + audio together):
```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]setpts=0.5*PTS[v];[0:a]atempo=2.0[a]" -map "[v]" -map "[a]" out.mp4
```
**GIF with a proper palette**:
```bash
ffmpeg -ss 5 -t 3 -i in.mp4 -vf "fps=12,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" out.gif
```
**Concatenate same-codec clips**: write `file 'a.mp4'` lines to `list.txt`, then
`ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4` (re-encode if they differ).
**Thumbnail**: `ffmpeg -ss 00:00:05 -i in.mp4 -frames:v 1 -q:v 2 thumb.jpg`
**Contact sheet for review** (see a whole clip as one image — pair with `vision_analyze`):
```bash
ffmpeg -i in.mp4 -vf "fps=1,scale=320:-1,tile=6x5" -frames:v 4 sheet%02d.jpg
```
30 cells per sheet, one per second at `fps=1`; `-frames:v N` caps the sheet count.
Always tell the vision model the mapping (row-major, cell n = second n) — an
unstated mapping produces confidently wrong timestamps.
**Burn subtitles**: `ffmpeg -i in.mp4 -vf "subtitles=subs.srt:force_style='Fontsize=22'" -c:a copy out.mp4`
**Vertical crop for shorts**: `-vf "crop=ih*9/16:ih,scale=1080:1920"`
**Watermark**: `-i logo.png -filter_complex "[0:v][1:v]overlay=W-w-20:20"`
**Mute**: `-an -c:v copy`
**Rotate/mirror**: `-vf "transpose=1"` (90° clockwise), `hflip`, `vflip`

## 3. Verify every output

```bash
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of default=noprint_wrappers=1 out.mp4
```
Check duration ≈ intended, size under the limit, and `yuv420p` for browser/Discord
playback. A 0-byte or 0.04 s file means the command failed silently — read stderr.

## Pitfalls

- `-c copy` with a trim that does not land on a keyframe gives a frozen start or
  an empty file. Re-encode if accuracy matters.
- Odd width/height breaks H.264; use `scale=...:-2` to force even numbers.
- `yuv444p`/`yuv422p` play in ffplay but not in browsers or Discord.
- `-shortest` is required when muxing audio and video of different lengths.
- Subtitles inside `.mkv` need `-map 0:s:0` and a text-based codec; bitmap subs
  (PGS) cannot be burned without OCR.
- Rotating metadata in phone videos: ffmpeg applies it automatically, so manual
  transpose can double-rotate — probe first.
- Faststart matters for web playback: `-movflags +faststart`.

## Verify

- [ ] `ffprobe` output matches the intended duration/resolution/codec
- [ ] File size under the upload limit
- [ ] Played/opened the result (or extracted a frame and looked at it)
- [ ] Audio present and in sync
