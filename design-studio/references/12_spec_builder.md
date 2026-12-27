# Spec schema

Quote YAML strings containing commas (inside `[...]`), colons or quote marks. Numbers in `values` use a decimal point; display text follows the language of the work.

## Common
```yaml
theme: atlas-planner
theme_overrides: {accent: "#0055A4"}   # optional
meta: {footer: "Project name", seed: 7}
```

## build_deck.py — `slides:`
Every slide may have `kicker`, `source`, `notes` (speaker notes).

| layout | required | optional |
|---|---|---|
| cover | title | variant (split/bleed/type), subtitle, meta, image |
| agenda | title, items[] | active |
| section | title | number, subtitle |
| statement | quote | by |
| kpi | title, kpis[{value,label}] (3–4) | hero, takeaway |
| chart | title, type (bar/column/line/stacked/donut), categories[], series[{name,values}] | unit, highlight, percent, format, takeaway, takeaway_label |
| waterfall | title, steps[{label,value,total?,display?}] | unit, good (up/down), takeaway |
| table | title, columns[], rows[[]] (≤7 rows) | widths, highlight_row, size, takeaway |
| matrix | title, quadrants[4] (top-left, top-right, bottom-left, bottom-right) | x_axis, y_axis, points[{label,x,y}] (0–1, ≤6) |
| columns | title, columns[{heading,body}] (2–4) | metric, metric_label, highlight |
| process | title, steps[{name}] (3–6) | detail, output |
| timeline | title, periods[], tracks[{name,bars[{start,end,label}]}] (≤5) | bars.key |
| image | title, image | body, side, kicker |
| closing | title | actions[] (≤4), meta |

## build_pages.py — `size: A4|A3|A4L`, `pages:`
| type | content |
|---|---|
| cover | title; variant (field/split/type/foto), kicker, subtitle, meta, year, image |
| toc | items[{title,note,page}]; title, kicker |
| chapter | title; number, subtitle |
| content | title; kicker, lead, kpis[], body[], image, alt, chart{caption,categories,values,highlight,labels}, table{columns,rows}, callout, source |
| poster | title; image, kicker, subtitle, kpis[], meta |
| back | title; subtitle, meta |

One `content` = one page; text does not flow automatically. If warned about overflow, split the page.
