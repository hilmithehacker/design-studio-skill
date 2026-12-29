# Design Studio Skill (`design-studio`)

An all-purpose **editorial & visual design skill** for Claude and any AI agent that supports `SKILL.md`. Built to produce publication-grade **presentations (PPTX), long-form reports (PDF/HTML), covers, posters, infographics, social carousels, research diagrams, and GIS/satellite maps**—without the generic "AI-generated" look.

> **Language:** `SKILL.md`, the reference guides, briefs, templates and sample specs are in English. Some script comments and terminal messages are still in Indonesian. Output follows whatever language you ask for.

---

## Visual Showcase

Selected examples generated with `design-studio` (`assets/gallery/`):

<table>
  <tr>
    <td align="center" width="50%">
      <img src="design-studio/assets/gallery/showcase.jpg" width="420" alt="Photos, satellite & boundaries" /><br />
      <sub><b>Photos, satellite & boundaries</b>: a four-page area profile built from one YAML file</sub>
    </td>
    <td align="center" width="50%">
      <img src="design-studio/assets/gallery/poster.jpg" width="420" alt="Studio & planning posters" /><br />
      <sub><b>Studio & planning posters</b>: dense single-sheet layouts</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="design-studio/assets/gallery/deck.jpg" width="420" alt="Consulting & data-dense decks" /><br />
      <sub><b>Consulting & data-dense decks</b>: editable PPTX with maps, KPIs and roadmaps</sub>
    </td>
    <td align="center" width="50%">
      <img src="design-studio/assets/gallery/visuals.jpg" width="420" alt="Covers, infographics & maps" /><br />
      <sub><b>Covers, infographics & maps</b>: cover styles, charts and thematic maps</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="design-studio/assets/gallery/multi_style.jpg" width="420" alt="Mixed page styles" /><br />
      <sub><b>Mixed page styles</b>: different layouts inside one deck</sub>
    </td>
    <td align="center" width="50%">
      <img src="design-studio/assets/gallery/report.jpg" width="420" alt="Long-form reports" /><br />
      <sub><b>Long-form reports</b>: covers and dense summary pages</sub>
    </td>
  </tr>
</table>

Also in the gallery: [`arrows.jpg`](design-studio/assets/gallery/arrows.jpg) (16 connector shapes) and [`themes.jpg`](design-studio/assets/gallery/themes.jpg) (36 color themes).

The showcase uses a Sentinel-2 image of Semarang, Central Java boundaries and Wikimedia Commons photos. Advice and programs written on those pages are illustrative.

---

## Studio Templates (maps, charts, diagrams)

Ten dense 16:9 page types driven by one YAML file: cover with extruded 3D map, map dashboard, trend, framework, isometric map layers, sankey flow, priority matrix, roadmap, budget treemap and photo story. They render to PNG and to a PPTX whose text stays editable (shapes and charts are part of the background picture).

<img src="design-studio/assets/gallery/studio.jpg" width="860" alt="Ten studio template pages" />

```bash
python design-studio/scripts/build_studio.py design-studio/assets/specs/studio_semarang.yaml -o out --pptx out/deck.pptx --theme pesisir-monsoon
```

Ready-made output is in [`examples/studio/`](examples/studio/).

---

## Composable consulting decks

A design language for decks, not a fixed template: dense pages to be read, clean pages to be presented, any palette. Parts in `scripts/consult_kit.py`, judgement in `references/28_consulting_craft.md`. All content below is invented.

![Dense pages](design-studio/assets/gallery/kit_dense.jpg)

![Clean pages](design-studio/assets/gallery/kit_clean.jpg)

```bash
cd design-studio/scripts && python consult_examples.py out/
```

## Visual kit: covers, maps, charts

Composable parts for image covers (7 starting layouts, landscape and portrait), annotated and creative maps, and charts and concept diagrams. `references/29_visual_kit.md` tells the agent which form suits which question. All data below is invented and the region is fictional; photo credits are printed on the covers.

![Cover layouts](design-studio/assets/gallery/visual_covers.jpg)

![A4 covers](design-studio/assets/gallery/visual_covers_a4.jpg)

![Map techniques](design-studio/assets/gallery/visual_maps.jpg)

![Charts and diagrams](design-studio/assets/gallery/visual_charts.jpg)

```bash
cd design-studio/scripts && python visual_kit_examples.py out/
```

## Consulting Pages (long titles, narrative, real maps and photos)

![Consulting pages](design-studio/assets/gallery/consulting.jpg)

A 17-page case study of coastal exposure in Semarang: action titles written as findings, narrative columns, numbered exhibits, satellite, elevation and land cover maps computed from open data, and licensed photographs.

```bash
cd design-studio/scripts
python geodata.py        # optional: refetch Sentinel-2, Copernicus DEM, WorldCover
python build_consult.py -o out/ --pptx deck.pptx
```

Data: contains modified Copernicus Sentinel data (2019, 2026); Copernicus DEM © DLR e.V. and Airbus DS, via EU/ESA; ESA WorldCover 2021 (CC BY 4.0); geoBoundaries (CC BY 3.0 IGO). Photo credits are on each page.

Text stays editable in PowerPoint; maps and charts are part of the page image. Recommendations and scoring are illustrative judgements, not an adopted plan. See [examples/consulting](examples/consulting/). All earlier designs are kept in the [style library](examples/library/).

## Key Features

- **Multiple Output Backends:**
  - **Dense, Editable PPTX (`build_dense.py`):** Great for consulting decks, executive dashboards, annual reports, and A1/A4 studio posters where every shape and text box stays editable in PowerPoint.
  - **Minimalist Executive PPTX (`build_deck.py`):** Clean, airy slides with one clear takeaway per slide.
  - **Long-Form Reports (`build_pages.py`):** Multi-page A4/A3 HTML-to-PDF reports via Playwright.
  - **Rich Editorial Web-to-PPTX (`web_render.py`, `demo_web.py`):** Builds ornate HTML/CSS posters and social carousels and exports them to crisp PNGs and editable-text PPTX.
- **36 Curated Color Themes + Contrast Audit (`themes.json`, `themes.py`):** Ready-to-use palettes for consulting (`obsidian-crimson`, `navy-advisory`), public policy (`teknokrat-nusantara`), urban planning/GIS (`atlas-planner`, `cobalt-civic`, `studio-prisma`), climate/coastal (`pesisir-monsoon`), ESG (`mangrove-esg`), academia (`mono-akademik`), startups (`venture-electric`, `night-data`), and editorial print (`bauhaus-swiss`, `newsprint-editorial`).
- **20+ Data & Visual Blocks (`visuals.py`, `diagrams.py`, `diagram_metode.py`):** Covers, `bubbles`, `radial`, `discs`, `mosaic`, `cards`, `milestones`, `hub`, `waffle`, `pictogram`, `dumbbell`, `lollipop`, `radar`, `treemap`, `heatgrid`, `waterfall`, `scatter`, `popyramid`, `flow`, `nav`, and research-method diagrams.
- **Built-in GIS, Thematic Maps & Satellite Imagery (`maps.py`, `storymap.py`, `satelit.py`):** Supports choropleths, story maps, small multiples, flow maps (with legends, scale bars, and sources), standardized basemap thematic maps (`peta_dasar.py`), plus open **Sentinel-2** satellite image acquisition by bounding box.
- **Automated Visual QA (`qa_check.py`, `slop_check.py`, `cek_pdf.py`):** Renders contact sheets of every page/slide to catch text overflow, overlapping elements, low contrast, and generic AI clichés.
- **Open-Source Assets & Bundled Fonts (`assets.py`, `assets/fonts/`):** Fetches open icons, photos, boundaries, and OSM features, paired with bundled SIL OFL fonts (Inter, Plus Jakarta Sans, Poppins, Playfair Display, Lora, Space Grotesk, Oswald, DM Sans, and more).

---

## Installation

```bash
git clone https://github.com/hilmithehacker/design-studio-skill.git
cd design-studio-skill
python install.py            # or: python install.py claude codex antigravity gemini
pip install -r design-studio/requirements.txt && playwright install chromium   # only to run the scripts
```

| Agent | How it loads the skill |
| --- | --- |
| Claude Code | `~/.claude/skills/design-studio/` |
| Codex | `~/.agents/skills/design-studio/` |
| Antigravity | `~/.gemini/config/skills/design-studio/` (CLI: `~/.gemini/antigravity-cli/skills/`) |
| Gemini CLI | `~/.gemini/skills/design-studio/` |
| Claude.ai | Zip the `design-studio/` folder and upload it in the Skills settings |
| ChatGPT | Skills → Create → Upload from your computer, with the same zip (availability depends on your plan) |
| Any other agent | Open this repo and point it to `AGENTS.md`, or ask it to read `design-studio/SKILL.md` first |

Results still differ between models. The skill gives them the same process and the same checks.

---

## Quick Start (Running the Scripts Directly)

If you want to run the Python builders yourself:

### 1. Install Dependencies
```bash
# Core packages
pip install python-pptx pyyaml pillow playwright lxml numpy
playwright install chromium

# Optional packages (depending on which scripts you use)
pip install svgelements python-docx pdfplumber rasterio opencv-python-headless pyproj
```
- `svgelements` → `scripts/assets.py` (SVG/icon handling)
- `python-docx` → `scripts/slop_check.py` (Word document checks)
- `pdfplumber` → `scripts/cek_pdf.py` (PDF inspection)
- `rasterio` → `scripts/satelit.py` (Sentinel-2 imagery)
- `opencv-python-headless`, `pyproj` → `scripts/web_fx.py`
- `shapely`, `pyproj` → `scripts/peta_dasar.py` (needs network access to the basemap tile service)
- **Optional CLI tools:** LibreOffice (`soffice`) and Poppler (`pdftoppm`) for rendering `.pptx`/`.pdf` QA contact sheets.

### 2. Example Commands
```bash
# List all 36 themes and run a contrast check
python design-studio/scripts/themes.py

# List available templates and scaffold a new YAML spec
python design-studio/scripts/templates.py list
python design-studio/scripts/templates.py new executive diagnosis -o spec.yaml

# Build the photo + satellite + map showcase
python design-studio/scripts/build_dense.py design-studio/assets/specs/showcase_semarang.yaml -o showcase.pptx

# Build a data-dense PPTX from a sample spec
python design-studio/scripts/build_dense.py design-studio/assets/specs/dense_deck.yaml -o deck.pptx

# Build a minimalist deck with a specific theme
python design-studio/scripts/build_deck.py design-studio/assets/specs/sample_deck.yaml -o deck_min.pptx --theme navy-advisory

# Generate 6 style variations to preview before choosing
python design-studio/scripts/variants.py design-studio/assets/specs/sample_deck.yaml -o variants -n 6

# Build a long-form A4 PDF report (or use --html-only without Playwright)
python design-studio/scripts/build_pages.py design-studio/assets/specs/sample_report.yaml -o report.pdf

# Fetch open Sentinel-2 satellite imagery for a bounding box
python design-studio/scripts/satelit.py --bbox 110.30 -7.02 110.45 -6.92 -o satellite.png

# Thematic maps on a basemap (spec format in the script docstring)
python design-studio/scripts/peta_dasar.py spec.json -o maps/

# Run visual QA and generate a contact sheet PNG
python design-studio/scripts/qa_check.py deck.pptx --sheet qa.png
```

---

## Repository Structure

```text
design-studio-skill/
├── AGENTS.md / GEMINI.md      # Entry point for agents without skill loading
├── install.py                 # Installs the skill for each agent
├── LICENSE
├── README.md
└── design-studio/
    ├── SKILL.md                 # Core workflow & agent instructions
    ├── references/              # 29 modular reference guides (loaded on demand)
    ├── scripts/                 # 41 Python scripts (PPTX/PDF builders, maps, diagrams, QA)
    └── assets/
        ├── briefs/              # 6 brief templates (consulting, gov, pitch, report, poster, academic)
        ├── fonts/               # Bundled SIL OFL fonts + individual license files
        ├── form/                # Interactive HTML style picker (pilih_gaya.html)
        ├── gallery/             # 8 visual output previews shown above
        ├── specs/               # 12 ready-to-run YAML specs and GeoJSON samples
        ├── icons.json           # Icon catalog
        └── themes.json          # 36 color theme definitions
```

### Reference Guides (`design-studio/references/`)
| Topic | Guides |
| --- | --- |
| **Workflow & Copywriting** | `00_tools_and_index.md`, `01_consulting_narrative.md`, `07_copywriting.md`, `10_qa.md`, `18_anti_ai_slop.md`, `23_flexible_workflow.md`, `25_color_cover_maps_revisions.md`, `27_deck_review_lessons.md`, `28_consulting_craft.md` |
| **Visuals, Color & Layout** | `02_charts_diagrams.md`, `03_typography_color.md`, `04_layout_principles.md`, `08_art_direction.md`, `15_ornaments_effects.md`, `19_open_vs_boxed.md`, `22_arrows_connectors.md` |
| **Document Formats** | `05_format_playbook.md`, `13_editorial_blueprint.md`, `14_dense_composition.md`, `20_styles_from_references.md`, `21_editorial_web.md` |
| **Maps & Spatial Planning** | `06_government_planning.md`, `17_styles_diagrams_maps.md`, `26_basemap_maps.md` |
| **Technical & Assets** | `09_inspiration_sources.md`, `11_backend_tools.md`, `12_spec_builder.md`, `16_asset_sources.md` |

---

## License

- **Code & Documentation:** MIT License ([LICENSE](LICENSE))
- **Fonts (`design-studio/assets/fonts/`):** SIL Open Font License (OFL) — individual license files are included in the `fonts/` folder.
- **Sample data:** most example figures and the "coastal district" GeoJSON are fictional and for demonstration only.

### Credits for the example assets (`design-studio/assets/examples/`)

These files are **not** covered by the MIT license. They keep their own terms; CC BY-SA photos require attribution and share-alike.

| File | Author | License |
| --- | --- | --- |
| [tugu](https://commons.wikimedia.org/wiki/File:Becak_Tugu_Muda_Semarang_Central_Java.jpg) | Midori | CC BY-SA 3.0 |
| [blenduk](https://commons.wikimedia.org/wiki/File:Exterior_of_Blenduk_Church,_Semarang,_2014-06-18.jpg) | Crisco 1492 | CC BY-SA 3.0 |
| [kotalama](https://commons.wikimedia.org/wiki/File:Kota_Lama,_Semarang,_Central_Java.jpg) | siska maria eviline | CC BY 2.0 |
| [oldtown1](https://commons.wikimedia.org/wiki/File:Old_Town_Semarang_Indonesia_1.jpg) | Philip Nalangan | CC BY 4.0 |
| [oldtown2](https://commons.wikimedia.org/wiki/File:Old_Town_Semarang_Indonesia_2.jpg) | Philip Nalangan | CC BY 4.0 |
| [city](https://commons.wikimedia.org/wiki/File:Semarang_dari_Kalimanjawa_Cafe_View_01.jpg) | Dare2Leap | CC BY-SA 4.0 |
| [city2](https://commons.wikimedia.org/wiki/File:Semarang_dari_Kalimanjawa_Cafe_View_02.jpg) | Dare2Leap | CC BY-SA 4.0 |
| [hills](https://commons.wikimedia.org/wiki/File:Sunrise,_Bandungan,_Semarang_Regency,_2014-10-01.jpg) | Crisco 1492 | CC BY-SA 4.0 |
| [becak](https://commons.wikimedia.org/wiki/File:Tukang_Becak_di_Kota_Lama_Semarang.jpg) | @centraljawa | CC BY-SA 4.0 |

- **Satellite image (`s2_semarang.jpg`):** Contains modified Copernicus Sentinel data 2026.
- **Boundaries (`centraljava_adm2.geojson`):** BPS / WFP / OCHA via [geoBoundaries](https://www.geoboundaries.org) (IDN ADM2), CC BY 3.0 IGO. Areas are computed from the geometry and are not official figures.
