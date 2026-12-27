# Finishing: ornaments, lines, shadows, gradients, fonts

## Dosage (per page)
- 1 large ornament (burst, mosaic, giant number) **or** 3–4 small ones, not both.
- At most 2 stacked effects per object (e.g. gradient + shadow).
- Ornaments never cover numbers, labels or legends.

## Small ornament vocabulary
| Element | Key / function | Use for |
|---|---|---|
| round arrow button | `arrow: true` on a block | marking an important card |
| three window dots | `dots: true` on a block | interface-style cards |
| chip / navigation pill | `nav` block, `fx.chip` | chapter or category markers |
| accent bar + chevron | automatic in page headers | reading direction |
| dot pattern, thin circles | `ornaments.dots/rings` | filling space without competing |
| notched corner | cover `notch`, `fx.notched` | title merged with photo |
| giant gradient or outline number | cover `year`, `fx.outline_text` | year or chapter identity |
| 3D spheres and discs | `fx.orb`, `fx.disc` | focal points, stages |

## Look (`look:` in the spec, or `--look`)
- `flat`: firm, safe for black-and-white print. `soft`: white cards + soft shadow (default for gradient themes).
- `outline`: thin colored lines, ink saving. `glass`: gradient cards with light edges, for screens.

## Shadows
Soft and far: alpha 0.08–0.18; blur 12–22 pt; distance 3–8 pt; downward. Colored shadow only on one focal element. No shadows on small text.

## Lines
Separators 0.5–0.75 pt at 10–15% text color. Dashed leaders on maps and diagrams. Colored outlines 1 pt.

## Gradients
Two or three related hues; angle 0–70°. Text over a gradient must contrast at the lightest end. No rainbow gradients on data: a category color keeps one meaning.

## Type
At most 2 families. Headings: Plus Jakarta Sans/Poppins (modern), Fraunces/Newsreader (editorial), Space Grotesk (poster). Body: Inter/Figtree. 16:9 scale: title 24, subtitle 12, body 10–11, notes ≥8 pt.
