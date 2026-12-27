# Komposisi padat (mesin `build_dense.py`)

Baca ini bila pengguna minta hasil **padat, berwarna, banyak visual**: deck konsultan, dasbor, paparan PWK, poster studio, laporan tahunan, company profile, brosur.

## Daftar isi
1. DNA desain  2. Resep halaman  3. Skema spec  4. Katalog blok  5. Gaya cover  6. Tema  7. Foto, peta, aset

## 1. DNA desain (padat tapi jelas)
- **Satu keluarga warna pekat + 1 aksen kontras.** Pekat menguasai cover, kepala, dan 1–2 panel; sisanya putih/abu tipis. Mencolok datang dari bidang besar yang solid, bukan dari banyak warna.
- **Motif identitas** (pijar, busur, lingkaran, potongan sudut) muncul besar di cover/pembatas dan kecil di logo, kepala, satu panel. Satu motif per dokumen.
- **Bento rapat**: 4–7 blok per halaman, celah seragam, ≥80% grid terisi. Satu blok dominan (peta, rumah visi, chart utama) 40–55% area.
- **Tangga baca**: judul kesimpulan → angka besar → chart → rincian kecil. Setiap panel punya kepala pendek.
- **Variasi bentuk**: jangan dua blok sejenis berdampingan; campur angka, chart, daftar berikon, diagram, gambar.
- **Irama antarhalaman**: selang-seling `head: clean` dan `head: band`; sisipkan `divider` di deck panjang.
- **Padat ≠ kecil**: isi terkecil 8–9 pt. Kalau tidak muat, potong kata atau pecah halaman.
- Referensi dari pengguna dipakai sebagai pelajaran proporsi dan warna; jangan menyalin logo, merek, foto, atau tata letak persisnya.

## 2. Resep halaman (grid 12×8, `at: [kol, baris, lebar, tinggi]`)
| Tujuan | Susunan |
|---|---|
| Kondisi wilayah | `map` [0,0,8,8] · 2 `kpi` [8,0,2,2][10,0,2,2] · `chart barh` [8,2,4,3] · `progress` [8,5,4,3] |
| Dasbor kinerja | 4 `kpi` [_,0,3,2] · `chart line` [0,2,5,3] · `chart donut` [5,2,4,3] · `gauge` [9,2,3,3] · `table` [0,5,9,3] · `quote` [9,5,3,3] |
| Diagnosis | `tree` [0,0,7,5] · `heat` [7,0,5,5] · `items cols:3 boxed` [0,5,12,3] |
| Konsep | `house` [0,0,8,8] · `cycle` [8,0,4,5] · `tags` [8,5,4,3] |
| Peta jalan | `chevrons` [0,0,12,3] · `timeline` [0,3,7,5] · `gantt` [7,3,5,5] |
| Keputusan | `matrix` [0,0,5,5] · `funnel` [5,0,3,5] · `stats` [8,0,4,5] · `items boxed:color` [0,5,9,3] · `people` [9,5,3,3] |
| Poster A1 (12×16) | 4 ringkasan data kiri + `map` kanan → potensi/masalah → `house` + `iso` → program, tabel, target |
| Laporan A4 (6×12) | 3 `kpi` → `chart` lebar → `gauge` + `donut` → `progress` + `photo` → `quote` |

## 3. Skema spec
```yaml
theme: consult-ink          # lihat themes.json
size: "16:9"                # A4, A4L, A3, A2, A1, "4:5"
org: Nama Lembaga
theme_overrides: {accent: "#0A6FB4"}   # opsional; audit kontras sesudahnya
pages:
- {layout: cover, style: burst, title: ..., subtitle: ..., meta: ..., photo: foto.jpg}
- {layout: toc, title: ..., lead: ..., items: [[judul, halaman, keterangan]]}
- layout: bento             # default
  kicker: ...; title: kalimat kesimpulan; subtitle: ...; source: "Sumber: ..."
  head: clean | band
  grid: [12, 8]
  blocks: [{type: ..., at: [c,r,w,h], ...}]
- {layout: divider, number: "02", title: ..., subtitle: ...}
- {layout: closing, title: ..., subtitle: ..., contacts: [[ikon, teks]]}
- {layout: poster, title, subtitle, team, source, grid: [12,16], blocks: [...]}
```
(Tulis tiap kunci di barisnya sendiri; `;` di atas hanya untuk meringkas.) `notes:` menjadi catatan pembicara. Path foto/geojson relatif terhadap berkas spec.

Opsi umum blok: `title`, `icon`, `style: card|dark|accent|tint|outline|plain`, `deco: burst|rings|dots|waves|stripes|arc`.

## 4. Katalog blok
| type | kunci isi |
|---|---|
| `kpi` | label, value (string), delta, good, spark [..], icon |
| `stats` | items [[nilai, label, ikon?]], vertical |
| `chart` | kind bar/barh/line/area/stacked/stacked100/donut; categories; values atau series [{name,values}]; highlight; center; insight; fmt |
| `gauge` | items [[persen, label]] |
| `progress` | items [[label, nilai, ikon?]], max, fmt |
| `items` | items [[judul, isi, ikon?]], cols, boxed: true/color |
| `text` / `quote` | lead, body / text, by |
| `people` / `tags` | items [[nama, peran, foto?]] / items [..] |
| `table` | rows, widths; sel `ball:0-4`, `tinggi/sedang/rendah[:label]` |
| `heat` / `matrix` | n, points [[kemungkinan, dampak]] / quads[4], points [[x,y,nama]] 0–1 |
| `chevrons` | phases [[nama, waktu, [butir]]] |
| `timeline` / `gantt` | items [[tahun, judul, isi]] / periods, rows [[nama, mulai, selesai]], now |
| `cycle` / `funnel` | items [[label, ikon]], center / items [[label, nilai]] |
| `house` | vision, mission, pillars [[judul, isi, ikon]], base |
| `tree` | root, branches [[nama, [daun]]] |
| `map` | geojson, value, name, unit, legend, classes, callouts [[nama, catatan]] |
| `iso` / `photo` | n, water, colors / src, tone, caption |

Butuh bentuk lain: tambahkan fungsi `f(c,x,y,w,h,b)` di `scripts/blocks.py`, daftarkan di `REGISTRY`, pakai primitif `canvas.py` dan `ornaments.py`.

## 5. Gaya cover
`burst` (bidang pekat + pijar + foto) · `orbit` (lingkaran besar di atas foto) · `cut` (sudut terpotong + tahun besar, isi `year`) · `port` (foto penuh + kotak judul + pita putih) · `iso` (kota isometrik + tipografi besar).

## 6. Tema untuk komposisi padat
`consult-ink`, `emerald-summit`, `cobalt-annual`, `azure-industrial`, `maroon-report`, `tangerine-board`, `crimson-exec`, `studio-prisma` (poster PWK). Semua tema lama juga jalan.

## 7. Foto, peta, aset
- **Foto**: pakai foto milik pengguna; atau berlisensi bebas (Unsplash, Pexels, Openverse, Wikimedia; cek lisensi, cantumkan atribusi bila diminta). Tanpa `photo`, mesin memakai ilustrasi isometrik dan memberi catatan `CEK`: sebutkan itu saat menyerahkan.
- **Peta**: hanya dari GeoJSON nyata milik pengguna/resmi (BIG, BPS, Ina-Geoportal, OSM). `assets/specs/wilayah_fiktif.geojson` hanya untuk contoh. Peta di sini tematik ringkas; peta kartografis penuh tetap dikerjakan di QGIS/ArcGIS lalu ditempel lewat blok `photo`.
- **Ikon**: `assets/icons.json` (109 ikon Lucide, lisensi ISC), digambar sebagai garis vektor. Nama ikon = nama Lucide.
- **Ornamen dan objek**: `scripts/ornaments.py` (pijar, cincin, busur, titik, gelombang, garis, chevron, potongan sudut, kota isometrik), semuanya bentuk native.
