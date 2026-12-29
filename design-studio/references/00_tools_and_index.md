# Tools, engines and themes

Read when you start building; take only the part you need.

Contents: full visual engine · rich output · comic maps, photo carousels, concept diagrams, process infographics · arrows · styles, diagrams, covers, maps · choosing a backend · choosing a theme

## Full visual engine (covers, charts, maps, templates, assets)

Composable HTML parts (place anywhere on a page): `cover_kit.py`, `map_kit.py`, `chart_kit.py`; guide `29_visual_kit.md`; examples `python visual_kit_examples.py OUTDIR`.

- Covers: `burst orbit cut port iso mosaic year notch glass`.
- Extra blocks: `bubbles radial discs mosaic cards milestones hub waffle pictogram dumbbell lollipop radar treemap heatgrid waterfall scatter popyramid flow nav sitemap`. Each block's schema is in the docstrings of `scripts/visuals.py` and `scripts/maps.py`.
- `sitemap` map: area layers (categories), lines, points/bubbles/icons, data cards with leader lines, legend, scale.
- Look: `--look flat|soft|outline|glass`.
- Templates: `python scripts/templates.py list`; `python scripts/templates.py new executive diagnosis -o spec.yaml`. Per page: `template: auto` or a layout name, and `mirror: x|y|xy`.
- Variants: `python scripts/variants.py spec.yaml -o variants -n 6`, then show `pratinjau.jpg` so the user can pick.
- Open assets: `python scripts/assets.py icon|photo|commons|boundary|osm` (needs internet). Read `references/16_asset_sources.md`.
- Sample results: `assets/gallery/`.
- Composable consulting parts (dense or clean, any palette): `scripts/consult_kit.py`; examples `python consult_examples.py out/`; how to compose: `references/28_consulting_craft.md`.
- Finishing (ornaments, shadows, lines, gradients, fonts): read `references/15_ornaments_effects.md` before decorating.

`[x]` values and data in recipes are placeholders: replace with the user's data, never with invented figures.

## Rich output (carousels, posters, dense decks)

When the user wants something not flat, dense, ornamented, with photos or gradients, or like a professional post, use the HTML path: read `references/21_editorial_web.md`, then
`python3 scripts/demo_web.py -o out/ --foto photo.jpg`. Output is PNG and PPTX with real text.
Use the python-pptx path below when every shape must stay editable.

## Comic maps, photo carousels, concept diagrams, process infographics

For story maps, Instagram content, posters, concept or flow diagrams: read `references/20_styles_from_references.md` (8 styles with recipes), then use `scripts/studio.py`.

```bash
python scripts/demo_studio.py --foto photo.jpg -o demo.pptx                     # 4 patterns ready to edit
python scripts/satelit.py --bbox 110.30 -7.02 110.45 -6.92 -o imagery.png       # open Sentinel-2 imagery
```

Photo backgrounds: unify the tone with the palette, soft transparent gradient behind text, keep the photo readable, credit it.

## Arrows and connectors

Before drawing a flow, read `references/22_arrows_connectors.md` and use `scripts/panah.py` (16 shapes, A–P). Size arrows to their objects, vary the shape by relationship, and never imply a relationship that does not exist.

## Styles, diagrams, covers and maps

Theme = color. **Style** (`gaya`) = how a page is arranged. Choose both; read `references/17_styles_diagrams_maps.md`.

- `gaya:` in the spec or per page: `modern` (bento), `clean` (no boxes, firm lines), `editorial` (serif, columns), `swiss`, `panel` / `majalah` (side narrative panel), `blok` (color fields), `garis` (lines), `kaca` (glass), or `campur` (alternate). CLI: `--gaya`.
- Long decks: change style 2–4 times; never the same arrangement on two pages in a row.
- Dense means complete: each page has a finding (title), evidence (visual) and meaning (`takeaway`). Fill empty space with data or a diagram that answers the next question, not decoration.
- A map must state a finding: `storymap`, `multiples`, `flowmap`.
- Classic consulting pages: `layout: klasik` + `slide: {layout: matrix|waterfall|table|...}`.
- Full example: `assets/specs/multi_style.yaml`.
- Academic presentation (`head: akademik`, `logo:`, cover `style: bersih`, diagram `input_inti`): `assets/specs/academic.yaml`; plain titles, one color family plus one meaning color.
- Method/research diagrams (`pasangan_risiko penampang desain_batas cv_spasial tangga_model ukur_variabel`): `assets/specs/research_methods.yaml`.

## Choosing a backend

| Need | Use |
|---|---|
| **Dense, colorful, many visuals** (default for decks, dashboards, posters, annual reports, profiles) | `scripts/build_dense.py` → `.pptx` at 16:9/A4/A1, all shapes editable → `references/14_dense_composition.md` |
| Airy/minimal deck, one big message per slide | `scripts/build_deck.py` → `.pptx` |
| Long narrative report A4/A3 | `scripts/build_pages.py` → PDF (+HTML) |
| DesignCraft/DeckCraft app open on Windows | ArtCraft MCP, see `references/11_backend_tools.md` |
| Session offers Slides/Docs/Design artifacts and the user did not ask for a file | that artifact type; this skill's guidance still applies |
| User provides a template | follow it; this skill only fills the gaps |

```bash
python scripts/themes.py                                   # list + contrast audit of 36 themes
python scripts/build_dense.py spec.yaml -o deck.pptx       # e.g. assets/specs/dense_deck|planning_poster|dense_report.yaml
python scripts/build_deck.py spec.yaml -o deck.pptx        # --theme x  --seed n
python scripts/qa_check.py deck.pptx --sheet qa.png        # then LOOK at qa.png
python scripts/build_pages.py spec.yaml -o report.pdf      # --html-only without playwright
```
Spec format: `references/12_spec_builder.md`. Ready examples: `assets/specs/`. Scripts are a starting point: when a design needs a composition that does not exist, add a layout or write custom code instead of forcing content into the wrong one.

## Choosing a theme

| Context | Theme |
|---|---|
| Consulting, strategy, board | `obsidian-crimson`, `navy-advisory` |
| Government briefings, public consultation | `teknokrat-nusantara` |
| Planning, spatial, studio | `atlas-planner`, `cobalt-civic` |
| Flood, coast, climate | `pesisir-monsoon` |
| ESG / heritage / social | `mangrove-esg`, `terracotta-warisan`, `sakura-lembut` |
| Thesis, defense | `mono-akademik` |
| Startup, dashboard, dark | `venture-electric`, `night-data` |
| Poster, portfolio, editorial | `bauhaus-swiss`, `newsprint-editorial` |
| Dense and colorful (corporate, conference, annual report) | `consult-ink`, `emerald-summit`, `cobalt-annual`, `azure-industrial`, `maroon-report`, `tangerine-board`, `crimson-exec` |
| Planning studio poster | `studio-prisma` |

Override colors with `theme_overrides` (campus or client colors), then run the contrast audit. Do not imitate the logo or official identity of an institution that is not the user's.
