# Coordinate recipes per diagram type

Distilled from diagrams that passed visual review; use as starting numbers, not gospel.

## Use case diagram (1450×1090, up to 11 ovals)

- Canvas title y=42, 22px bold. Boundary `bx=300, by=80, bw=900, bh=960`, rx=10, stroke 2.2;
  boundary title at `by+30`.
- Ovals `rx=105, ry=44`; left column x=480, right column x=930, row centres every 120–130
  (330, 450, 570, 700, 830, 950). A shared "login" oval sits top-centre at (725, 190) with
  ~120px clear above it for the boundary title band.
- Actors: `x=200` left (top 400), `x=1290` right (tops 290 and 790). Label lines from
  `top+100`, 19px step, bold in the actor colour.
- **Bus routing**: one stub actor → vertical trunk (`x=330` left, `x=1120` right), then one
  straight segment per oval to its facing edge (`x ± rx`). Fanning straight from the actor's
  body instead is what produces the crossings that clip ovals.
- Two actors on the same side: give the outer one its own trunk 20px further out (`x=1140`)
  so its fan segments do not run along the other trunk.
- Oval reached from both columns: vertical corridor segment at `x≈665` (midpoint of the
  585–825 gap), then a short horizontal into the oval's facing edge.
- «include»: `stroke-dasharray="7 5"`, label 12.5px bold `#b45309` on a white `<rect>` plate
  placed beside the dashes.

## Class diagram (1300×900)

- Box height: `head(38) + (attrs + methods + 1) * 21 + 16`. Draw the dividing line at
  `y + head + rows_attrs*21 + 4`.
- Attribute text at `x+10`, baseline starting `y+head+20`, step 21.
- Association labels: offset ~20px perpendicular from the line midpoint and add the
  multiplicity at both ends (`1` … `0..*`); a label sitting on the stroke is the usual
  legibility complaint.
- Relations: diamond at the aggregate end (`marker-start`), open arrow + dashed for
  `«use»` to an enumeration.

## Sequence diagram (1240×940)

- Lifelines: header boxes 190×44 at y=70; dashed line from `y+44` to `H-60`, colour `#94a3b8`.
- Message rows every 60px. Label above the arrow (`y-8`), 12.5px.
- Activation bar: 12×34 rect at the receiving lifeline (`x-6, y+4`).
- Self-call: path `M x y h 90 v 46 h -90`, label to the RIGHT of the loop
  (`x+104, y+30`) — a label under the loop collides with the next message.
- Return messages dashed with an open arrowhead; calls solid.

## ER diagram (1340×880)

- Table width 380 (260 for narrow log tables); header 40; row step 24; `h = 40 + 24*cols + 14`.
- PK in `#b45309` bold, FK in `#0f766e`, both tagged `«PK»`/`«FK»`.
- Connectors: straight horizontal when boxes are side by side; an elbow
  (`M … L … L …`) when the target row is above/below the source row. Land on the target
  box edge, verified against the height formula.
- Crow's-foot / `1 : N` label 8px above the line midpoint, not on it.

## State / activity diagram (1180×900)

- Vertical spine down the canvas centre, node 190×70, step 180.
- Side states 170×64 at the mid-height of their source row; label the arrow with the
  business condition ("ซ่อมไม่ได้", "ก่อนช่างรับเรื่องเท่านั้น").
- Footer note at `H-18` and canvas tall enough that it clears the last node by ≥40px.

## Vision pass checklist (one screenshot per diagram)

1. Thai glyphs render (not blank / not tofu).
2. No label overlaps a shape border or another label.
3. Every connector terminates on a box edge.
4. Every arrow leaves the semantically correct source.
5. Nothing is clipped at the canvas edges; footer/legend clear of shapes.
6. Readability at 50% zoom — if a label needs zooming, raise the font, not the scale.
7. On a crowded corner (several lines meeting one oval), re-load the PNG with
   `vision_analyze(image_url, region=[x1,y1,x2,y2])` cropped to that corner and confirm each
   line actually TOUCHES the oval — at full-page scale a line ending 30px short looks fine.
