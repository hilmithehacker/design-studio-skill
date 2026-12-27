# Charts and diagrams

Ask first: **what relationship are you showing?**

| Relationship | Options | Notes | In build_deck |
|---|---|---|---|
| Ranking | sorted horizontal bars | long labels are safe | `chart: bar` + `highlight` |
| Comparison across periods | grouped columns, ≤3 series | | `chart: column` |
| Trend | line; slope chart for 2 points; small multiples beyond 4 series | | `chart: line` |
| Composition | 100% stacked; donut ≤5 slices; waffle; treemap | | `chart: stacked`, `donut` |
| Bridge | waterfall | set `good: down` if a drop is good | `waterfall` |
| Size × share | Marimekko | | custom code |
| Distribution | histogram, boxplot, ridgeline, beeswarm | | matplotlib |
| Correlation | scatter, bubble, heatmap | correlation is not causation | matplotlib |
| Deviation | diverging bars, bullet chart (actual vs target) | | |
| Flow | Sankey, chord, flow map | | |
| Spatial | choropleth (ratios), proportional symbols (counts), dot density, isochrones | | GIS |
| Positioning | 2×2 or 3×3 matrix, perceptual map | axes must mean something | `matrix` |
| Option scoring | score table, Harvey balls ○◔◑◕●, heatmap | show weights | `table` |
| Process | chevrons, swimlane, value chain, funnel, cycle | ≤6 stages | `process` |
| Time | Gantt, swimlane roadmap, milestones | | `timeline` |
| Structure | issue tree, logic model, stakeholder map, org chart | | whiteboard/code |
| Key number | large KPI, one dominant | give a comparison | `kpi` |
| 3–4 pillars | parallel columns + metrics | | `columns` |

## Hygiene
1. Label data directly; a legend only with more than one series.
2. Remove gridlines, borders, 3D, shadows and axes nobody reads.
3. Bars start at zero. Lines need not, if marked.
4. Grey for context, accent for the message. Never rely on color alone (color blindness): add labels or marks.
5. State unit, year and source. Give n for surveys.
6. Avoid dual y-axes; split into two panels.
7. Choropleth: normalize (per capita/per ha), 4–6 classes, name the classification method.
8. Round consistently; note totals that do not reach 100%.

## References
FT Visual Vocabulary, From Data to Viz, Data Viz Project (see file 09).
