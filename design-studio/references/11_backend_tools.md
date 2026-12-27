# Backend dan aset

## ArtCraft (Windows, bila terpasang)
| Aplikasi | CLI | Port | Flag |
|---|---|---|---|
| DesignCraft | `C:\Program Files\ArtCraft\DesignCraft\designcraft-cli.exe` | 47804 | `--connect` |
| DeckCraft | `C:\Program Files\ArtCraft\DeckCraft\deckcraft-cli.exe` | 47803 | `--connect` |
| FigCraft | `figcraft-cli.exe` | 47800 | `--attach` |

Periksa dulu CLI ada dan aplikasi berjalan; nama alat bisa berubah antarversi, baca daftar tool-nya.
Jebakan yang sudah diketahui:
1. Jangan *pipe* Unicode lewat PowerShell; tulis `.jsonl` UTF-8 tanpa BOM lalu alihkan lewat `cmd`:
```powershell
$enc = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($payload, ($lines -join "`n") + "`n", $enc)
cmd /c "`"$cli`" mcp --connect 47804 < `"$payload`""
```
2. `text.select` menghitung **byte UTF-8** (`$enc.GetByteCount($s)`).
3. Set `object.stroke {swatch:"[None]"}` sebelum membuat bentuk; untuk satu bingkai, beri `ids:["$0.id"]` lalu reset.
4. `place_image` di luar `batch`: urutkan batch latar → `place_image` → batch teks.
5. `render_page` berindeks 0; render semua halaman dan lihat PNG-nya.
6. Bayangan halus: `object.dropShadow` angle 135, opacity 7–16, distance 2–6, size 6–16. Sudut lengkung: `object.cornerOptions`.

## HTML
`build_pages.py` memakai CSS `@page`; cetak Chrome: margin None, Background graphics aktif.

## Canva / Figma / Slides
Bila konektornya ada dan pengguna memintanya, bawa keputusan yang sama (ghost deck, tema, grid) ke sana.

## Aset (cek lisensi tiap kali)
| Sumber | Lisensi |
|---|---|
| lucide.dev | ISC (bagian turunan Feather: MIT) |
| phosphoricons.com, tabler.io/icons, heroicons.com | MIT |
| undraw.co | lisensi sendiri: bebas pakai tanpa atribusi; dilarang dikemas ulang atau dipakai melatih AI |
| storyset.com | paket gratis umumnya wajib atribusi |
| heropatterns.com | CC BY 4.0 (atribusi) |
| unsplash.com, pexels.com | lisensi sendiri; hati-hati wajah, merek, properti |
| commons.wikimedia.org | per berkas; sering wajib atribusi |
| OpenStreetMap | ODbL; cantumkan "© kontributor OpenStreetMap" |
| Google Fonts | OFL/Apache |

Foto buatan AI: beri keterangan ilustrasi; jangan dipakai sebagai bukti kondisi lapangan.
