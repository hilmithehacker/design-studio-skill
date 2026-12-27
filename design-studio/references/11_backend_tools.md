# Backends and assets

## ArtCraft (Windows, if installed)
| App | CLI | Port | Flag |
|---|---|---|---|
| DesignCraft | `C:\Program Files\ArtCraft\DesignCraft\designcraft-cli.exe` | 47804 | `--connect` |
| DeckCraft | `C:\Program Files\ArtCraft\DeckCraft\deckcraft-cli.exe` | 47803 | `--connect` |
| FigCraft | `figcraft-cli.exe` | 47800 | `--attach` |

Check the CLI exists and the app is running; tool names change between versions, so read the tool list.
Known traps:
1. Do not pipe Unicode through PowerShell; write UTF-8 `.jsonl` without BOM and redirect through `cmd`:
```powershell
$enc = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($payload, ($lines -join "`n") + "`n", $enc)
cmd /c "`"$cli`" mcp --connect 47804 < `"$payload`""
```
2. `text.select` counts **UTF-8 bytes** (`$enc.GetByteCount($s)`).
3. Set `object.stroke {swatch:"[None]"}` before creating shapes; for one frame pass `ids:["$0.id"]` then reset.
4. `place_image` outside `batch`: background batch → `place_image` → text batch.
5. `render_page` is 0-indexed; render all pages and look at the PNGs.
6. Soft shadow: `object.dropShadow` angle 135, opacity 7–16, distance 2–6, size 6–16. Round corners: `object.cornerOptions`.

## HTML
`build_pages.py` uses CSS `@page`; printing from Chrome: margins None, Background graphics on.

## Canva / Figma / Slides
If the connector exists and the user asks, carry the same decisions (ghost deck, theme, grid) there.

## Assets (check the licence every time)
| Source | Licence |
|---|---|
| lucide.dev | ISC (parts from Feather: MIT) |
| phosphoricons.com, tabler.io/icons, heroicons.com | MIT |
| undraw.co | own licence: free without attribution; no repackaging or AI training |
| storyset.com | free tier usually requires attribution |
| heropatterns.com | CC BY 4.0 (attribution) |
| unsplash.com, pexels.com | own licences; care with faces, brands, property |
| commons.wikimedia.org | per file; often requires attribution |
| OpenStreetMap | ODbL; credit "© OpenStreetMap contributors" |
| Google Fonts | OFL/Apache |

AI-generated photos: label as illustration; never use as evidence of field conditions.
