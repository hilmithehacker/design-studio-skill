# Rich editorial output (HTML/CSS): carousels, map posters, dense decks

Use this path when the result should feel like a designer's work: duotone, layered gradients, soft shadows, angled cuts, outline text and mixed weights are far easier in HTML than in python-pptx.

`scripts/web_render.py` (renders PNG + PPTX with real text), `scripts/web_fx.py` (duotone, SVG maps from GeoJSON, imagery aligned with maps, contours, dots), `scripts/demo_web.py` (example). Needs playwright and Chrome/Chromium; imagery maps need pyproj and opencv.

## Page layers (bottom up)
1. Background: duotone photo or imagery for covers; light content pages (white with a faint tint).
2. Cover gradient, direction following the text position.
3. Thin ornament: contours, dot grid, giant number or word at 8–15% opacity or outlined.
4. Content: giant numbers (Anton), shadowed cards, bars, icons in gradient tiles, photo insets.
5. Accents: handwritten note (Caveat) + arrow, sticker or chip, polaroid tape, round numbers.
6. Fine grain (automatic).

## Type
Titles: one sans (Plus Jakarta Sans 800, tight tracking). Emphasize with color, not a switch to italic serif, which reads as AI-made. Fraunces only on request. Numbers: Anton. Notes: Caveat. At most these three roles; one color emphasis per title.

## Density
Each slide: 1 main visual + 2–4 supporting blocks + 1 conclusion or note + source. Fill space with information that answers the next question (comparison, locator map, definition, consequence, step), not ornament. If material is thin, enlarge the visual; never invent.
Smallest text: 11 px on a 1600 canvas (deck), 13 px on 1080 (carousel); body above 15/18 px.

## Light, open at the edges, not all boxes
- Bright saturated colors on a light base; avoid muddy grey mixes.
- Dark only for small highlights (a note balloon, one number card). Deck interiors light; covers may be dark.
- Edge margins: at least 56 px on A3 (1684 px), 64 px on 1600 px decks.
- Box only what needs grouping. Many pages need only big numbers, rules and diagrams.

## Variety between pages
Never the same arrangement twice in a row. Options: map with direct pointers + chart + cause chain; three steps on a wave line + mini charts; tiered flow diagram; radial with round photo; big number + choropleth + bars + donut; metro-line path + data funnel; folded map + complexity ladder + train/test grid; zigzag cards.

## Modern comic map
Sans title top left, light base, pale wavy sea, thematic classes in one bright warm family. Round imagery insets with class outlines, non-crossing leaders (inset on the same side as its location), small number cards, two note balloons, white side panel (headline number as the only strong card, composition, ranking, locator, source), scale, north. Check balloons and legend cover nothing. Numbers computed from the layers.

## Editable text
Add class `t` to text blocks. The PPTX holds a background image + real text boxes; shapes and maps are not editable. Leave italic, gradient or outline text in the image. Install the fonts (Plus Jakarta Sans, Anton, Caveat) on the opening computer. Run the built-in `render` check (text off page or overlapping), then look at the image.

## Visual honesty
Credit photos and imagery. Label schematics and illustrative curves "illustration". Duotone and cropping are fine; adding or removing objects in photos of real events is not.
