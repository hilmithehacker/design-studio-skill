# Dense composition (`build_dense.py`)

Read when the user wants **dense, colorful, visual** output: consulting decks, dashboards, planning briefings, studio posters, annual reports, company profiles, brochures.

Contents: 1. Design DNA · 2. Page recipes · 3. Spec schema · 4. Block catalogue · 5. Cover styles · 6. Themes · 7. Photos, maps, assets

## 1. Design DNA (dense but clear)
- **One strong color family + 1 contrasting accent.** The strong color owns covers, headers and 1–2 panels; the rest is white or pale grey. Impact comes from large solid areas, not many colors.
- **An identity motif** (burst, arc, circle, cut corner) large on covers and dividers, small in logo, header, one panel. One motif per document.
- **Tight bento**: 4–7 blocks per page, even gaps, ≥80% of the grid filled. One dominant block (map, vision house, main chart) at 40–55%.
- **Reading ladder**: conclusion title → big number → chart → detail. Every panel has a short header.
- **Variety**: no two similar blocks side by side; mix numbers, charts, icon lists, diagrams, images.
- **Page rhythm**: alternate `head: clean` and `head: band`; add `divider` in long decks.
- **Dense is not small**: smallest text 8–9 pt. If it does not fit, cut words or split the page.
- Learn proportion and color from the user's references; do not copy logos, brands, photos or exact layouts.

## 2. Page recipes (12×8 grid, `at: [col, row, width, height]`)
| Purpose | Arrangement |
|---|---|
| Area conditions | `map` [0,0,8,8] · 2 `kpi` [8,0,2,2][10,0,2,2] · `chart barh` [8,2,4,3] · `progress` [8,5,4,3] |
| Performance dashboard | 4 `kpi` [_,0,3,2] · `chart line` [0,2,5,3] · `chart donut` [5,2,4,3] · `gauge` [9,2,3,3] · `table` [0,5,9,3] · `quote` [9,5,3,3] |
| Diagnosis | `tree` [0,0,7,5] · `heat` [7,0,5,5] · `items cols:3 boxed` [0,5,12,3] |
| Concept | `house` [0,0,8,8] · `cycle` [8,0,4,5] · `tags` [8,5,4,3] |
| Roadmap | `chevrons` [0,0,12,3] · `timeline` [0,3,7,5] · `gantt` [7,3,5,5] |
| Decision | `matrix` [0,0,5,5] · `funnel` [5,0,3,5] · `stats` [8,0,4,5] · `items boxed:color` [0,5,9,3] · `people` [9,5,3,3] |
| A1 poster (12×16) | photo or imagery on top · photo row · `map` + `chart` · `house` + `iso` · programs, table, targets |
| A4 report (6×12) | 3 `kpi` → wide `chart` → `gauge` + `donut` → `progress` + `photo` → `quote` |

## 3. Spec schema
```yaml
theme: consult-ink          # see themes.json
size: "16:9"                # A4, A4L, A3, A2, A1, "4:5"
org: Organisation name
theme_overrides: {accent: "#0A6FB4"}   # optional; audit contrast afterwards
pages:
- {layout: cover, style: port, title: ..., subtitle: ..., meta: ..., photo: photo.jpg}
- {layout: toc, title: ..., lead: ..., items: [[title, page, note]]}
- layout: bento             # default
  kicker: ...; title: conclusion sentence; subtitle: ...; source: "Source: ..."
  head: clean | band
  grid: [12, 8]
  blocks: [{type: ..., at: [c,r,w,h], ...}]
- {layout: divider, number: "02", title: ..., subtitle: ...}
- {layout: closing, title: ..., subtitle: ..., contacts: [[icon, text]]}
- {layout: poster, title, subtitle, team, source, grid: [12,16], blocks: [...]}
```
(Write each key on its own line; `;` above only condenses.) `notes:` becomes speaker notes. Photo and GeoJSON paths are relative to the spec file.

Common block options: `title`, `icon`, `style: card|dark|accent|tint|outline|plain`, `deco: burst|rings|dots|waves|stripes|arc`.

## 4. Block catalogue
| type | keys |
|---|---|
| `kpi` | label, value (string), delta, good, spark [..], icon |
| `stats` | items [[value, label, icon?]], vertical |
| `chart` | kind bar/barh/line/area/stacked/stacked100/donut; categories; values or series [{name,values}]; highlight; center; insight; fmt |
| `gauge` | items [[percent, label]] |
| `progress` | items [[label, value, icon?]], max, fmt |
| `items` | items [[title, body, icon?]], cols, boxed: true/color |
| `text` / `quote` | lead, body / text, by |
| `people` / `tags` | items [[name, role, photo?]] / items [..] |
| `table` | rows, widths; cells `ball:0-4`, `high/medium/low[:label]` |
| `heat` / `matrix` | n, points [[likelihood, impact]] / quads[4], points [[x,y,name]] 0–1 |
| `chevrons` | phases [[name, time, [items]]] |
| `timeline` / `gantt` | items [[year, title, body]] / periods, rows [[name, start, end]], now |
| `cycle` / `funnel` | items [[label, icon]], center / items [[label, value]] |
| `house` | vision, mission, pillars [[title, body, icon]], base |
| `tree` | root, branches [[name, [leaves]]] |
| `map` | geojson, value, name, unit, legend, classes, labels, callouts [[name, note]] |
| `iso` / `photo` | n, water, colors / src, tone, caption |

Need another shape: add a function `f(c,x,y,w,h,b)` in `scripts/blocks.py`, register it in `REGISTRY`, use the primitives in `canvas.py` and `ornaments.py`.

## 5. Cover styles
`burst` (solid field + burst + photo) · `orbit` (large circle over photo) · `cut` (cut corner + big year, set `year`) · `port` (full photo + title box + white band) · `iso` (isometric city + large type).

## 6. Themes for dense work
`consult-ink`, `emerald-summit`, `cobalt-annual`, `azure-industrial`, `maroon-report`, `tangerine-board`, `crimson-exec`, `studio-prisma` (planning poster). All older themes work too.

## 7. Photos, maps, assets
- **Photos**: use the user's own, or freely licensed ones (Unsplash, Pexels, Openverse, Wikimedia; check the licence, credit when required). Without `photo` the engine draws an isometric illustration and prints a `CHECK` note: mention that on delivery.
- **Maps**: only from real GeoJSON (the user's or official: BIG, BPS, OSM, geoBoundaries). `assets/specs/fictional_region.geojson` is for samples only. Maps here are compact thematics; full cartography stays in QGIS/ArcGIS and comes in through a `photo` block.
- **Icons**: `assets/icons.json` (109 Lucide icons, ISC), drawn as vector lines. Icon names are Lucide names.
- **Ornaments**: `scripts/ornaments.py` (burst, rings, arcs, dots, waves, lines, chevrons, cut corners, isometric city), all native shapes.
