# Gaya halaman, diagram, cover, peta

## Gaya (`gaya:`)
| gaya | kepala | wadah | cocok untuk |
|---|---|---|---|
| modern | judul + penanda | kartu (bento) | dashboard, ringkasan |
| clean | judul + garis | tanpa box | konsultan, Bappenas, sidang |
| editorial | serif di tengah | kolom bergaris | kajian, esai data |
| swiss | panel gelap kiri | batang hitam | roadmap, kerangka |
| panel | panel gelap kiri | tanpa box | satu pesan + pendukung |
| majalah | panel gelap kanan | bidang tipis | cerita kawasan |
| blok | pita warna | bidang warna rapat | pilihan kebijakan |
| garis | judul tengah | kotak garis | akademik, cetak |
| kaca | judul tengah | kartu kaca | visi, desain kawasan |

Kunci halaman: `kicker, subtitle, takeaway, label_takeaway, source`. Panel samping juga: `points: [..]`, `stat: [angka, keterangan]`.
Blok `box: true` memaksa kartu, `box: false` memaksa tanpa kartu.

## Diagram (blok `type`)
| type | kunci | pertanyaan yang dijawab |
|---|---|---|
| venn | sets [[judul,isi]] 2–3, center | apa irisannya? |
| fishbone | effect, bones [[kategori,[sebab]]] | apa penyebabnya? |
| iceberg | above [..], below [..] | gejala vs akar |
| flywheel | steps [[judul,isi]], center | siklus apa yang menguat? |
| pyramid | levels [[judul,isi]] | mana didahulukan? |
| matrix2x2 | axes, quads (4), points [[label,x,y]] 0–100, focus | di mana posisi opsi? |
| swimlane | lanes, steps [[lajur,kolom,label]] | siapa mengerjakan apa? |
| stairs | steps [[label,judul,isi,ikon?]] | bagaimana bertahap? |
| journey | stages [[nama,skor 1–5,catatan]] | bagaimana pengalaman warga? |
| isostack | layers [[judul,isi]] | data apa ditumpuk? (skematik) |
| beforeafter | names, rows [[aspek,sebelum,sesudah]] | apa yang berubah? |
| chevrons | phases [[nama,waktu,[butir]]] | urutan fase |
| scene | kind coast/city/hills/topo/streets/sunset, caption | suasana (ilustrasi, bukan data) |

Skor, posisi titik, dan arus harus berasal dari data atau penilaian yang dinyatakan; jangan dikarang.

## Cover (`layout: cover, style:`)
Tengah: `center, typo` (+`word`), `band` (+`align`). Kanan: `right`, `mapart` (+`align: left|center|right`). Majalah: `masthead` (+`masthead, teasers`). Lainnya: `burst, orbit, cut, port, iso, mosaic, year, notch, glass`.
`photo:` menggantikan ilustrasi. Pakai foto asli berlisensi bila tersedia (lihat 16_sumber_aset.md).

## Peta
- `storymap`: `geojson|data, value, name, unit, label, classes, top, rank, notes {nama: kalimat}`. Kelas kuantil, sorotan bernomor, peringkat, dan kalimat temuan dihitung dari data.
- `multiples`: `fields [[field,judul]]`, untuk membandingkan pola.
- `flowmap`: `nodes {nama:[lon,lat]}`, `flows [[asal,tujuan,nilai]]`.
- `sitemap`: titik/garis/area berlapis dengan kartu anotasi (15_ornamen_efek.md).
Peta memakai proyeksi sederhana untuk tata letak; untuk peta analitis resmi (UTM, grid koordinat) buat di QGIS lalu sisipkan sebagai gambar. Selalu cantumkan sumber dan tahun data.
`wilayah_fiktif` dan `kelurahan_contoh` adalah data fiktif.
