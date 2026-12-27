# Alat, mesin, dan tema

Baca saat mulai membangun karya; ambil bagian yang perlu saja.

Daftar isi: Mesin visual lengkap (cover, chart, peta, template, aset) · Hasil kaya (carousel, poster, deck padat) · Peta komik, carousel foto, diagram konsep, infografis proses · Panah dan konektor · Gaya, diagram, sampul, dan peta · Pilih backend · Pilih tema

## Mesin visual lengkap (cover, chart, peta, template, aset)

- Cover: `burst orbit cut port iso mosaic year notch glass`.
- Blok tambahan: `bubbles radial discs mosaic cards milestones hub waffle pictogram dumbbell lollipop radar treemap heatgrid waterfall scatter popyramid flow nav sitemap`. Skema tiap blok ada di docstring `scripts/visuals.py` dan `scripts/maps.py`.
- Peta `sitemap`: lapisan area (kategori), garis, titik/gelembung/ikon, kartu data bergaris penunjuk, legenda, skala.
- Look: `--look flat|soft|outline|glass`.
- Template: `python scripts/templates.py list`; `python scripts/templates.py new eksekutif diagnosis -o spec.yaml`. Di halaman: `template: auto` atau nama tata letak, dan `mirror: x|y|xy`.
- Variasi: `python scripts/variants.py spec.yaml -o varian -n 6` lalu tunjukkan `pratinjau.jpg` agar pengguna memilih.
- Aset open source: `python scripts/assets.py icon|photo|commons|boundary|osm` (perlu internet). Baca `references/16_sumber_aset.md`.
- Contoh hasil: `assets/gallery/visual_lengkap.jpg`, `assets/gallery/variasi.jpg`.
- Pemanis (ornamen, bayangan, garis, gradien, font): baca `references/15_ornamen_efek.md` sebelum mendekorasi.

Angka `[x]` dan data pada resep hanyalah penanda: ganti dengan data pengguna, jangan diisi karangan.

## Hasil kaya (carousel, poster, deck padat)

Kalau pengguna minta tidak flat, padat, berornamen, bermain foto/gradien, atau seperti postingan
profesional, pakai jalur HTML: baca `references/21_editorial_web.md`, lalu
`python3 scripts/demo_web.py -o keluar/ --foto foto.jpg`. Hasilnya PNG dan PPTX berteks asli.
Jalur python-pptx di bawah dipakai kalau semua bentuk harus bisa diedit.

## Peta komik, carousel foto, diagram konsep, infografis proses

Untuk peta bercerita, konten Instagram, poster, diagram konsep, atau infografis alur: baca `references/20_gaya_dari_referensi.md` (8 gaya + resep), lalu pakai `scripts/studio.py`.

```bash
python scripts/demo_studio.py --foto foto.jpg -o demo.pptx                      # 4 pola siap ubah
python scripts/satelit.py --bbox 110.30 -7.02 110.45 -6.92 -o citra.png          # citra Sentinel-2 terbuka
```

Foto sebagai latar: nada warna disatukan dengan palet, gradasi transparan halus di belakang teks, foto tetap terbaca, kredit dicantumkan.

## Panah dan konektor

Sebelum menggambar alur, baca `references/22_panah_konektor.md` dan pakai `scripts/panah.py` (16 bentuk A-P). Ukuran panah mengikuti objeknya, bentuk divariasikan menurut hubungan isi, dan tiap bentuk tidak boleh menyiratkan hubungan yang tidak ada.

## Gaya, diagram, sampul, dan peta

Tema = warna. **Gaya** = cara halaman disusun. Pilih keduanya; baca `references/17_gaya_diagram_peta.md`.

- `gaya:` di spec atau per halaman: `modern` (bento), `clean` (tanpa box, garis tegas), `editorial` (serif, kolom), `swiss`, `panel` / `majalah` (panel narasi samping), `blok` (bidang warna), `garis`, `kaca`, atau `campur` (bergantian). CLI: `--gaya`.
- Deck panjang: ganti gaya 2–4 kali; jangan memakai susunan sama di dua halaman berurutan.
- Padat berarti lengkap: tiap halaman punya temuan (judul), bukti (visual), dan arti (`takeaway`). Isi ruang kosong dengan data atau diagram yang menjawab pertanyaan lanjutan, bukan hiasan.
- Peta harus menyatakan temuan: `storymap`, `multiples`, `flowmap`.
- Halaman konsultan klasik: `layout: klasik` + `slide: {layout: matrix|waterfall|table|...}`.
- Contoh lengkap: `assets/specs/multi_gaya.yaml`.
- Paparan akademik (`head: akademik`, `logo:`, sampul `style: bersih`, diagram `input_inti`): contoh `assets/specs/akademik.yaml`; judul lugas, satu keluarga warna + satu warna makna.
- Diagram metode/riset (`pasangan_risiko penampang desain_batas cv_spasial tangga_model ukur_variabel`): contoh `assets/specs/metode_campur.yaml`.

## Pilih backend

| Kebutuhan | Pakai |
|---|---|
| **Padat, berwarna, banyak visual** (default untuk deck, dasbor, poster, laporan tahunan, profil) | `scripts/build_dense.py` → `.pptx` ukuran 16:9/A4/A1, semua bentuk bisa diedit → `references/14_komposisi_padat.md` |
| Deck lapang/minimalis, satu pesan besar per slide | `scripts/build_deck.py` → `.pptx` |
| Laporan naratif panjang A4/A3 | `scripts/build_pages.py` → PDF (+HTML) |
| Aplikasi DesignCraft/DeckCraft terbuka di Windows | MCP ArtCraft, lihat `references/11_backend_tools.md` |
| Sesi punya artifact Slides/Docs/Design dan pengguna tidak minta berkas | tipe artifact itu; panduan skill ini tetap berlaku |
| Pengguna memberi template | ikuti templatenya; skill ini hanya mengisi celah |

```bash
python scripts/themes.py                                   # daftar + audit kontras 36 tema
python scripts/build_dense.py spec.yaml -o deck.pptx       # contoh: assets/specs/deck_padat|poster_pwk|laporan_padat.yaml
python scripts/build_deck.py spec.yaml -o deck.pptx        # --theme x  --seed n
python scripts/qa_check.py deck.pptx --sheet qa.png        # lalu LIHAT qa.png
python scripts/build_pages.py spec.yaml -o laporan.pdf     # --html-only bila tanpa playwright
```
Format spec: `references/12_spec_builder.md`. Contoh siap jalan: `assets/specs/`. Script adalah titik mulai: bila desain menuntut komposisi yang belum ada, tambahkan layout baru atau tulis kode khusus, jangan memaksakan isi ke layout yang salah.

Sebelum merancang halaman padat, lihat `assets/gallery/*.jpg` sebagai patokan kerapatan, warna, dan proporsi.

## Pilih tema

| Konteks | Tema |
|---|---|
| Konsultan, strategi, board | `obsidian-crimson`, `navy-advisory` |
| Paparan pemerintah, musrenbang | `teknokrat-nusantara` |
| PWK, tata ruang, studio | `atlas-planner`, `cobalt-civic` |
| Banjir, pesisir, iklim | `pesisir-monsoon` |
| ESG / heritage / sosial | `mangrove-esg`, `terracotta-warisan`, `sakura-lembut` |
| Skripsi, sidang | `mono-akademik` |
| Startup, dashboard, gelap | `venture-electric`, `night-data` |
| Poster, portofolio, editorial | `bauhaus-swiss`, `newsprint-editorial` |
| Padat berwarna (korporat, konferensi, annual report) | `consult-ink`, `emerald-summit`, `cobalt-annual`, `azure-industrial`, `maroon-report`, `tangerine-board`, `crimson-exec` |
| Poster studio PWK | `studio-prisma` |

Warna bisa diganti lewat `theme_overrides` (mis. warna kampus/klien); jalankan audit kontras sesudahnya. Jangan meniru logo atau identitas resmi lembaga yang bukan milik pengguna.
