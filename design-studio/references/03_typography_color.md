# Typography and color

## Font pairs (Google Fonts, open licences)
| Heading + body | Character |
|---|---|
| Bricolage Grotesque + Plus Jakarta Sans | bold, contemporary |
| Instrument Serif + Plus Jakarta Sans | editorial, elegant |
| Fraunces + Figtree | warm, narrative |
| Source Serif 4 + Libre Franklin | credible, institutional |
| Newsreader + Manrope | calm journalism |
| Cormorant Garamond + Figtree | heritage, fine (not for small text) |
| Space Grotesk + Manrope | technical, data |
| Sora + Figtree | digital product |
Numbers/code: JetBrains Mono. Install fonts before opening the PPTX; script output does not embed them. For other computers also export PDF, or use `theme_overrides: {head: Georgia, body: Verdana}`.
Avoid trial-licensed fonts in shared work.

System fonts are fine and required when a campus or client template asks for them (e.g. Times New Roman for a thesis). What to avoid is using them by default without deciding.

## Scale (pt)
| Element | Projected deck 960×540 | Reading deck | A4 | A3 poster |
|---|---|---|---|---|
| Cover title | 44–64 | 40–48 | 40–58 | 70–110 |
| Page title | 24–30 | 20–26 | 22–28 | — |
| Body | 14–18 | 11–13 | 9.5–11 | 14–18 |
| KPI | 44–72 | 28–44 | 24–36 | 40–80 |
| Notes/source | 9–10 | 8–9 | 7–8 | 9–11 |

Leading: headings 1.0–1.15; body 1.35–1.55. Tracking: large headings −1 to −2%; capital labels +8 to +16%. Line length 45–75 characters. At most 2 font families and 4 sizes per page.

## Color
- Roles: `bg, surface, ink, muted, accent, accent2, dark, highlight` (see `assets/themes.json`).
- Roughly 60 neutral : 30 structure : 10 accent.
- Text contrast ≥4.5:1 (large text ≥3:1). `python scripts/themes.py`.
- `highlight` for dark backgrounds and ornaments; not for small text on light.
- Data: categorical ≤5 colors; sequential one hue; diverging two hues with a neutral middle (ColorBrewer).
- Meaning: good green, bad red. Decide "good" from meaning, not from plus or minus; always add a sign or word.
- Gradients: 2–3 stops of neighboring hues; on surfaces, not on text.

## New theme
Copy an entry in `assets/themes.json`, take colors from the context (site photo, map, client identity), run `themes.py`. `motif`: contour, arc, blocks, stripes, dots, bar, rule.
