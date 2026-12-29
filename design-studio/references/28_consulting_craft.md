# Consulting craft: composing dense and clean decks

A design language distilled from decks that went through many rounds of page-by-page review. It is a way of composing, not a template. Colours, fonts, header, page count and layouts change with the user's content and taste; the judgement below is what stays.

Parts: `scripts/consult_kit.py`. Examples with invented content: `scripts/consult_examples.py`, sheets `assets/gallery/kit_dense.jpg` and `kit_clean.jpg`.

## Contents
1. Choose a density · 2. Page anatomy · 3. Compose from the relationship · 4. Shapes, boxes, arrows · 5. Diagrams · 6. Space and alignment · 7. Colour and type · 8. Data, maps, tables · 9. Vary on purpose · 10. Review each page

## 1. Choose a density

| | Dense (read, like a consulting report) | Clean (presented aloud) |
|---|---|---|
| Use when | reviewers read it, an appendix, a proposal they will study | a seminar, pitch or defence with a speaker |
| Title | full finding with implication, 2 lines, about 29 px | shorter finding, 1-2 lines, about 33 px |
| Page | 3-5 exhibits, labelled, narrative beside them | 1 main visual plus 1-2 supports |
| Headings | filled tab label plus thin rule | coloured text, no rule |
| Smallest text | 13-14 px on 1600x900 | 15-16 px, key content 18-28 px |
| Nav | icons and a bar over each section | text with one underline |

Dense is not crowded: every block still has a heading, a reason and air around it. When a user says "simpler", move to clean by cutting words and exhibits, not by shrinking type. Keep the earlier version so they can return to it.

## 2. Page anatomy

Fixed on every content page: section nav (top left), running label (top right), finding title, content area, source line, page number, one solid base strip. Same positions everywhere so only the content moves.

- Margins about 48 px at the sides; nothing sits against the bottom edge (footer text baseline at least 25 px up).
- Content starts about 30 px under the title and ends about 30-60 px above the footer. A large empty band at the bottom means the layout is not finished: enlarge the main exhibit or the gaps, do not add filler.
- The source line names real sources only. Leave out "this proposal" and similar self-references when the user asks.

## 3. Compose from the relationship

Ask what relation the content has, then pick. Combine two or three on a dense page.

| Relation | Compositions that work |
|---|---|
| Steps or objectives | chevron band over aligned columns; numbered rail; thick block arrows between circles |
| Parallel cases (literature, options) | equal columns with the same rows inside ("known" / "still open"), closed by one conclusion bar |
| Column leads to column | wide flat triangle (`wedge`) between the two, no connector line |
| Drivers to one outcome | two stacks facing a central circle, thick arrows in, small up/down triangles for expected direction |
| Several parts form one quantity | fading ribbons that merge into a formula panel |
| Process with decisions | swimlanes, diamond, rounded terminals for outputs, dashed loop back |
| Place | large map beside facts, or a row of maps with one frame and legend style |
| Numbers | charts on top, table below, two or three large figures as the takeaway |
| Time | gantt with pointed bars and current month filled; dated chevron strip |
| Principles or theories | 2x3 outline cards: name, plain meaning, "used for" with double chevron |

Mix open and boxed: a block of text with a rule or a number needs no box. Use a box when it groups, contrasts or marks a result. A page where everything is a card reads as generated.

## 4. Shapes, boxes, arrows

Boxes
- Corners nearly square (2 px). Round only circles, number badges and end-of-flow terminals.
- Three weights, no more: solid fill (results, headers), soft tint (grouping), white with hairline border (content). Shadow only on solid results and lifted cards, soft and low.
- No coloured stripes on box edges. No very dark or muddy gradients; keep gradients within one hue.

Arrows: choose by job, keep one family per page
| Job | Part |
|---|---|
| step to step, few items | `block_arrow` (short, thick, sharp) |
| column to column | `wedge`, wide and shallow |
| phases with titles inside | `chevrons` |
| real process with branches | `elbow` thin orthogonal line, small solid head |
| many into one | `ribbons` |

- Size arrows to what they link: a block arrow about 30-55 px long; a wedge about 40-60% of the box width and 16-24 px deep. Too big shouts, too small looks like an accident.
- No round dot ends. No lines that stop short, cross text or bend for no reason. Align arrows to box centres; equal gaps give equal arrows.
- More elaborate connectors: `scripts/panah.py` and `references/22_arrows_connectors.md`.
- A tone lighter than the boxes keeps arrows from competing with the content.

## 5. Diagrams

- Draw on a grid: same node size in a row, same step between columns, one reading direction.
- Lane label on the left (icon, name, one line), outputs on the right as terminals.
- Shape carries meaning: rectangle step, diamond decision, rounded terminal output, dashed check. Show a legend only if the audience needs it.
- Label branches ("yes", "no: next model") next to the line, never on it.
- A concept curve is drawn large with its zero line, threshold mark and the quantity of interest labelled on the curve; mark it "illustration" if it is not a result.
- Explain a formula with a worked example in three boxes (now, operation, result).

## 6. Space and alignment

- Column grid: decide the columns first (3 x 488 px or 2 x 744 px with 16-20 px gutters) and align headings, boxes and arrows to them.
- Rows across columns share a baseline, so the eye can compare sideways.
- Spacing inside a group is smaller than between groups.
- Give the main exhibit at least 40% of the content area.
- Centre text in solid bars and nodes; left-align paragraphs and lists. Right-align numbers in tables.
- Balance: if one side is heavy, move a figure or a conclusion to the other, not an ornament.

## 7. Colour and type

- Four roles only: primary (main thread, conclusions), secondary, neutral, accent used rarely (current item, one highlight). Same role on every page; same element, same colour.
- Three parallel items take primary, secondary, neutral in that order everywhere.
- Offer 2-4 palettes on a real page before settling. The palette is a parameter: nothing in this style depends on red or any other hue.
- One sans family for titles and body (Plus Jakarta Sans in the kit); contrast by weight and size, not by a second decorative face.
- Maps keep natural map colours (water blue, hazard ramps), not the deck palette.

## 8. Data, maps, tables

- Charts have values on the bars and units in the heading; no gridlines needed.
- Tables: filled header, zebra rows, one highlighted total.
- Maps: basemap, one extent for the set, halo labels without boxes, north arrow and scale without boxes, legend under the map (`references/26_basemap_maps.md`).
- Describe conditions neutrally on context pages; limits of the data belong in the method or the notes.
- Never invent numbers. Never carry data from one user's project into another's example.

## 9. Vary on purpose

Before building, decide these axes from the brief, and do not default to the example's choices: density; palette roles; nav style; heading style; open-to-boxed ratio; arrow family; the visual anchor (map, photo, diagram, number); cover idea (real photo, 3D or map render, or quiet geometry). Across one deck, no two neighbouring pages share a layout. When the content does not fit any row in section 3, invent a composition and keep sections 4-7.

The kit covers common moves only. Write new SVG or HTML for anything else (`Page.draw`, `Page.add`); do not bend content to fit a function.

## 10. Review each page

Render, look at every page, and answer:
1. Does the title state the finding, and does the page prove it?
2. Is anything crowded, tiny, or floating in empty space?
3. Do edges, baselines and arrow centres line up?
4. Is every box, arrow and ornament doing a job?
5. Are colour roles the same as on the other pages?
6. Is the wording plain and short, with units and sources?
7. Would a designer spot it as generated (identical cards, random accents, slogan titles)?

Fix, render again, and change only what was asked when revising.
