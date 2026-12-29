# Visual kit: covers, maps, charts and diagrams

Code: `scripts/cover_kit.py`, `scripts/map_kit.py`, `scripts/chart_kit.py`, on the same `Page` and `Palette`
as `consult_kit.py`. Examples: `scripts/visual_kit_examples.py`. Previews: `assets/gallery/visual_covers.jpg`,
`visual_covers_a4.jpg`, `visual_maps.jpg`, `visual_charts.jpg`. They are starting points: recombine, resize, recolour, or write new
parts when none fits. Do not reuse an example's words or numbers.

## How to choose (do this before drawing)

1. Write the message of the page in one sentence.
2. Name what the reader must do: rank, compare, see change, see share, locate, follow, decide.
3. Look at the data: how many items, how many variables, is there location, is there time.
4. Pick the plainest form that answers it. Add one emphasis (highlight, callout or note).
5. Fit it to the design already in use: same palette roles, type, corner radius, shadow strength.
6. Render, look, and change the form if the message is not visible in three seconds.

When two forms work, show the user both in small size and say which one you recommend and why.

## Covers

| Situation | Start from |
|---|---|
| Strong photo with a calm side or sky | `full_bleed` |
| Photo busy on one side, long title | `diagonal` |
| Formal report, photo of modest quality | `window` |
| Detailed photo, title must stay readable | `card` (light or dark) |
| Annual or institutional report, A4 | `band` |
| Several places or events | `collage` |
| One-word theme, campaign feel | `big_word` |
| No usable photo | colour blocks + `pattern`, or a map as the artwork |

Rules: one sans family; title 2 to 4 times the subtitle; at most 3 lines; margins about 6% of the width.
Scrim fades smoothly and only where text sits, so the photo stays visible. One shadow direction. Check the
focal point after cropping (`focus=(x, y)`). Use the user's photos or openly licensed ones and keep the credit.

## Maps

| Question | Technique |
|---|---|
| Which areas are high or low (rates) | `choropleth` |
| How many (counts) | `bubbles` or `spikes`; dramatic single message: `extrude` |
| Where exactly are cases | `points`, `hexbin`, `heat`, `dot_density` |
| Which type is each area | `categorical` |
| Two variables together | `bivariate` |
| Change over years | `small_multiples` with the same breaks |
| Movement or connection | `flows`, `route` |
| Service reach | `buffers` (straight-line; say so) |
| Draw the eye to a place | `highlight`, `callout`, `lens` |

Annotation: callout leader is one elbow line ending in a small point; labels have a white halo and no box;
north arrow and scale bar have no box. Use rates, not counts, in a choropleth. Real basemap or satellite:
`underlay(image, bounds)` or `scripts/peta_dasar.py` (reference 26). Keep natural colours for water and
hazard. State source and year. Never invent boundaries or coordinates.

## Charts

| Reader's question | Function |
|---|---|
| Who is biggest | `bars`, `lollipop` |
| Before against after | `dumbbell`, `slope` |
| How it changed | `lines` (with `note`), `columns_grouped` |
| Above or below a reference | `diverging` |
| Share of a whole | `donut` (up to 5), `waffle`, `treemap` |
| Parts per category | `columns_grouped(stacked=True)` |
| Pattern across two categories | `heatmap` |
| Relationship, priority | `scatter` with `quadrants` |
| What makes up a change | `waterfall` |
| Target attainment | `bullet`, `gauge` |
| Drop-off between stages | `funnel` |
| Profile across criteria | `radar` (up to 3 series) |

Concepts: `timeline`, `cycle`, `hub`, `pyramid`, `tree`, `venn`; process and merge shapes are in `consult_kit`.
Bars start at zero. Sort unless order has meaning. Label values directly; avoid a legend when labels fit.

## Harmony

Primary colour marks the message, neutral grey carries the rest, accent appears once. Gradients stay within
one hue family. Shadows only on things that sit above the page (photo, card, callout, lifted map). Vary page
layouts across a deck; do not put every exhibit in a box.

## PPTX

Text with class `t` stays editable; shapes and photos are baked into the slide picture. For shapes that must
stay editable use the pptx builders (`build_dense.py`, `build_studio.py`).
