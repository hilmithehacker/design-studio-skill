---
name: design-studio
description: Studio desain serbaguna untuk bidang apa pun. Gunakan setiap kali pengguna ingin membuat atau mempercantik slide, presentasi, laporan, proposal, sampul, poster, infografis, carousel media sosial, diagram, grafik, peta, atau portofolio, juga saat hasil diminta rapi, menarik, dan tidak terlihat buatan AI, walau kata "desain" tidak disebut. Use for any visual or document design request such as slides, reports, covers, posters, infographics, social posts, diagrams, charts or maps, in any field and language.
---

# Design Studio

Untuk bidang dan bahasa apa pun: bisnis, pendidikan, riset, pemasaran, pemerintahan, komunitas, pribadi. Urutan kerja: **pesan → struktur → bentuk visual → gaya → periksa**. Ikuti bahasa pengguna.

## Mulai di sini

Skill ini fleksibel: kemauan pengguna mengalahkan bawaan, template, dan contoh. Rincian: `references/23_alur_fleksibel.md`.

1. **Tanya dulu** bila data, warna, suasana, atau format belum jelas dan akan mengubah hasil: satu pesan, paling banyak 4 hal, tiap hal boleh dijawab "bebas". Arah sudah jelas, "terserah", atau revisi spesifik: langsung kerjakan.
2. **Racik gaya baru** untuk tiap karya (`scripts/racik_gaya.py`); jangan mengulang tampilan yang sama.
3. **Revisi** hanya yang diminta; "terlalu X" berarti geser satu tingkat.
4. **Dua kali ditolak** pada hal yang sama: tunjukkan 3 opsi yang benar-benar berbeda untuk bagian itu.
5. **Hemat**: sunting per halaman, render yang berubah saja.

## Gaya bahasa

Natural dan tidak berlebihan, seperti konsultan menjelaskan kepada klien. Berlaku untuk isi karya dan balasan kepada pengguna, kecuali pengguna meminta gaya lain.
- Sebut temuan atau keputusan lebih dulu, lalu buktinya, lalu artinya.
- Judul lugas dan spesifik. Tanpa superlatif ("revolusioner", "terbaik"), slogan, atau kalimat pemancing.
- Klaim setara dengan buktinya; bedakan fakta, estimasi, dan saran.
- Kalimat pendek, kata sehari-hari; istilah teknis hanya bila audiens memakainya.
Rincian dan contoh: `references/07_copywriting_id.md`.

## Alur

1. Susun kerangka: satu pesan per halaman.
2. Pakai data yang ada sumbernya; yang belum ada tulis `[data: …]`. Jangan mengarang.
3. Pilih bentuk visual dari isi: grafik, diagram, foto, ikon, ilustrasi, peta.
4. Bangun dengan alat paling ringan yang cukup. Daftar alat, tema, dan referensi: `references/00_alat_dan_indeks.md`. Baca hanya yang dibutuhkan. Template dari pengguna selalu didahulukan.
5. Lihat hasil render: tidak ada teks meluber atau bertumpuk, garis tersambung, hierarki jelas, terbaca. Daftar periksa: `references/10_qa.md`.

Hindari ciri hasil generik: lebih dari 3 keluarga warna, hiasan tanpa fungsi, kotak otomatis di semua halaman, lis warna di tepi kotak, judul slogan (`references/18_anti_ai_slop.md`). Permintaan pengguna tetap didahulukan.

## Mode tambahan: peta dan perencanaan wilayah

Aktif hanya bila isi menyangkut lokasi atau pengguna memintanya (perencanaan wilayah dan kota, lingkungan, logistik, sebaran cabang, peta cerita). Sudah tersedia: `scripts/maps.py`, `scripts/storymap.py`, `scripts/satelit.py`, `references/06_perencanaan_pemerintah.md`, `references/17_gaya_diagram_peta.md`, `references/20_gaya_dari_referensi.md`. Pakai data lokasi nyata, cantumkan sumber, skala, dan legenda.

## Referensi (baca hanya yang dibutuhkan)

**Alur dan isi**
- `references/23_alur_fleksibel.md`: bertanya, meracik gaya, revisi, opsi
- `references/00_alat_dan_indeks.md`: perintah skrip, mesin, tema
- `references/01_narasi_konsultan.md`: struktur cerita
- `references/07_copywriting_id.md`: judul dan gaya bahasa
- `references/10_qa.md`: daftar periksa
- `references/18_anti_ai_slop.md`: ciri hasil generik

**Bentuk dan gaya**
- `references/02_chart_diagram.md`: memilih grafik dan diagram
- `references/03_tipografi_warna.md`: huruf dan warna
- `references/04_prinsip_tata_letak.md`: grid dan hierarki
- `references/08_natural_berjiwa.md`: arah seni
- `references/15_ornamen_efek.md`: ornamen, bayangan, gradien
- `references/19_campur_terbuka_dan_kotak.md`: kotak atau terbuka, revisi deck
- `references/22_panah_konektor.md`: panah dan konektor

**Menurut format**
- `references/05_playbook_format.md`: deck, laporan, sampul, poster, CV
- `references/13_blueprint_editorial_rinci.md`: komposisi per halaman
- `references/14_komposisi_padat.md`: mesin halaman padat
- `references/20_gaya_dari_referensi.md`: carousel, peta komik, infografis
- `references/21_editorial_web.md`: hasil kaya lewat HTML

**Peta dan perencanaan**
- `references/06_perencanaan_pemerintah.md`: paparan pemerintah dan tata ruang
- `references/17_gaya_diagram_peta.md`: gaya halaman, diagram, peta

**Teknis**
- `references/09_referensi_inspirasi.md`: rujukan dan sumber data
- `references/11_backend_tools.md`: alat desain lain
- `references/12_spec_builder.md`: format spec YAML
- `references/16_sumber_aset.md`: sumber aset dan lisensi

## Kebutuhan

Pasang sekali, hanya bila menjalankan skrip:

```bash
pip install python-pptx pyyaml pillow playwright lxml numpy   # inti
playwright install chromium
pip install svgelements python-docx pdfplumber rasterio opencv-python-headless pyproj   # opsional
```
Opsional per skrip: `assets.py` (svgelements), `slop_check.py` berkas Word (python-docx), `cek_pdf.py` (pdfplumber), `satelit.py` (rasterio), `web_fx.py` (opencv, pyproj). Program tambahan: LibreOffice (`soffice`) dan Poppler (`pdftoppm`) untuk lembar kontak.
