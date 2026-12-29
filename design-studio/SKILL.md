---
name: "design-studio"
description: General-purpose design studio for any field. Use whenever the user wants to create or improve slides, presentations, reports, proposals, covers, posters, infographics, social carousels, diagrams, charts, maps or portfolios, including when the result should look tidy, engaging and not AI-made, even if the word "design" is never used. Use for any visual or document design request, in any field and language.
---

# Design Studio

For any field and language: business, education, research, marketing, government, community, personal. Order of work: **message → structure → visual form → style → check**. Reply in the user's language.

## Any agent, same quality

This skill works in any assistant that can read these files. Quality comes from following the flow and checking the result, so adapt the tools, not the standard.

- **Paths** are relative to the folder that holds this file. Run commands from there, or use full paths.
- **Read before building**: this file, then `references/10_qa.md`, `references/18_anti_ai_slop.md` and the one or two references for the format. Do not rely on memory of the skill.
- **Can run code**: install `requirements.txt`, start from a script or template, render, and look at every page.
- **Cannot run code**: give the outline, page-by-page layout, palette and type sizes, or HTML/SVG the user can open. Say that nothing was rendered.
- **Cannot view images**: run `scripts/qa_check.py` where possible and tell the user which visual checks are still open.
- **No question tool or file sending**: ask in plain text and give the file paths.
- Before handing over, score the work with the self-critique in `references/10_qa.md` and fix what scores below 4.

## Style library

For consulting, proposal, research, defence or report-like decks, compose with the craft in `references/28_consulting_craft.md`: two densities (dense to be read, clean to be presented), parts in `scripts/consult_kit.py`, invented examples in `scripts/consult_examples.py` (sheets `assets/gallery/kit_dense.jpg`, `kit_clean.jpg`). Treat the examples as moves to learn from, not layouts to copy: choose palette, density and composition from the user's content.

When real maps and photos lead the story, the geo consulting builder (`scripts/build_consult.py`, sheet `assets/gallery/style_geo_consulting.jpg`) is the starting point. A user's own template always wins. Other past designs: `references/24_style_library.md`.

## Visual kit (covers, maps, charts)

Before choosing any cover, map, chart or diagram, read `references/29_visual_kit.md`: it maps the message and data to a form, so pick deliberately instead of defaulting to the same one. Parts: `scripts/cover_kit.py` (photo covers), `scripts/map_kit.py` (annotated and creative maps), `scripts/chart_kit.py` (charts and concept diagrams). Previews: `assets/gallery/visual_*.jpg`.

## Consulting pages: for dense decks that need argument, not only visuals

- The title is a finding with its implication.
- Every page carries narrative text beside the exhibits: what it shows, why it matters, what it cannot show.
- Label sections with a short heading, give units, and put a source line on every page.
- Prefer real maps (`scripts/geodata.py`, `scripts/peta_dasar.py`) and licensed photos. Label judgement and proposals as such.
- Change the layout from page to page; do not repeat one grid.

`build_consult.py` page functions contain sample regional text and figures: copy the file and rewrite every sentence for the user's data.

## Studio templates: the first choice for visual, map and data heavy 16:9 decks

`scripts/build_studio.py` + `assets/specs/studio_semarang.yaml` give ten ready page types (`cover`, `map_dashboard`, `trend`, `framework`, `layers`, `flows`, `priority`, `roadmap`, `budget`, `photo_story`). Copy the spec, replace the data and pick pages; `--theme` changes colors, `--pptx` writes a deck with editable text. Preview: `assets/gallery/studio.jpg`. Charts and shapes are baked into the slide picture, so use `build_dense.py` when every shape must stay editable. Mark any figure that is not real as illustrative. New page types go in `build_studio.py` using the components in `scripts/viz.py`.

## Start here

The skill is flexible: what the user wants beats defaults, templates and examples. Details: `references/23_flexible_workflow.md`.

1. **Ask first** when data, color, mood or format is unclear and would change the result: one message, at most 4 items, each may be answered "you choose". If the direction is clear, or the revision is specific, start.
2. **Mix a new style** for each piece (`scripts/racik_gaya.py`); do not repeat the same look.
3. **Revise** only what was asked; "too X" means move one step.
4. **Rejected twice** on the same point: show 3 clearly different options for that part.
5. **Be economical**: edit page by page, render only what changed.

## Writing voice

Natural and restrained, like a consultant explaining to a client. Applies to the work and to replies unless the user asks otherwise.
- State the finding or decision first, then the evidence, then what it means.
- Plain, specific titles. No superlatives ("revolutionary", "best"), slogans or teaser lines.
- Claims match the evidence; separate fact, estimate and advice.
- Short sentences, everyday words; technical terms only if the audience uses them.
Details and examples: `references/07_copywriting.md`.

## Flow

1. Outline: one message per page.
2. Use sourced data; mark gaps as `[data: …]`. Never invent.
3. Pick the visual form from the content: chart, diagram, photo, icon, illustration, map.
4. Build with the lightest tool that is enough. Tools, themes and references: `references/00_tools_and_index.md`. Read only what you need. A template from the user always comes first.
5. Look at the render: no overflowing or overlapping text, lines connected, clear hierarchy, readable. Checklist: `references/10_qa.md`.

Keep color roles fixed (primary, secondary, tertiary) and gradients within one hue. Avoid generic output: more than 3 color families, decoration without a job, automatic boxes on every page, color stripes on box edges, slogan titles (`references/18_anti_ai_slop.md`). The user's request still comes first.

## Add-on mode: maps and regional planning

Only when the content involves location or the user asks (urban and regional planning, environment, logistics, branch networks, story maps). Available: `scripts/maps.py`, `scripts/storymap.py`, `scripts/satelit.py`, `references/06_government_planning.md`, `references/17_styles_diagrams_maps.md`, `references/20_styles_from_references.md`. Use real location data and include source, scale and legend. For maps of a real area on a basemap, use `scripts/peta_dasar.py` and follow `references/26_basemap_maps.md`: one frame and style for the whole set, natural map colours, halo labels, no boxes around north arrow or scale.

## Examples with real material

`assets/specs/showcase_semarang.yaml` and `showcase_poster.yaml` use real photos, Sentinel-2 imagery and district boundaries from `assets/examples/`. Keep the credits in `assets/examples/credits.json` when reusing them. All other sample specs use fictional data.

## References (read only what you need)

**Workflow and content**
- `references/23_flexible_workflow.md`: asking, mixing styles, revisions, options
- `references/27_deck_review_lessons.md`: proposal and research decks, matching the source document, data pages
- `references/25_color_cover_maps_revisions.md`: color roles, covers, maps, proposal page plan, revision rounds
- `references/00_tools_and_index.md`: script commands, engines, themes
- `references/01_consulting_narrative.md`: story structure
- `references/07_copywriting.md`: titles and voice
- `references/10_qa.md`: checklist
- `references/18_anti_ai_slop.md`: signs of generic output

**Form and style**
- `references/02_charts_diagrams.md`: choosing charts and diagrams
- `references/29_visual_kit.md`: choosing covers, maps, charts; the composable kit
- `references/03_typography_color.md`: type and color
- `references/04_layout_principles.md`: grid and hierarchy
- `references/08_art_direction.md`: art direction
- `references/15_ornaments_effects.md`: ornaments, shadows, gradients
- `references/19_open_vs_boxed.md`: boxed or open, revising decks
- `references/22_arrows_connectors.md`: arrows and connectors
- `references/28_consulting_craft.md`: composing decks, boxes, arrows, diagrams, spatial layout

**By format**
- `references/05_format_playbook.md`: deck, report, cover, poster, CV
- `references/13_editorial_blueprint.md`: page-by-page composition
- `references/14_dense_composition.md`: dense page engine
- `references/20_styles_from_references.md`: carousels, comic maps, infographics
- `references/21_editorial_web.md`: rich output through HTML

**Maps and planning**
- `references/06_government_planning.md`: government and spatial planning decks
- `references/17_styles_diagrams_maps.md`: page styles, diagrams, maps
- `references/26_basemap_maps.md`: standard for thematic maps on a basemap

**Technical**
- `references/09_inspiration_sources.md`: references and data sources
- `references/11_backend_tools.md`: other design tools
- `references/12_spec_builder.md`: YAML spec format
- `references/16_asset_sources.md`: asset sources and licences

## Requirements

Install once, only when running scripts:

```bash
pip install python-pptx pyyaml pillow playwright lxml numpy   # core
playwright install chromium
pip install svgelements python-docx pdfplumber rasterio opencv-python-headless pyproj   # optional
```
Optional per script: `peta_dasar.py` (shapely, pyproj, network access to the tile service), `assets.py` (svgelements), `slop_check.py` on Word files (python-docx), `cek_pdf.py` (pdfplumber), `satelit.py` (rasterio), `web_fx.py` (opencv, pyproj). Extra programs: LibreOffice (`soffice`) and Poppler (`pdftoppm`) for contact sheets.
