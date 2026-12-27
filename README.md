# Design Studio Skill (`design-studio`)

Skill / plugin desain editorial & visual serbaguna untuk **Claude** dan agen AI lain yang mendukung format `SKILL.md`. Dirancang untuk menghasilkan **presentasi (PPTX), laporan panjang (PDF/HTML), sampul, poster, infografis, carousel media sosial, diagram metode/riset, serta peta spasial & citra satelit** dengan standar tipografi, komposisi, dan *visual QA* setara desainer profesional—tanpa tampilan generik ala AI (*anti-AI slop*).

> Seluruh instruksi agen, panduan tata letak, dan *copywriting* ditulis dalam **Bahasa Indonesia** (dan tetap mendukung keluaran dalam bahasa apa pun sesuai permintaan pengguna).

---

## Fitur Utama

- **Multi-Format Output (Editable PPTX, PDF, & HTML):**
  - **PPTX Padat & Berwarna** (`scripts/build_dense.py`): deck konsultan, dasbor eksekutif, poster studio (16:9 / A4 / A1), dan laporan tahunan dengan seluruh elemen tetap bisa diedit di PowerPoint.
  - **PPTX Minimalis / Eksekutif** (`scripts/build_deck.py`): satu pesan utama per slide dengan ruang napas lega.
  - **Laporan Naratif A4/A3** (`scripts/build_pages.py`): HTML → PDF siap cetak via Playwright.
  - **Editorial Web-to-PPTX** (`scripts/web_render.py`, `scripts/demo_web.py`): carousel, poster berornamen, dan komposisi kaya berbasis HTML/CSS yang dikonversi menjadi PNG & PPTX berteks asli.
- **36 Tema Warna + Audit Kontras** (`assets/themes.json`, `scripts/themes.py`):
  - Mencakup konteks konsultan (`obsidian-crimson`, `navy-advisory`), pemerintahan/Bappenas (`teknokrat-nusantara`), PWK/tata ruang (`atlas-planner`, `cobalt-civic`, `studio-prisma`), pesisir/iklim (`pesisir-monsoon`), ESG (`mangrove-esg`), akademik (`mono-akademik`), startup/data (`venture-electric`, `night-data`), editorial/poster (`bauhaus-swiss`, `newsprint-editorial`), dan lainnya.
- **9+ Gaya Tata Letak & Generator Variasi** (`scripts/racik_gaya.py`, `scripts/variants.py`, `scripts/templates.py`):
  - Mendukung gaya `modern` (bento), `clean`, `editorial`, `swiss`, `panel`/`majalah`, `blok`, `garis`, `kaca`, dan `campur` (bergantian otomatis pada deck panjang).
- **20+ Blok Visual & Diagram Spesialis** (`scripts/visuals.py`, `scripts/diagrams.py`, `scripts/diagram_metode.py`, `scripts/panah.py`):
  - Cover (`burst`, `orbit`, `cut`, `port`, `iso`, `mosaic`, `year`, `notch`, `glass`), chart/visual (`bubbles`, `radial`, `discs`, `mosaic`, `cards`, `milestones`, `hub`, `waffle`, `pictogram`, `dumbbell`, `lollipop`, `radar`, `treemap`, `heatgrid`, `waterfall`, `scatter`, `popyramid`, `flow`, `nav`), diagram riset/metode, serta 16 jenis panah & konektor (A–P).
- **Mode Spasial, Peta, & Citra Satelit** (`scripts/maps.py`, `scripts/storymap.py`, `scripts/satelit.py`):
  - Mendukung peta tematik (`sitemap`, `storymap`, `multiples`, `flowmap`) lengkap dengan legenda, skala, dan sumber data, serta akuisisi citra satelit **Sentinel-2** terbuka berdasarkan *bounding box*.
- **Otomatisasi QA & Anti-AI-Slop** (`scripts/qa_check.py`, `scripts/slop_check.py`, `scripts/cek_pdf.py`):
  - Merender *contact sheet* PNG dari hasil PPTX/PDF untuk inspeksi visual dan mengecek teks meluber, tumpang tindih, kontras warna, serta pola klise AI.
- **Integrasi Aset Open Source & Font Bundled** (`scripts/assets.py`, `assets/fonts/`):
  - Pengambilan ikon, foto, batas wilayah, dan data OSM open-source, serta paket font berlisensi OFL (Inter, Plus Jakarta Sans, Poppins, Playfair Display, Lora, Space Grotesk, Oswald, DM Sans, dll.).

---

## Cara Pasang

### 1. Claude.ai
1. Unduh atau *clone* repositori ini.
2. Kompres folder `design-studio/` menjadi file `.zip`.
3. Unggah melalui halaman **Settings → Skills** di `claude.ai` (ketersediaan fitur bergantung pada paket akun).

### 2. Claude Code / Agen Berbasis `~/.claude/skills`
```bash
git clone https://github.com/hilmithehacker/design-studio-skill.git
cp -r design-studio-skill/design-studio ~/.claude/skills/
```

### 3. Antigravity / Agen dengan Workspace Skills
Salin folder `design-studio/` ke direktori skills agen Anda (misalnya `~/.agents/skills/design-studio/`). Agen akan otomatis membaca `design-studio/SKILL.md` saat Anda meminta pembuatan atau perapian slide, laporan, poster, infografis, atau peta.

---

## Kebutuhan Sistem (Hanya Jika Menjalankan Skrip Python)

```bash
# Paket inti
pip install python-pptx pyyaml pillow playwright lxml numpy
playwright install chromium

# Paket opsional (sesuai skrip yang dipakai)
pip install svgelements python-docx pdfplumber rasterio opencv-python-headless pyproj
```

**Catatan paket opsional:**
- `svgelements` → `scripts/assets.py` (konversi SVG/ikon)
- `python-docx` → `scripts/slop_check.py` (audit dokumen Word)
- `pdfplumber` → `scripts/cek_pdf.py` (inspeksi PDF)
- `rasterio` → `scripts/satelit.py` (pengolahan citra Sentinel-2)
- `opencv-python-headless`, `pyproj` → `scripts/web_fx.py`
- **Program eksternal opsional:** LibreOffice (`soffice`) dan Poppler (`pdftoppm`) untuk merender *contact sheet* QA dari `.pptx`/`.pdf`.

---

## Panduan Cepat & Contoh Perintah

```bash
# 1. Lihat daftar 36 tema & audit kontrasnya
python design-studio/scripts/themes.py

# 2. Lihat daftar template & buat spec YAML baru
python design-studio/scripts/templates.py list
python design-studio/scripts/templates.py new eksekutif diagnosis -o spec.yaml

# 3. Bangun PPTX padat dari spec YAML contoh
python design-studio/scripts/build_dense.py design-studio/assets/specs/deck_padat.yaml -o deck.pptx

# 4. Bangun PPTX minimalis dengan tema & seed tertentu
python design-studio/scripts/build_deck.py design-studio/assets/specs/contoh_deck.yaml -o deck_min.pptx --theme navy-advisory

# 5. Hasilkan beberapa variasi gaya untuk dipilih pengguna
python design-studio/scripts/variants.py design-studio/assets/specs/contoh_deck.yaml -o varian -n 6

# 6. Bangun laporan panjang A4 ke PDF (atau --html-only tanpa Playwright)
python design-studio/scripts/build_pages.py design-studio/assets/specs/contoh_laporan.yaml -o laporan.pdf

# 7. Ambil citra satelit Sentinel-2 terbuka berdasarkan bbox
python design-studio/scripts/satelit.py --bbox 110.30 -7.02 110.45 -6.92 -o citra.png

# 8. Jalankan QA visual (menghasilkan contact sheet PNG untuk dicek)
python design-studio/scripts/qa_check.py deck.pptx --sheet qa.png
```

---

## Struktur Repositori

```text
design-studio-skill/
├── LICENSE
├── README.md
└── design-studio/
    ├── SKILL.md                 # Instruksi utama & alur kerja agen
    ├── references/              # 24 panduan referensi modular (dibaca sesuai kebutuhan)
    ├── scripts/                 # 36 skrip Python (builder PPTX/PDF, peta, diagram, QA)
    └── assets/
        ├── briefs/              # 6 template brief (deck konsultan, pemerintah, pitch, laporan, poster, tugas)
        ├── fonts/               # Font SIL OFL siap pakai + file lisensi masing-masing
        ├── form/                # Form HTML pemilih gaya interaktif (pilih_gaya.html)
        ├── gallery/             # 8 gambar contoh hasil (deck, poster, multi_gaya, peta, variasi, dll.)
        ├── specs/               # 11 contoh spec YAML & GeoJSON siap jalan
        ├── icons.json           # Katalog ikon
        └── themes.json          # Definisi 36 tema warna
```

### Ringkasan Daftar Referensi (`design-studio/references/`)
| Kategori | Berkas |
| --- | --- |
| **Alur & Copywriting** | `00_alat_dan_indeks.md`, `01_narasi_konsultan.md`, `07_copywriting_id.md`, `10_qa.md`, `18_anti_ai_slop.md`, `23_alur_fleksibel.md` |
| **Bentuk, Warna, & Gaya** | `02_chart_diagram.md`, `03_tipografi_warna.md`, `04_prinsip_tata_letak.md`, `08_natural_berjiwa.md`, `15_ornamen_efek.md`, `19_campur_terbuka_dan_kotak.md`, `22_panah_konektor.md` |
| **Format Dokumen** | `05_playbook_format.md`, `13_blueprint_editorial_rinci.md`, `14_komposisi_padat.md`, `20_gaya_dari_referensi.md`, `21_editorial_web.md` |
| **Peta & Perencanaan** | `06_perencanaan_pemerintah.md`, `17_gaya_diagram_peta.md` |
| **Teknis & Aset** | `09_referensi_inspirasi.md`, `11_backend_tools.md`, `12_spec_builder.md`, `16_sumber_aset.md` |

---

## Lisensi

- **Kode & Dokumentasi:** MIT License ([LICENSE](LICENSE))
- **Font (`design-studio/assets/fonts/`):** SIL Open Font License (OFL) — file lisensi tiap font tersedia di dalam folder `fonts/`.
- **Data Spasial Contoh:** File GeoJSON contoh di `design-studio/assets/specs/` bersifat fiktif untuk demonstrasi.
