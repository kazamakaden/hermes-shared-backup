---
name: photo-composite-realism
version: 1.0.0
author: Agent Ka
license: MIT
description: Blend a subject into a background so it reads as one photo.
description_full: Use when a cut-out subject (animal, person, product) looks pasted onto a background and must read as photographed in the same scene.
metadata:
  hermes:
    tags: [photoshop, compositing, retouching, realism]
    related_skills: [social-analytics-review, frontend-design]
---

# Photo composite realism

## When to use

Kamin is retouching in Photoshop and says the cut-out "doesn't look real", "looks pasted", "make it feel like it is
in the picture", or sends a screenshot of a composite in progress. Give a short, ordered fix list with concrete
Photoshop values, biggest visual break first — not a general lecture on compositing.

## Read the screenshot before prescribing

- Describe what is actually visible, in the order you would notice it yourself: no shadow under the contact points, a
  blurred background against a tack-sharp subject, a cool subject in a warm scene, one saturated prop pulling the eye.
  The user trusts the list because each line is evidence from *his* frame, not a generic tutorial.
- **Read the Layers panel too.** A screenshot of a working PSD usually shows the adjustment layers already applied
  (Hue/Saturation, Color Balance, Brightness/Contrast) and often a layer mask. Say "strengthen Color Balance 2's
  midtones" or "your existing mask needs 0.5–1 px feather" instead of "add a Color Balance layer" — recommending what
  is already on the canvas reads as not having looked, and he has to work out which advice is new.
- Judge the background's own light before prescribing a shadow direction: where the highlight falls on the ground and
  the direction the background grass/objects are lit decides the cast-shadow angle, not the subject's own lighting.
- When he asks "how did you know", answer with the two mechanisms — a fixed checklist applied in eye-order, plus the
  visible evidence from his frame — and say plainly that correctness is only proven after he sends the revised frame.

## Diagnose in this order

The eye catches these in roughly this order, so fix them in this order and stop when the image reads right.

1. **Contact shadow** — a subject with no shadow under feet/paws/base always reads as pasted, however good the colour.
   Soft dark shape under the contact points, `Gaussian Blur` 6–12 px, `Multiply`, 45–60 % opacity, fading with a mask.
2. **Cast shadow** — direction must agree with the light in the background (and with each other if there are
   several subjects). `Skew`/`Distort` the shadow to the ground plane, blur 20–30 px, 25–35 % opacity.
3. **Colour temperature** — sample the background: warm scene + neutral subject is the classic paste tell.
   `Color Balance` midtones Yellow +8…+12, Red +3; shadows Blue −5; then trim the blue channel in `Curves`.
4. **Depth of field** — if the background is blurred the subject cannot be tack sharp. `Gaussian Blur` 0.3–0.6 px on
   the subject, more on the far limbs via a mask; match blur *plus* grain, since sharpness alone is not the giveaway.
5. **Edge quality** — `Select and Mask` feather 0.5–1 px, remove halos, and add a warm rim light on the lit side
   (Soft Light layer, scene colour, 20–30 %).
6. **Integration detail** — one `Add Noise` pass (1–2 %) over the whole frame so the subject and background share
   grain; ground-contact masking (let grass/sand occlude the paw edges); fix stray props that pull the eye
   (a saturated collar, a watch, a logo) by desaturating locally.

## Reporting shape

- Lead with the number 1 break and how much of the problem it is, then the next; say plainly which ones are optional.
- Every fix gets a layer type, a numeric range and a blend mode. "Add a shadow" is not actionable; "Multiply, blur
  10 px, 50 %" is.
- Keep it under ~30 lines. He is iterating in Photoshop, not reading a tutorial.

## Verify, don't assume

You have a vision path (the capability-benches reference in the `coding-team` skill): ask him to send the revised
frame and score it on eight checks — contact shadow, shadow direction vs light, colour temperature, DOF match, edge halo,
shared grain, perspective/scale, attention-grabbing artefacts. Report passes/total and the next single fix. If the
revised frame now shows a *different* layer problem (a halo where blur was over-applied, grain mismatch after the noise
pass), name that single next fix rather than repeating the original list.
