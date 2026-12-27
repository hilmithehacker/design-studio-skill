# Mixing open and boxed layouts, explanatory diagrams, revising

All boxes feels stiff; no boxes at all merges content and is hard to read. Decide per content group, not by quota.

## When to frame
| Use a card or shadow | Leave open |
|---|---|
| Two to four options compared as equals | maps, large charts, illustrations |
| One object that must stand out: formula, conclusion, criteria | tables (thin rules suffice) |
| Different kinds of content that would merge without edges | flows or diagrams with their own shape |
| | short icon lists |

No quota of boxed pages. Avoid two consecutive pages with the same arrangement. In specs: `box: false` / `style: plain` for open, `box: true` + `style: card` for framed.

## Color and decoration
- Three color families, single-color dark-to-light gradients used on covers, block headers, bars, flows and page numbers. Content background white or very pale tint.
- Real things keep natural colors (blue water, brown soil) even when the theme differs.
- Icons mark things that need distinguishing, not every line.

## Explanatory diagrams beat text cards
If a concept has a shape, draw the shape. In `scripts/diagram_metode.py` (example: `assets/specs/research_methods.yaml`):

| type | for |
|---|---|
| `pasangan_risiko` | two equal objects and the gap in value |
| `penampang` | a physical process in cross-section (soil, water) |
| `desain_batas` | comparison across a boundary |
| `cv_spasial` | random vs spatially blocked data splits |
| `tangga_model` | methods from simple to complex |
| `ukur_variabel` | how a variable is measured from the unit of observation |

All are schematics: add a `note` "Illustration" or "Schematic" so they are not read as results.

## Revising a partly liked deck
1. Record what was praised and rejected in **every** round; a new request does not cancel old ones.
2. Change containers, keep visuals. "Too boxy" means fewer unnecessary frames, not removing all frames or diagrams.
3. "Combine two versions" means picking per page the clearer one.
4. When reusing old pages, **re-check every figure, study count, schedule and citation** against the latest manuscript.
5. Internal test numbers stay out of a proposal deck; restricted data appear only in aggregate.
6. Look at every rendered page: covered titles, colliding labels, holes left by removed cards.

## Proposal seminar and defense
- Follow the manuscript's chapter order and put a chapter marker above each title.
- **Method is asked about most**: give it about 35–40% of pages. Example order: research flow, data and variables, model, testing, reading results, credibility checks, outputs.
- A proposal has no results yet: example curves and points are always labelled illustrative.
- If pages exceed the limit, say which can move to the appendix.

## Academic cover
Elegant means few elements: identity, presentation type, full official title, name, supervisor, **one** visual. Drop keyword tags, glass panels, decorative lines and extra map labels. Light left for text, dark right for the visual → `style: bersih` on the cover page.

## Proposal page titles
Plain titles naming the content work better than teasers.

| Overdone | Natural |
|---|---|
| Risk should be readable in land prices | Effect of risk on land prices |
| Nobody has tested all of this at once | Position relative to earlier studies |
| Does the price jump right at the line? | Price test at the hazard-zone boundary |

Put findings or explanation in the subtitle. For consulting decks with results, conclusion titles still apply.

## Page header
`head: akademik` + `logo:` in the spec: chapter marker (`kicker`), number and logo in a shadowed circle gather top right; title takes top left. Keep markers short ("Ch. IV · Objective 2").

## Relationship diagrams must connect
Several groups influencing one variable: use `input_inti`. Every line starts at a panel edge and ends with an arrowhead at the circle edge; no dangling lines. The most important panel must not be the smallest or palest.

## Holding back color
One main family (a few tints) for structure, **one** meaning color (e.g. coral) only for hazard or loss. If two series become alike after reducing colors, give the meaning color back to one series. Check on the whole deck's contact sheet, not page by page.
