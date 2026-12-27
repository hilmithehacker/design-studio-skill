# design-studio

Skill untuk Claude (dan agen AI lain yang membaca `SKILL.md`): membuat slide, laporan, sampul, poster, infografis, carousel, diagram, dan peta. Instruksi ditulis dalam Bahasa Indonesia.

## Pasang
- **claude.ai:** zip folder `design-studio`, lalu unggah di halaman pengaturan Skills (ketersediaan bergantung pada akun).
- **Claude Code:** salin folder `design-studio` ke `~/.claude/skills/`.

```bash
git clone https://github.com/hilmithehacker/design-studio-skill
cp -r design-studio-skill/design-studio ~/.claude/skills/
```

## Kebutuhan (hanya bila menjalankan skrip)
```bash
pip install python-pptx pyyaml pillow playwright lxml numpy
playwright install chromium
```
Paket opsional tercantum di `design-studio/SKILL.md`.

## Isi
| Folder | Isi |
| --- | --- |
| `SKILL.md` | alur kerja utama |
| `references/` | panduan, dibaca sesuai kebutuhan |
| `scripts/` | pembuat PPTX, PDF, diagram, peta, dan pemeriksa |
| `assets/` | font, template brief, spec contoh, galeri |

## Lisensi
Kode dan dokumen: MIT (`LICENSE`). Font di `design-studio/assets/fonts/` memakai SIL Open Font License, teks lisensinya ada di folder yang sama. Data GeoJSON contoh bersifat fiktif.
