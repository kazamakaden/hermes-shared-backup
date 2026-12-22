---
name: uml-er-diagrams
description: "UML/ER design diagrams: SVG, drawio and PNG deliverables."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [uml, er, diagrams, svg, drawio, sequence, use-case, class-diagram, coursework]
    category: software-development
    related_skills: [architecture-diagram, thai-docx-report, project-scaffolding]
---

# UML / ER design diagrams as deliverables

## When to Use

Use when the output is a design package: use case, class, sequence, state/activity and ER
diagrams for a software project — coursework, a design document, or the `docs/uml/` folder
of a repo. For dark-themed infrastructure/cloud pictures use `architecture-diagram`
instead; this skill is about diagrams that a grader or reviewer will open and edit.

Also load it when a rubric or task names diagram files without saying which formats — the
deliverable matrix below decides that, and a missing `.png` is a lost mark.

## Deliverable matrix (decide before drawing)

Ship every diagram three ways, from ONE model:

| Format | Purpose |
|---|---|
| `.svg` | crisp view/print; the source of truth for geometry |
| `.drawio` | editable in diagrams.net — reviewers/graders expect to change it |
| `.png` | what portals, Word/Drive imports, and submission forms actually accept |

Rubrics routinely name formats ("ไฟล์ .png และ .drawio"). An `.svg` alone fails a
format requirement even though it renders — enumerate the rubric's file types and produce
each one before claiming done.

## Workflow

1. **One model, two renderers.** Put nodes/edges (id, kind, x, y, w, h, label; edges by
   source/target id) in a single Python script. Emit the SVG with absolute coordinates
   and the `.drawio` as `mxGraph` cells with `vertex="1"` + `<mxGeometry>` for shapes and
   `edge="1"` + `source`/`target` ids for connectors. Both stay in sync because they come
   from the same dict — never draw one by hand and generate the other.
2. **Rasterize inside the terminal container:** `apt-get install -y librsvg2-bin`, then
   `rsvg-convert -z 2 -o out.png out.svg` (2× for readable text). Do not assume the browser
   backend can read the same paths as the terminal container — convert locally.
3. **Verify with your eyes on the PNG, not the XML.** Well-formed XML proves nothing about
   layout. Load the PNG with `vision_analyze` and check, in this order: Thai/label glyphs,
   text overlapping shapes, connectors landing ON boxes (not empty space), arrows starting
   from the semantically correct node, footer notes clear of the last box. Then **crop-zoom
   every crowded corner** — re-call `vision_analyze` with a `region` around the actor-to-oval
   fan-out and the include arrows. The downscaled full view hides a line that stops 20px short
   of the oval and hides nested-rectangle routing that reads as a mistake at print size.
4. **Fix the generator, regenerate, re-verify.** Never hand-edit the `.svg`; edit the
   coordinate/edge list and re-run step 2. Two or three passes is normal.
5. **Keep them in the repo** under `docs/uml/` as `<name>.svg` + `<name>.drawio` + `<name>.png`
   and commit them with the code they describe.

## Layout rules that survive review

- **Actor labels go ABOVE the head**, never under the feet: actor→use-case lines converge at
  the feet and strike through a label placed there.
- **Give the system boundary its own title band.** With a boundary at y and the first oval
  centred at y+50, the boundary title overlaps that oval; start row 1 at least 120px below
  the boundary top.
- **Place each actor on the side of the column it talks to.** An actor reaching across the
  diagram drags long lines over other shapes; left actor → left column, right actors → right
  column removes almost all crossings.
- **Grid it.** Fixed column x, fixed row step (≈110px for 250×92 ovals). Hand-placed rows
  drift and collide as soon as you add one use case.
- **Derive connector endpoints from the box-height formula you drew with**
  (`h = head + rows*row_h + pad`). A hard-coded y that exceeds the box bottom draws a line
  into empty space — the most common ER bug.
- **Self-references** (`assigned_to → users.id`): annotate with a caption under the box; a
  diagonal through the diagram implies a relationship between the wrong two tables.
- **State/activity diagrams:** every arrow starts at the real source box. REJECTED and
  CANCELED leaving from ACCEPTED (instead of PENDING) is a semantic error a grader spots
  instantly, even though the picture looks fine.
- **Reserve footer space:** raise the canvas height instead of writing a note at `H-30`
  when the last box ends near the bottom edge.
- **Fonts:** use `font-family="'Sarabun','Noto Sans Thai',sans-serif"` for Thai labels, and
  install `fonts-thai-tlwg` before rasterizing so the PNG has real glyphs (SVG renders on
  the viewer's machine, the PNG does not).

## Use case content rules (graders check these, not just layout)

- **Actor names come from the brief verbatim**, including grouped roles
  ("นักศึกษาและครูผู้สอน (ผู้แจ้ง)"). Tidying a role into a neater name
  ("ผู้ดูแลระบบ") reads as a missing actor and forfeits whatever the actor list is worth.
- **If the brief asks for «include», draw at least one** dashed arrow with the «include»
  label. Zero is an automatic deduction even when the rest of the model is right. Put the
  label on a small white rect so it never sits on the dashes or an oval edge.
- **Keep the FR → use-case table open while drawing.** Every requirement row must land on an
  oval and every oval must touch at least one actor; a floating oval is the first thing a
  reviewer circles.
- **Two actors sharing one oval enter it at DIFFERENT points** on its outline (left side vs
  upper/lower right). Two full-width routes converging on the same point look like a
  duplicated line and read as a mistake.
- **Route a cross-column association through the empty corridor between the columns** rather
  than diagonally across a column — a diagonal clips one oval per row it crosses.
- **Bus the actor's associations instead of fanning diagonals.** Stub once from the actor to a
  fixed gutter x, then draw each association horizontally from that bus to the nearest edge of
  its oval. A diagonal from the actor to a distant row clips every oval in between; a bus in
  the outer gutter touches nothing, and one bus feeding three ovals reads as deliberate.
- **Two actors reaching the same top oval need two lanes.** Routing both up the same side with
  separate verticals draws nested rectangles that read as a drawing mistake, and two
  horizontals at identical y read as one line. Give each a distinct vertical x and a distinct
  entry point on the oval (right side vs top-right vs lower-right), or share one trunk with
  T-junctions.
- **Give shared ovals their own middle column.** A use case used by two actor groups (login,
  "ดูประวัติ") belongs between the columns, level with the actors that reach it — then both
  associations run horizontally through empty space and the whole diagram needs zero crossings.
  Trying to keep it inside one actor's column forces one of the two lines across every oval in
  that column.

## Generator hygiene

- **Never `import` a multi-diagram generator to reuse its helpers.** Scripts that call
  `use_case(); class_diagram(); ...` at module level regenerate every diagram on import and
  silently overwrite artwork you already fixed. Copy the helper functions into a standalone
  script that emits only the one diagram you are changing.
- Regenerate all three formats (`.svg` → `.png` via `rsvg-convert`, plus `.drawio`) from the
  edited model in the same run, and re-parse the `.drawio` XML — a hand-edited `.drawio` that
  still opens is not proof the three files agree.

## Verification commands

```bash
rsvg-convert -z 2 -o docs/uml/use-case.png docs/uml/use-case.svg
python - <<'EOF'
from PIL import Image; import glob, os, xml.dom.minidom as md
for f in glob.glob('docs/uml/*.svg') + glob.glob('docs/uml/*.drawio'):
    md.parse(f)                      # well-formedness only
for f in sorted(glob.glob('docs/uml/*.png')):
    im = Image.open(f); print(f, im.size, im.convert('L').getextrema())  # non-blank
EOF
```

`scripts/svg2png.sh <dir>` does the rasterize-and-report step for a whole folder.
Deeper coordinate recipes per diagram type: `references/layout-rules.md`.
