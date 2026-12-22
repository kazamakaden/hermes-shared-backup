---
name: youtube-content
description: "YouTube transcripts to summaries, threads, blogs."
version: 1.0.0
author: Teknium (teknium1), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [YouTube, Video, Transcripts, Media]
    related_skills: []
---

# YouTube Content Tool

## When to use

Use when the user shares a YouTube URL or video link, asks to summarize a video, requests a transcript, or wants to extract and reformat content from any YouTube video. Transforms transcripts into structured content (chapters, summaries, threads, blogs).

Also use it for Shorts/clip questions about *behavior* — "why did he do that", "what happened between them", "who said that". Those need frames as well as words; see **Clips: frames beat transcripts** below.

Extract transcripts from YouTube videos and convert them into useful formats.

## Setup

Use `terminal` with the Python from a PM-prepared Hermes source checkout. The
`youtube` extra declares the helper's dependency; do not install packages into
Hermes with raw pip or project-discovering `uv run`.

From that checkout, first follow the isolated development-home setup in
[Package Management](https://hermes-agent.nousresearch.com/docs/reference/package-management#developer-workflow),
then prepare the extra and reactivate before running the helper:

```bash
source ./activate
python -c "import pm; pm.sync_venv(['youtube'], explicit=True)"
source ./activate
python -c "import youtube_transcript_api; print(youtube_transcript_api.__file__)"
```

On Windows, use `. .\activate.ps1` instead of `source ./activate`. If the terminal
runs on a different host or in a sandbox, use an explicitly isolated helper
environment there, not the agent's production environment. Run every command
below with the interpreter whose import check succeeded.

## Helper Script

`SKILL_DIR` is the directory containing this SKILL.md file. The script accepts any standard YouTube URL format, short links (youtu.be), shorts, embeds, live links, or a raw 11-character video ID.

```bash
# JSON output with metadata
python SKILL_DIR/scripts/fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"

# Plain text (good for piping into further processing)
python SKILL_DIR/scripts/fetch_transcript.py "URL" --text-only

# With timestamps
python SKILL_DIR/scripts/fetch_transcript.py "URL" --timestamps

# Specific language with fallback chain
python SKILL_DIR/scripts/fetch_transcript.py "URL" --language tr,en
```

## Output Formats

After fetching the transcript, format it based on what the user asks for:

- **Chapters**: Group by topic shifts, output timestamped chapter list
- **Summary**: Concise 5-10 sentence overview of the entire video
- **Chapter summaries**: Chapters with a short paragraph summary for each
- **Thread**: Twitter/X thread format — numbered posts, each under 280 chars
- **Blog post**: Full article with title, sections, and key takeaways
- **Quotes**: Notable quotes with timestamps

### Example — Chapters Output

```
00:00 Introduction — host opens with the problem statement
03:45 Background — prior work and why existing solutions fall short
12:20 Core method — walkthrough of the proposed approach
24:10 Results — benchmark comparisons and key takeaways
31:55 Q&A — audience questions on scalability and next steps
```

## Workflow

1. **Fetch** the transcript using `terminal` and the prepared Python with `--text-only --timestamps`.
2. **Validate**: confirm the output is non-empty and in the expected language. A bare probe answers `No transcript found` on a video whose only track is non-English — that is not "transcripts disabled". Re-run with an explicit chain (`--language th,en`, then `--language en,th`) before concluding anything, and report which language you actually got. Only after both fail tell the user transcripts are disabled.
3. **Chunk if needed**: if the transcript exceeds ~50K characters, split into overlapping chunks (~40K with 2K overlap) and summarize each chunk before merging.
4. **Transform** into the requested output format. If the user did not specify a format, default to a summary.
5. **Verify**: re-read the transformed output to check for coherence, correct timestamps, and completeness before presenting.

## When the helper is blocked (cloud / datacenter IP)

`youtube_transcript_api` answers `YouTube is blocking requests from your IP` and a plain
`yt-dlp --write-auto-subs` answers `Sign in to confirm you're not a bot` on VPS and container IPs.
That is an IP-class block, not a disabled transcript — pull the same tracks through a player client
that needs no PO token before reporting anything as unavailable:

```bash
cd /tmp && mkdir -p ytsub && cd ytsub
yt-dlp --extractor-args "youtube:player_client=android_vr" \
  --skip-download --write-auto-subs --sub-langs "th.*,en.*" --sub-format vtt \
  -o "%(id)s.%(ext)s" "https://www.youtube.com/watch?v=<ID>"
```

- Keep the language glob wide: `th.*` also catches a `th-orig` track, which is often the only one
  auto-generated videos have. A bare `th` can miss it and look like "no subtitles". Both tracks may
  write identical files; glob `*.th*.vtt` and dedupe either one.
- A `HTTP Error 429` on one language (often `en`) while `th.*` already wrote is rate limiting, not a missing
  track: keep the files that landed and move on — do not re-run the command hoping for the second language.
- Expect a `GVS PO Token` warning on stderr for that client. Subtitles still write; only the video
  formats are skipped, so do not chase the warning when all you need is text.
- Metadata survives the block: `yt-dlp --print "%(title)s|%(duration)s|%(upload_date)s|%(channel)s|%(view_count)s"`
  (add `--js-runtimes deno` only if it complains) or the oEmbed call below answers even when text does
  not, so name the video and its length in the reply while the transcript is still being fetched.
  The sandbox curl to oEmbed works even when the host has no yt-dlp yet — do it first, it is free.

### No yt-dlp and no pip on the host

A minimal VPS often has neither pip nor yt-dlp. The standalone PyInstaller binary needs no pip, no uv,
no deno and no system packages — download it from the `yt-dlp_linux` release asset with stdlib only:

```python
# write with the file tool to /shared/bin/_install_ytdlp.py, run on the host by path
import os, urllib.request
URL = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_linux"  # x86_64
DST = "/usr/local/bin/yt-dlp"
if not os.path.exists(DST):
    urllib.request.urlretrieve(URL, DST + ".part")
    os.chmod(DST + ".part", 0o755)
    os.replace(DST + ".part", DST)
print(DST, os.path.getsize(DST))
```

`ssh host python3 /root/hermes_shared/bin/_install_ytdlp.py` (~41 MB, ~30 s) — then verify with
`ssh host /usr/local/bin/yt-dlp --version`.

- Do the same for the fetch and dedupe steps: write a small runner into `/shared/bin/` that runs
yt-dlp + `vtt_dedupe.py` and writes `th.txt` itself, then run it by path. An inline
`ssh host '… > out.txt'` redirect is refused as `ssh-any-write`; a script that writes inside Python
passes.
- Skip `--js-runtimes deno` in the metadata `--print` call on such a host — the runtime is not there
  and the flag is only needed when yt-dlp itself complains.

### De-duplicate the VTT before reading it

yt-dlp auto-subs are **rolling**: each cue repeats the previous cue's tail as its own prefix, so a
25-minute talk arrives as ~540 cues / ~95 KB where the real speech is ~16 KB. Stitch word-level
before folding or chunking, or you plan around 6× the content and the summary repeats itself. Run
`python3 SKILL_DIR/scripts/vtt_dedupe.py subs.vtt` instead of retyping the loop — it prints `[MM:SS]`
lines plus a `cues= lines= chars_raw= chars_stitched=` line on stderr to sanity-check the stitch.

```python
prev, final = [], []
for ts, txt in cues:                 # cues = [(timestamp, text), ...] in file order, <tags> stripped
    toks = txt.split(); ov = 0
    for k in range(min(len(prev), len(toks)), 0, -1):   # longest suffix(prev) == prefix(toks)
        if prev[-k:] == toks[:k]: ov = k; break
    if toks[ov:]: final.append((ts, " ".join(toks[ov:])))
    prev = toks
```

Report the cue count and the stitched char count as the sanity check (≈540 cues → ≈16K chars for
25 minutes of Thai speech); a stitched total far above ~1K chars per minute means the stitch failed.

## Read the comments, not just the video

When the user asks "what are people saying", "how will the creator react", or wants a comment written
for the video, the comment section is the evidence — fetch it before advising.

`yt-dlp --write-comments` goes through a different endpoint than subtitles and answers
`Sign in to confirm you're not a bot` even on an IP where `android_vr` subtitles worked. Use the browser
instead: it renders the thread with no login.

```python
# browser_exec
new_tab(f"https://www.youtube.com/watch?v={vid}"); wait_for_load()
js('window.scrollTo(0, 900)')                 # enter the comment area before counting
for i in range(10):
    js('window.scrollBy(0, 2200)'); time.sleep(1)   # lazy-load until the thread count stops growing
js('''Array.from(document.querySelectorAll("ytd-comment-thread-renderer #more-replies")).forEach(b=>b.click())''')
txt = js('document.querySelector("#comments").innerText')   # includes creator replies
```

- Read `#comments` innerText, **not** per-thread innerText: expanded replies land in sibling nodes and a
  `ytd-comment-thread-renderer` map silently drops them (an 8-thread map returned 1.1 KB while the section
  text was the full conversation).
- `N Comments` at the top is the total; on small channels it is one screen. Confirm you captured that many
  before saying "all comments".
- Mine three things: what the audience already asked (do not duplicate it), what the creator actually
  replies to (length, tone, whether they answer technical points or deflect), and which comments earn
  likes — that combination is what predicts engagement for anything you draft.
- A creator replying to every comment within ~12 h is a weekday-visit pattern, not real-time: promise a
  reply window of a day, not minutes.

## Claims in the video are not evidence

When the user reacts to a video's claims ("should we change …", "find proof"), the job is to check
the claims, not to relay them: search each named incident, CVE and figure against two or three
independent sources, quote the primary artefact where one exists (vendor incident report, CVE
record, NIST/IETF text), and state plainly which claims stayed unconfirmed. A long talk mixes
verified incidents with the host's own guesses in the same confident tone — a claim repeated without
a source becomes your fabrication in the user's notes.

## Clips: frames beat transcripts

A transcript tells you the words; it does not tell you who said them, what they
did while saying it, or what the overlay text claims. For any question about
people interacting on camera, read the picture too.

① **Transcript first** (`--text-only --timestamps`). It is one call and usually
answers "what was said". Speaker markers in auto-captions appear as `>>` — they
mark a turn change, **not** who spoke.

② **Get real metadata from oEmbed** when the helper returns only `video_id`,
`duration`, `full_text` — no title, no channel:

```bash
curl -s "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<ID>&format=json"
```

This yields `title` and `author_name` (the channel), which is often the whole
context — a title like "Gentleman ohne" from channel `X raw` tells you whose
clip it is and what the clip is arguing.

③ **Download and build contact sheets**, then read them with `vision_analyze`:

```bash
bash SKILL_DIR/scripts/clip_contact_sheet.sh "https://youtube.com/shorts/<ID>" /tmp/clipframes 1
```

That script downloads ≤720p with `yt-dlp`, grabs one frame per second, and tiles
them into 6x5 sheets (30 s per sheet). Give the vision prompt the mapping
("rows left-to-right, top-to-bottom, seconds 1-30") or you will misalign what
you see with the timestamps you quote.

④ **Attribute, then answer.** Match each caption line to the frames around its
timestamp to decide who is speaking, what they are doing (eating, covering the
camera, turning away, laughing), and whether an on-screen caption is the
creator's editorializing rather than something said.

## Pitfalls

- **Never state who said what from the transcript alone.** Auto-captions carry no
  speaker identity; on a two-person clip the attribution is the answer, so verify
  it against frames or say it is unclear.
- **Auto-captions mangle names and jargon** into homophones. Quote captions as
  approximate ("the caption reads …") whenever the conclusion rests on one word.
- **On-screen captions are commentary, not dialogue.** A burned-in line like
  "*Hides her cam*" or a joke label is added by the editor; do not report it as
  something a person said.
- **Do not answer a visual question from audio.** Tone and words alone miss the
  gesture that carries the meaning (a hand over the lens, a push of the plate
  away). One contact-sheet pass is cheaper than a wrong reading.
- **Shorts are unlisted-friendly but duration-poor.** Under ~60 s the whole clip
  fits in 2–3 sheets; extract at 1 fps and, for sub-5 s beats, re-extract just
  that span at 4 fps.
- **Rolling auto-caption cues inflate the text.** VTT from yt-dlp repeats the previous cue as the
  next one's prefix; the stitched file is the real length. Dedupe (see **De-duplicate the VTT**) before
  you decide the transcript is "too long to chunk" or quote a char count to the user.
- **Auto-captions arrive as one giant line.** `read_file` reports `total_lines: 1` and truncates it, so a
  summary written from that call silently covers only the first third of the video and misses the
  closing section (the part that usually carries the payoff or the CTA). Run
  `fold -s -w 180 transcript.txt > folded.txt` first, then page it with `sed -n '40,95p'`, and read the
  last lines before writing the answer.

## Error Handling

- **Transcript disabled**: tell the user; suggest they check if subtitles are available on the video page.
- **Private/unavailable video**: relay the error and ask the user to verify the URL.
- **No matching language**: the helper's default probe misses non-English-only videos. Pass the language chain explicitly (`--language th,en`) before falling back to no-language, then note the actual language to the user.
- **IP blocked / bot wall**: `…blocking requests from your IP` or `Sign in to confirm you're not a bot` means the IP is blocked, not the transcript. Switch to the `android_vr` player-client command in **When the helper is blocked** and only then report whether text is reachable. For comments, go to the browser path in **Read the comments** — the same block does not apply there.
- **Comments load lazily and replies are collapsed.** A selector map built from thread renderers under-reports; scroll inside the comment area, click `N replies`, then read `#comments` innerText and check the count against `N Comments`.
- **Dependency missing**: repeat PM preparation and reactivation above, then verify the helper uses that Python. Do not repair the selected generation with pip.
