# Driving a headless X11 virtual desktop (Xvnc + XFCE in a container)

Context: a Hermes sandbox/host can run its own X server (Xvnc) plus a window manager, so
`computer_use` has a real desktop to drive even when nobody is sitting in front of it. This is what a
"full desktop control" capability looks like on a server — no monitor, no user to disturb.

## Discover the display before anything else

```bash
ps -ef | grep '[X]vnc'          # e.g. Xvnc :20 -geometry 1440x900 -auth /tmp/hermes-bot-desktop/default/Xauthority
ls /tmp/.X11-unix/              # X20  -> display :20
```

The `-auth` path in the Xvnc command line is the Xauthority file you must export. Without it every GUI
launch fails with `Authorization required, but no authorization protocol specified` / `cannot open
display` — that error is an auth problem, not a missing display.

```bash
export DISPLAY=:20
export XAUTHORITY=/tmp/hermes-bot-desktop/default/Xauthority
xdpyinfo | head -3          # verify BEFORE launching anything
```

## Launching an app from `terminal`

```bash
export XAUTHORITY=/tmp/hermes-bot-desktop/default/Xauthority DISPLAY=:20
nohup xfce4-terminal --title=HERMES-GUI-TEST >/tmp/term.log 2>&1 &
```

The `Failed to connect to session manager` warning is harmless. Confirm the window exists with
`computer_use(action="list_windows")`, not with `ps` (a wrapper process and a window process both appear).

## Naming: the app name is not the window title

`list_windows` returns `app_name`, `pid`, `window_id`, `title`. Feed **`app_name`** to `capture`:

| You pass | Result |
|---|---|
| `capture(app="HERMES-GUI-TEST")` (the title) | `<no on-screen window matched app=…>` |
| `capture(app="Xfce4-terminal")` (the app_name) | full SOM element list |
| `capture(app="screen", mode="vision")` | composited full screen, **zero** elements — viewing only |

`list_apps` also lists installed-but-not-running desktop entries with `pid: 0` and no windows; those are
launcher metadata, not live targets.

## Input on a bare X11 surface

- **Capture the target window first.** Any input action before that answers
  `No active window — call capture() first.`
- `type` returns `code:"background_unavailable"` with `recommended: "foreground"` on this surface — X11
  here has no focus-free injection path. Re-issue with `delivery_mode="foreground"` (its own approval).
- `key` (e.g. `return`) may report `ok: true, effect: "unverifiable"` while the background route landed
  nothing; re-capture and read the screen before assuming the keystroke worked. Do not loop the same rung.
- Element bounds come back in **native desktop coordinates** while the screenshot is scaled (e.g. 817x483
  image over ~823x554 native ≈ 1.15x): derive click points from the element bounds, never from pixel
  positions measured on the image.

## What this capability is good for, and what it is not

- Good: driving GUI-only apps the user asked about, taking screenshots of real app windows, exercising an
  app end to end (launch → interact → verify) on a server with no human at the keyboard.
- Not a substitute for the other tools: shell work belongs in `terminal`, file edits in
  `write_file`/`patch`, web page content in `browser_exec`. Screenshots of a virtual desktop prove the
  capability works; they are not evidence about the user's own machine.
- Any key or credential the user hands over for a connector (e.g. a Cloudflare token) belongs in
  `/root/.hermes/.env`; never type a secret into a GUI field.
