# Flexible workflow: asking, mixing styles, revising

What the user wants beats every default in this skill (themes, templates, anti-slop, ratios). What stays: no invented data, readable text, nothing overlapping.

## 1. Ask before working
Check the conversation, files and references first. Ask only what is missing **and** changes the result, in one message, at most 4 items, each answerable with "you choose".
- **Content/data** missing or conflicting (figures, sources, manuscript version).
- **Form**: type, page count, file format.
- **Color**: e.g. "cool, warm, bright, soft, dark luxury, institutional colors, or free".
- **Mood and density**: e.g. "clean, editorial, technical, bold; airy or dense".

Example: *"Before I start: (1) which colors: fresh and bright, soft, or elegant dark? (2) dense or airy? 'You choose' is fine."*

Start right away when direction is clear, the user says anything goes, or the request is a specific revision. Small changeable things: decide and say so in one line. Do not ask twice. A visual form (`scripts/form_gaya.py`) only when the user wants to choose visually.

## 2. Mix styles, do not repeat
Themes, templates and examples are ingredients, not moulds. For new work compose a recipe from these axes.

| Axis | Example choices |
|---|---|
| Composition | horizontal band, two sides, one full visual, magazine columns, diagonal flow, hub and orbit |
| Containers | open, partial cards, color fields, side panel, thin frames |
| Color | one hue, two opposing hues, neutral + one accent, colors from a photo |
| Type | modern sans, condensed sans, heavy display, serif (only on request) |
| Main visual | map, large chart, diagram, photo, isometric illustration, big number |
| Connectors | block arrows, elbow lines, chevrons, ordered numbers, none |
| Accent | plain, fine contour texture, geometry from the subject, soft shadow |

`python scripts/racik_gaya.py -n 3` proposes distinct recipes; adapt to content and user. Do not reuse the previous recipe unless asked. Within one work colors and type stay consistent; composition, containers and visual form vary with content.

## 3. Containers follow content
Ask per content group: without edges, can the reader still tell what belongs together? If not (equal lists, stages, limits, schedules), add a box or field. If the form already shows it (map, chart, one large sentence), leave it open.

## 4. Revisions
- Record what is liked and rejected each round. Change only what was asked.
- "Too X" means move one step, not flip to the opposite.
- If the user sends their own sketch, follow its content, order, shape meanings and legend; tidy only the layout. Check it against the manuscript and report differences.

## 5. Rejected twice: offer options
When the same point has been rejected twice, stop guessing one version. Make 3 options **for that part only**, differing in composition, container or visual form, not merely color. Label them A, B, C in one image, explain each in a line, recommend one, let the user pick or combine.

## 6. Be economical
- One builder file, one function per page, colors and fonts as variables, so a revision touches one place.
- Edit functions, do not rewrite the work.
- View only changed pages; one full contact sheet before sending.
- Low-resolution option previews; read only the references needed.
