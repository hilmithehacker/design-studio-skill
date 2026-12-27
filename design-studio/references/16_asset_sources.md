# Open asset sources

Licences apply per file or per set. Check the source page before publishing and keep a `CREDITS.md`.

| Need | Source | Licence | How |
|---|---|---|---|
| Icons (200k+, 100+ sets: tabler, lucide, mdi, ph, maki, temaki) | iconify.design / icon-sets.iconify.design | differs per set | `assets.py icon set:name` |
| Map icons | Maki (`maki:`), Temaki (`temaki:`) via Iconify | check the set | same |
| 3D icons (PNG) | 3dicons.co, github.com/realvjy/3Dicons | CC0 | manual download, use `photo`/`src` |
| 3D models, textures, HDRI | polyhaven.com | CC0 | manual |
| Low-poly 3D assets | kenney.nl | CC0 (check the pack) | manual |
| Illustrations | undraw.co, openpeeps.com | own licence / CC0 | manual (SVG/PNG) |
| Photos | openverse.org | per photo (CC0/BY) | `assets.py photo "words"` |
| Photos and old maps | commons.wikimedia.org | per file | `assets.py commons "words"` |
| Stock photos | unsplash.com, pexels.com | platform licence | manual |
| Administrative boundaries | geoBoundaries (gbOpen) | per boundary (CC BY, ODbL, etc.) | `assets.py boundary IDN ADM2` |
| World boundaries and base maps | naturalearthdata.com | public domain | manual |
| Roads, buildings, POIs | OpenStreetMap | ODbL, attribution required | `assets.py osm highway S,W,N,E` |
| Satellite imagery | Sentinel-2 (Copernicus) | free, credit "Contains modified Copernicus Sentinel data [year]" | `satelit.py --bbox W S E N` |
| Official Indonesian maps | tanahair.indonesia.go.id (BIG) | BIG terms | manual |
| Statistics | bps.go.id, data.go.id, data.worldbank.org | cite source and year | manual |
| Fonts | fonts.google.com | OFL / Apache | install locally |

Line icons (tabler, lucide, ph) come out cleanest; filled sets (e.g. mdi) draw as outlines only.

Rules: mark unofficial boundaries on the map; recognisable people need consent; no institution logos without rights; never present an illustration or render as field documentation.
