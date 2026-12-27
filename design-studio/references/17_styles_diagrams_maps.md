# Page styles, diagrams, covers, maps

## Styles (`gaya:`)
| gaya | header | containers | good for |
|---|---|---|---|
| modern | title + marker | cards (bento) | dashboards, summaries |
| clean | title + rule | no boxes | consulting, government, defense |
| editorial | centred serif | ruled columns | studies, data essays |
| swiss | dark left panel | black bars | roadmaps, frameworks |
| panel | dark left panel | no boxes | one message + support |
| majalah (magazine) | dark right panel | thin fields | area stories |
| blok (blocks) | color band | tight color fields | policy options |
| garis (lines) | centred title | line boxes | academic, print |
| kaca (glass) | centred title | glass cards | visions, area design |

Page keys: `kicker, subtitle, takeaway, label_takeaway, source`. Side panels also take `points: [..]`, `stat: [number, note]`.
A block with `box: true` forces a card, `box: false` forces none.

## Diagrams (block `type`)
| type | keys | question answered |
|---|---|---|
| venn | sets [[title,body]] 2–3, center | what overlaps? |
| fishbone | effect, bones [[category,[causes]]] | what causes it? |
| iceberg | above [..], below [..] | symptoms vs roots |
| flywheel | steps [[title,body]], center | which loop reinforces? |
| pyramid | levels [[title,body]] | what comes first? |
| matrix2x2 | axes, quads (4), points [[label,x,y]] 0–100, focus | where do options sit? |
| swimlane | lanes, steps [[lane,column,label]] | who does what? |
| stairs | steps [[label,title,body,icon?]] | how does it progress? |
| journey | stages [[name,score 1–5,note]] | what is the user experience? |
| isostack | layers [[title,body]] | which data are stacked? (schematic) |
| beforeafter | names, rows [[aspect,before,after]] | what changes? |
| chevrons | phases [[name,time,[items]]] | phase order |
| scene | kind coast/city/hills/topo/streets/sunset, caption | mood (illustration, not data) |

Scores, point positions and flows come from data or a stated judgement; never invented.

## Covers (`layout: cover, style:`)
Centred: `center, typo` (+`word`), `band` (+`align`). Right: `right`, `mapart` (+`align: left|center|right`). Magazine: `masthead` (+`masthead, teasers`). Others: `burst, orbit, cut, port, iso, mosaic, year, notch, glass`.
`photo:` replaces the illustration. Use real licensed photos when available (see 16_asset_sources.md).

## Maps
- `storymap`: `geojson|data, value, name, unit, label, classes, top, rank, notes {name: sentence}`. Quantile classes, numbered highlights, ranking and finding sentences are computed from the data.
- `multiples`: `fields [[field,title]]`, to compare patterns.
- `flowmap`: `nodes {name:[lon,lat]}`, `flows [[from,to,value]]`.
- `sitemap`: layered points, lines and areas with annotation cards (15_ornaments_effects.md).
Maps use a simple layout projection; for official analytical maps (UTM, coordinate grid) build in QGIS and insert the image. Always cite data source and year.
`fictional_region` and `sample_villages` are fictional data.
