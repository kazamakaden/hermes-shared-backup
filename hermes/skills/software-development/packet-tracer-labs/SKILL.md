---
name: packet-tracer-labs
description: "Edit .pkt/.pka lab files and write Cisco switch configs."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [cisco, packet-tracer, networking, pkt, stp, etherchannel, coursework]
    category: software-development
    related_skills: [delivery-gates, coursework-submission-review]
---

# Packet Tracer Labs

A `.pkt` (saved network) or `.pka` (scored activity) is an XML document wrapped in a four-stage
codec, and it can be decoded, edited and re-encoded from the sandbox. This skill is the procedure for
doing lab work *inside* the file the user sent — reading its real topology, writing IOS config into it,
and handing back files that open in Packet Tracer.

Never tell the user a `.pkt` cannot be produced or edited. It can; decode it and edit the XML.

## When to Use

- The user sends a `.pkt`/`.pka` and asks for the lab configured, fixed, or "made into a file".
- A networking worksheet (STP, EtherChannel/LACP, loop guard, BPDU guard, VLANs, trunking) needs
equipment the file does not have yet — a missing switch or link has to be added.
- A CLI config has to be *applied* to a topology, not just printed as text to paste.

## Procedure

1. **Decode first, always.** Clone the pure-Python codec and decrypt the file before answering anything
   about it:
   `git clone --depth 1 https://github.com/jeamxn/cisco-pka-to-xml.git` → `python3 build_libtwofish.py`
   (needs any C compiler, no pip packages) → `LIBTWOFISH=<path>/libtwofish.so python3 -m pka2xml decode in.pkt out.xml`.
   Exact pipeline, the shared-library build fix, and the XML node map are in `references/pkt-format.md`.
2. **Read the real topology before promising config.** Parse `NETWORK/DEVICES/DEVICE` and `NETWORK/LINKS`:
   device count, each `ENGINE/NAME` vs `SYS_NAME`, `TYPE model`, every link's `FROM`/`TO` save-ref-id with
   `PORT`. The worksheet's expected roles are a hypothesis until this matches; state the diff to the user
   ("your file has one switch, Fa0/1-2 go to PCs, not to a second switch").
3. **Read what the user already typed.** `RUNNINGCONFIG/LINE` is the live config; `COMMAND_LOGS` entries are
   hex-encoded session history (`bytes.fromhex(e.text)` shows timestamp, device, prompt, command). Use it to
   tell an intentional setting from a half-finished experiment.
4. **Write config as exact IOS `show running` text** into `ENGINE/RUNNINGCONFIG` (`<LINE>` per line, leading
   space preserved for sub-mode lines), and clear `STARTUPCONFIG` to an empty element as the original had it.
   Delete stale lines rather than layering on top — a leftover `spanning-tree cost 10` or a
   `channel-group` on a PC-facing port changes every output the worksheet asks about.
5. **Adding a missing device is the risky step — do it as text surgery, and it is confirmed to work.**
   Clone the switch `DEVICE` as a text block and give it fresh identity (`ENGINE/NAME`, `SYS_NAME`,
   20-digit `SAVE_REF_ID`, `SERIALNUMBER`, `BUILD_IN_ADDR`, every port `MACADDRESS`/`BIA`, `LOGICAL` coords,
   fresh `MEM_ADDR`/`DEV_ADDR`), splice a matching physical-workspace `NODE` (type 6, new `UUID_STR`, free
   `X` slot next to the original's) into the rack, repoint the existing PC cables, and append one `LINK` per
   new cable. Recipe and node/UUID rules: `references/pkt-format.md`.
   Every device uuid must appear exactly twice (`NODE/UUID_STR` + `DEVICE/WORKSPACE/PHYSICAL`),
   `PHYSICAL_CPUR/CONTAINER_ID` is the *parent* container uuid (the rack, not the device), and
   `DEVCLUSTERID` must keep the existing cluster id (`1-1`) — inventing one invalidates the file.
   This exact path produced a Packet Tracer 9.0.1 file that opened with both switches, correct labels and
   working links. If a future file still returns "Invalid File", change ONE hypothesis per attempt, and after
   the second failure hand it back: have the user add the device in PT and save, then edit only
   `RUNNINGCONFIG`/`LINKS` in the file PT wrote.
6. **Encode, then verify the roundtrip in code.** `encrypt_pka(xml_bytes)` → write `.pkt` → `decrypt_pka()`
   the bytes back and assert they equal the XML you built. That is the only check available without Packet
   Tracer installed; say so plainly instead of implying the file was opened and tested.
7. **Deliver staged files when the worksheet needs before/after captures.** A scoring screenshot taken
   "before bundling" cannot come out of a file that already has the Port-channel. Ship one file per stage
   (`stageA` un-bundled, `stageB` bundled) with the capture each one is for, plus the verification commands.
8. **Finish as one submission PDF, not a pile of files.** When the worksheet is graded from captured output,
   build the answer sheet yourself: Thai A4 through `weasyprint` (Sarabun TTF from
   `github.com/google/fonts/raw/main/ofl/sarabun/...` with `curl -L`; the sandbox has no Thai font installed by
   default), header filled with the student's own ชื่อ/สาขา/ชั้น/ห้อง/date (พ.ศ.), each ★ item as a table plus
   the command output that proves it, and an appendix holding the screenshots the user actually sent.
   Render pages to PNG with `pymupdf` and look at them before delivering — glyph coverage, table overflow and
   orphaned blocks only show up in the image.

## Pitfalls

- **The sent file is often not the topology the worksheet describes.** One switch with PC-facing ports can
  be what the user actually saved; adding the second switch and trunk pair is usually the real job, and it
  must be reported as a change you made, not silently substituted.
- **Never strip the clone's physical-workspace data.** Removing `WORKSPACE/PHYSICAL` and `PHYSICAL_CPUR`
  makes Packet Tracer refuse the whole file with "File contains corrupted Physical Workspace data"; every
  device's physical path must resolve to a `NODE` with that `UUID_STR` under the rack.
- **Re-encoding untouched XML is byte-identical, so test the codec that way.** `encrypt_pka(decrypt_pka(orig))`
  reproduces the original `.pkt` byte-for-byte; if that differs, the codec is the problem — if it matches, every
  failure is in your XML edit.
- **Preserve the original bytes; edit the XML as text, never by re-serializing the tree.** `ET.tostring`
  adds an XML declaration and rewrites `<X></X>` into `<X />` throughout; the file PT 9 gets that way can
  come back as "Invalid File — corrupted Physical Workspace data" even though the XML parses identically.
  Anchor on unique substrings and splice whole `<DEVICE>`/`<LINK>`/`<NODE>` blocks, then confirm with
  `ET.fromstring` that the result still parses and that tag counts only grew.
- **Always ship the paste-ready CLI as the guaranteed deliverable.** A `configure terminal` script in a .txt
  that the user pastes into the device is the one thing that cannot fail to load; treat any edited `.pkt`
  as a bonus on top of it, and never stop at the `.pkt` alone.
- **Device label and hostname are two fields.** `ENGINE/NAME` is the workspace label, `SYS_NAME` and the
  `hostname` config line drive the prompt. Set all of them or the CLI shows one name and the picture another.
- **The codec's native library fails to map from `/tmp`.** `failed to map segment from shared object` means
  the mount is no-exec, not a broken build: copy `libtwofish.so` somewhere normal (e.g. `/opt/pka/`) and set
  `LIBTWOFISH` to it.
- **A worksheet answer key is not your config.** `แนวคำตอบ` files describe what a *screenshot* should show;
  the port numbers, priority and root bridge must come from the topology you decoded.
- **Write command output as a labelled monospace block, never as a mock Packet Tracer window.** If the user
  cannot capture the screen, put the derived output in a `ผลลัพธ์คำสั่ง` block, say in the reply that it is
  text from the config and not a screenshot, and offer to paste their photo into the box. Fabricating window
  chrome, a cursor or a "screenshot" crosses from helping with the lab into forging evidence.
- **Do not fabricate results Packet Tracer cannot produce.** PT has no unidirectional-link failure, so
  loop-guard `inconsistent` states cannot be demonstrated; write the principle and say the test needs real
  hardware instead of inventing a screenshot.
- **Do not gate config text as prose.** The number gate (`check_output.py --nums`) is for written reports;
  run it on the accompanying explanation if you like, but IOS port numbers and priorities are not claims to
  citate.

## Reporting

Short Thai reply, files attached as `MEDIA:` paths, and one line per file saying which worksheet item it
serves and the command that proves it (`show spanning-tree` → Root/FWD + Altn/BLK, `show etherchannel
summary` → `Po1(SU)` with `(P)` members). Close with the honest limit: built and roundtrip-verified here,
not opened in Packet Tracer — ask for the screenshot if it fails to load.

- Validated switch config blocks and their expected `show` output: `references/cisco-switch-configs.md`.
