# Styles from references: comic maps, photo carousels, concept diagrams, infographics

Components live in `scripts/studio.py`; open imagery through `scripts/satelit.py`; runnable demo: `python scripts/demo_studio.py --foto photo.jpg -o demo.pptx`.
Learn principles from references only. Never copy a logo, mascot, brand icon or one work's exact layout.

## Pick a style from the goal
| Goal | Style | Core components (function names) |
|---|---|---|
| "Where is it and what does it mean" | 1 Comic map | `satelit`, `nada`, `sisipan`, `balon`, `siku`, `pin` |
| Framework, many factors | 2 Radial diagram | `cincin`, `simpul`, `pin`, circular photo centre |
| Method, production, supply chain | 3 Isometric process | `alur_iso`, `balok`, `kartu_tahap` |
| Culture, fieldwork, people | 4 Documentary carousel | `latar`, `judul_sorot`, `polaroid` |
| Campaign, service, profile | 5 Wave + photo | `gelombang`, `foto_bulat`, icon capsules |
| Call to action, quote, closing | 6 Motif frame | `latar`, `segi_enam`, `ikon_raksasa` |
| Bold cover, content series | 7 Gradient + giant line art | single-hue gradient + `ikon_raksasa`; white content pages with icons |
| Calm area dashboard | 8 Pale atlas | faded map, serif, teal + one coral, mini charts at the edge |

## Recipes
**1. Comic map.** Full-sheet map (A3L/16:9), faded (`nada(..., gelap="#7F9AB2", tengah="#C9D6E0", terang="#FFFFFF", kuat=.86)`) so only data carries color. 3–6 `sisipan` (insets) at the edges, numbered in order, elbow leaders that do not cross. 1–3 `balon` (speech balloons) with observations not repeated in captions. Add one mini chart, legend, source, north arrow. Balloons and cards never cover the point they indicate.

**2. Radial.** Centre = study object (circular map or photo), ring split into 3 colored groups, 6–8 nodes. Node color matches the arc it sits on. A legend explains color meaning.

**3. Isometric.** 4–7 stages rising diagonally, cards alternating above and below. Icon on top of each block; accent color only on the result stage. Block height is decoration unless a legend says otherwise; it must not read as a value.

**4. Documentary.** Real full-bleed photo, dark gradient in the text area, `judul_sorot` (highlighted title) of 2–4 short lines, 1–3 polaroids tilted ≤6°, fixed header and footer. Text-heavy slides: solid white or maroon field over 40–50% of the page.

**5. Wave.** Photo over the top 50–60%, two curves (color + white), one circular photo across the boundary, two-color title, 3 icon capsules.

**6. Motif frame.** One shape from the identity (hexagon, circle, dome) frames the subject; repeated through the series in the same position.

**Carousel order.** Hook → problem → evidence → method → meaning → call to action. Change the arrangement each slide; keep palette, fonts, page number position and credits. 4:5 (1080×1350), body text ≥14 pt.

## Photos as background
1. Sources: the user's photos first; then Sentinel-2 imagery (`satelit.py`); then openly licensed photos (record author and licence). No copyrighted news photos; never present another place or an AI image as the study site.
2. `nada` (tone) strength .3–.5 to blend with the palette without losing content.
3. `lapis` (overlay): opacity .85–.95 right behind text, .1–.35 where the photo should show. Smooth gradient, no visible edge.
4. Check: photo still readable? Text contrast? Credit printed?
Do not use `Canvas.image` for transparent PNGs (alpha is lost); use `studio.pasang(..., jpg=False)` or `studio.lapis`.

## What makes a page lively
- One element breaks a boundary (circle on the wave, balloon over the map).
- Scale contrast: one very large thing, the rest small and tidy.
- Pointers indicate something real in the data.
- Short human comments containing observations. Every number sourced.
