# Design Studio Skill (`design-studio`)

An all-purpose **editorial & visual design skill** for Claude and any AI agent that supports `SKILL.md`. Built to produce publication-grade **presentations (PPTX), long-form reports (PDF/HTML), covers, posters, infographics, social carousels, research diagrams, and GIS/satellite maps**—without the generic "AI-generated" look.

> **Note on language:** The internal agent instructions (`SKILL.md` and `references/`) are written in Indonesian, while the tools and workflows work in **any language** you ask for.

---

## Visual Showcase & Example Outputs

All previews below were generated directly by the `design-studio` scripts (`assets/gallery/`):

### 1. Consulting & Data-Dense Slide Decks
Full-bleed covers, spatial choropleths, KPI callouts, driver trees, risk matrices, and roadmaps—all exported as **editable `.pptx`** shapes and text.
![Consulting and data-dense slide deck](design-studio/assets/gallery/deck.jpg)

### 2. Multi-Style Layouts & Visual Variety
Mixes editorial, bento, Swiss grid, glass, and narrative-panel layouts across a single deck so consecutive slides never feel repetitive.
![Multi-style deck layouts](design-studio/assets/gallery/multi_gaya.jpg)

### 3. Covers, Infographics & Thematic Maps
Showcases custom cover engines (`burst`, `orbit`, `cut`, `iso`, `mosaic`, `year`, `glass`), funnel/waffle/radar/scatter charts, and multi-layer thematic maps (`sitemap`).
![Covers, infographics, and thematic maps](design-studio/assets/gallery/visual_lengkap.jpg)

### 4. Studio & Planning Posters (A1 / A4)
High-density single-sheet planning posters combining demographic projections, spatial risk maps, infrastructure gauges, and policy matrices.
![Studio planning poster](design-studio/assets/gallery/poster.jpg)

### 5. Long-Form Reports & Annual Publications
Isometric cover art paired with clean A4/A3 report pages, metric summaries, and structured callouts (`build_pages.py` → PDF/HTML).
![Long-form annual report](design-studio/assets/gallery/laporan.jpg)

### 6. Theme Switching & Layout Variations
Explore **36 built-in color themes** with automatic contrast auditing (`themes.py`) and generate multiple style variations (`variants.py`) before committing to a final direction.

| 36 Built-in Themes (`tema.jpg`) | Layout Variations (`variasi.jpg`) |
| :---: | :---: |
| ![Theme comparison](design-studio/assets/gallery/tema.jpg) | ![Layout variations](design-studio/assets/gallery/variasi.jpg) |

### 7. Connectors & Flow Arrows
16 purpose-built arrow and connector styles (`panah.py`, types A–P) matched to actual data relationships.
![Arrows and connectors](design-studio/assets/gallery/panah.jpg)

---

## Key Features

- **Multiple Output Backends:**
  - **Dense, Editable PPTX (`build_dense.py`):** Great for consulting decks, executive dashboards, annual reports, and A1/A4 studio posters where every shape and text box stays editable in PowerPoint.
  - **Minimalist Executive PPTX (`build_deck.py`):** Clean, airy slides with one clear takeaway per slide.
  - **Long-Form Reports (`build_pages.py`):** Multi-page A4/A3 HTML-to-PDF reports via Playwright.
  - **Rich Editorial Web-to-PPTX (`web_render.py`, `demo_web.py`):** Builds ornate HTML/CSS posters and social carousels and exports them to crisp PNGs and editable-text PPTX.
- **36 Curated Color Themes + Contrast Audit (`themes.json`, `themes.py`):** Ready-to-use palettes for consulting (`obsidian-crimson`, `navy-advisory`), public policy (`teknokrat-nusantara`), urban planning/GIS (`atlas-planner`, `cobalt-civic`, `studio-prisma`), climate/coastal (`pesisir-monsoon`), ESG (`mangrove-esg`), academia (`mono-akademik`), startups (`venture-electric`, `night-data`), and editorial print (`bauhaus-swiss`, `newsprint-editorial`).
- **20+ Data & Visual Blocks (`visuals.py`, `diagrams.py`, `diagram_metode.py`):** Covers, `bubbles`, `radial`, `discs`, `mosaic`, `cards`, `milestones`, `hub`, `waffle`, `pictogram`, `dumbbell`, `lollipop`, `radar`, `treemap`, `heatgrid`, `waterfall`, `scatter`, `popyramid`, `flow`, `nav`, and research-method diagrams.
- **Built-in GIS, Thematic Maps & Satellite Imagery (`maps.py`, `storymap.py`, `satelit.py`):** Supports choropleths, story maps, small multiples, flow maps (with legends, scale bars, and sources), plus open **Sentinel-2** satellite image acquisition by bounding box.
- **Automated Visual QA (`qa_check.py`, `slop_check.py`, `cek_pdf.py`):** Renders contact sheets of every page/slide to catch text overflow, overlapping elements, low contrast, and generic AI clichés.
- **Open-Source Assets & Bundled Fonts (`assets.py`, `assets/fonts/`):** Fetches open icons, photos, boundaries, and OSM features, paired with bundled SIL OFL fonts (Inter, Plus Jakarta Sans, Poppins, Playfair Display, Lora, Space Grotesk, Oswald, DM Sans, and more).

---

## Installation

### Claude.ai
1. Download or clone this repository.
2. Zip the `design-studio/` folder.
3. Upload the `.zip` under **Settings → Skills** in `claude.ai` (availability depends on your plan).

### Claude Code
```bash
git clone https://github.com/hilmithehacker/design-studio-skill.git
cp -r design-studio-skill/design-studio ~/.claude/skills/
```

### Antigravity / Other `SKILL.md`-Compatible Agents
Copy `design-studio/` into your agent's skills directory (for example, `~/.agents/skills/design-studio/`). The agent will automatically pick up `design-studio/SKILL.md` whenever you ask for slides, reports, covers, posters, infographics, diagrams, or maps.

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
- **Optional CLI tools:** LibreOffice (`soffice`) and Poppler (`pdftoppm`) for rendering `.pptx`/`.pdf` QA contact sheets.

### 2. Example Commands
```bash
# List all 36 themes and run a contrast check
python design-studio/scripts/themes.py

# List available templates and scaffold a new YAML spec
python design-studio/scripts/templates.py list
python design-studio/scripts/templates.py new eksekutif diagnosis -o spec.yaml

# Build a data-dense PPTX from a sample spec
python design-studio/scripts/build_dense.py design-studio/assets/specs/deck_padat.yaml -o deck.pptx

# Build a minimalist deck with a specific theme
python design-studio/scripts/build_deck.py design-studio/assets/specs/contoh_deck.yaml -o deck_min.pptx --theme navy-advisory

# Generate 6 style variations to preview before choosing
python design-studio/scripts/variants.py design-studio/assets/specs/contoh_deck.yaml -o variants -n 6

# Build a long-form A4 PDF report (or use --html-only without Playwright)
python design-studio/scripts/build_pages.py design-studio/assets/specs/contoh_laporan.yaml -o report.pdf

# Fetch open Sentinel-2 satellite imagery for a bounding box
python design-studio/scripts/satelit.py --bbox 110.30 -7.02 110.45 -6.92 -o satellite.png

# Run visual QA and generate a contact sheet PNG
python design-studio/scripts/qa_check.py deck.pptx --sheet qa.png
```

---

## Repository Structure

```text
design-studio-skill/
├── LICENSE
├── README.md
└── design-studio/
    ├── SKILL.md                 # Core workflow & agent instructions
    ├── references/              # 24 modular reference guides (loaded on demand)
    ├── scripts/                 # 36 Python scripts (PPTX/PDF builders, maps, diagrams, QA)
    └── assets/
        ├── briefs/              # 6 brief templates (consulting, gov, pitch, report, poster, academic)
        ├── fonts/               # Bundled SIL OFL fonts + individual license files
        ├── form/                # Interactive HTML style picker (pilih_gaya.html)
        ├── gallery/             # 8 visual output previews shown above
        ├── specs/               # 11 ready-to-run YAML & GeoJSON sample specs
        ├── icons.json           # Icon catalog
        └── themes.json          # 36 color theme definitions
```

### Reference Guides (`design-studio/references/`)
| Topic | Guides |
| --- | --- |
| **Workflow & Copywriting** | `00_alat_dan_indeks.md`, `01_narasi_konsultan.md`, `07_copywriting_id.md`, `10_qa.md`, `18_anti_ai_slop.md`, `23_alur_fleksibel.md` |
| **Visuals, Color & Layout** | `02_chart_diagram.md`, `03_tipografi_warna.md`, `04_prinsip_tata_letak.md`, `08_natural_berjiwa.md`, `15_ornamen_efek.md`, `19_campur_terbuka_dan_kotak.md`, `22_panah_konektor.md` |
| **Document Formats** | `05_playbook_format.md`, `13_blueprint_editorial_rinci.md`, `14_komposisi_padat.md`, `20_gaya_dari_referensi.md`, `21_editorial_web.md` |
| **Maps & Spatial Planning** | `06_perencanaan_pemerintah.md`, `17_gaya_diagram_peta.md` |
| **Technical & Assets** | `09_referensi_inspirasi.md`, `11_backend_tools.md`, `12_spec_builder.md`, `16_sumber_aset.md` |

---

## License

- **Code & Documentation:** MIT License ([LICENSE](LICENSE))
- **Fonts (`design-studio/assets/fonts/`):** SIL Open Font License (OFL) — individual license files are included in the `fonts/` folder.
- **Sample Spatial Data:** Example GeoJSON files in `design-studio/assets/specs/` are fictional and provided for demonstration only.
