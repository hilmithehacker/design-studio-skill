# Arrows and connectors

16-shape catalogue: `scripts/panah.py` (ready functions), visual sample `assets/gallery/arrows.jpg`.

## Size and style
- Arrow width follows the objects it joins: about a third to half their side; large arrows between panels 40–60% of panel height. Small thin floating arrows look pasted on.
- Make room first (≥45 px on a 1600×900 canvas). Shrink or move cards; never squeeze an arrow into a narrow gap or over text.
- Smooth gradient from the source color to the target color; the tail fades.
- Vary across slides by relationship. One shape for everything feels stiff.
- Arrows need not touch boxes; proportion and axis alignment matter.

## Choose by relationship
| Relationship | Shape |
|---|---|
| many into one | A block, D cone |
| transition between parts | B chevron, O notch |
| ordered steps | C curve, E chain, N stage ribbon |
| tight stacked cards | F knot, H bone |
| narrow then expand | G funnel |
| not aligned, turning | I elbow, P folded ribbon |
| one split in parallel | J branch |
| repeating or mutual | K arc |
| staged achievement | L stairs |
| long schedule or phases | M road |

## Do not imply what is not true
J states parallel branches; use a sequence shape for sequential content. K states a cycle or mutual influence; not for one-way cause.

## With the user
If the user does not like the arrows yet, show the catalogue board (`python scripts/panah.py -o out/`), ask for a letter per slide, then apply.
