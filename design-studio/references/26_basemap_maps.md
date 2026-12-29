# Thematic maps on a basemap

Read when a page shows one or more maps of a real area. Script: `scripts/peta_dasar.py` (spec format in its docstring).

## One standard for every map in a set
- Same boundary file, same frame size, same padding, so scale and position match across pages.
- The whole study area is inside the frame. Widen the frame; never crop a boundary.
- Same basemap for all maps. Default Esri World Topographic (natural water and road colours). Use imagery only when land cover is the point.
- Boundaries in three weights: study area (thickest, white casing), district (medium), village (thin).
- Label one administrative level only, usually the district: plain bold text with a white outline, no label box.
- North arrow and scale bar sit on the map without boxes, in the same corner on every map.
- Legend goes just under its map, in the same position on every map.

## Colour
Map colours follow cartographic convention, not the deck palette: water and flooding in blue, hazard intensity yellow to dark red, land value in its usual yellow-orange-red ramp or the colours of the source document. The deck palette stays on headings, tables and frames.

## Data
- Draw from the original layers. Recolouring or cropping a finished map image is a last resort.
- Keep "preliminary" or "class" wording when a layer has no documented period or unit; do not print its numbers.
- Point locations from restricted data (transactions, households, patients): ask before plotting, show no attributes, and say in the reply that the page shows locations and should not be shared widely.

## Basemap pitfalls
- Look at the render. Some tile services return tiles stamped "API key required" (seen with CARTO); switch service.
- Print the provider credit on the source line. Respect each service's terms; do not bulk download from openstreetmap.org.
- No network: say so and use a flat background instead of inventing geography.
