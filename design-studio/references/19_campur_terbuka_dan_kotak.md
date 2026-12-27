# Gabungan terbuka dan berkotak, diagram penjelas, dan cara merevisi

Semua kotak terasa kaku; tanpa kotak sama sekali membuat isi menyatu dan sulit dibaca. Putuskan per kelompok isi, bukan dengan jatah.

## Kapan memakai bingkai

| Pakai kartu/bayangan | Biarkan terbuka |
|---|---|
| Dua sampai empat pilihan yang dibandingkan setara (mis. tiga sasaran) | Peta, grafik besar, ilustrasi |
| Satu objek yang harus menonjol: rumus, kesimpulan, kriteria | Tabel (cukup garis tipis) |
| Isi berbeda jenis yang tanpa batas akan terbaca menyatu | Alur atau diagram yang sudah punya bentuk sendiri |
| | Daftar pendek berikon |

Tidak ada jatah halaman berkotak. Usahakan dua halaman berurutan tidak bersusunan sama. Di spec: `box: false` / `style: plain` untuk terbuka, `box: true` + `style: card` untuk berbingkai.

## Warna dan hiasan
- Tiga keluarga warna, gradien gelap-ke-terang satu warna, dipakai pada sampul, kepala blok, batang, alur, dan nomor halaman. Latar isi putih atau tint sangat muda.
- Warna benda nyata tetap alami (air biru, tanah cokelat) walau tema berbeda.
- Ikon menandai hal yang perlu dibedakan, bukan tiap baris.

## Diagram penjelas lebih berharga daripada kartu teks
Bila konsep punya bentuk, gambar bentuknya. Tersedia di `scripts/diagram_metode.py` (contoh: `assets/specs/metode_campur.yaml`):

| type | Untuk |
|---|---|
| `pasangan_risiko` | dua objek setara, selisih nilainya |
| `penampang` | proses fisik bertampang (tanah, air) |
| `desain_batas` | perbandingan dua sisi batas |
| `cv_spasial` | pembagian data acak vs berblok ruang |
| `tangga_model` | urutan metode dari sederhana ke kompleks |
| `ukur_variabel` | cara variabel diukur dari unit amatan |

Semuanya skema: beri `note` "Ilustrasi" atau "Skema", jangan sampai terbaca sebagai hasil.

## Merevisi deck yang sudah disukai sebagian
1. Catat yang dipuji dan yang ditolak dari **setiap** putaran; permintaan baru tidak membatalkan yang lama.
2. Ubah wadahnya, pertahankan visualnya. "Terlalu kotak" berarti kurangi bingkai yang tidak perlu, bukan hapus semuanya atau hapus diagram.
3. "Gabungkan dua versi" berarti memilih per halaman versi mana yang lebih jelas.
4. Saat memakai ulang halaman versi lama, **cocokkan lagi semua angka, jumlah studi, jadwal, dan sitasi** dengan naskah terbaru.
5. Angka dari berkas uji internal tidak masuk deck proposal; data terbatas hanya disajikan agregat.
6. Lihat render tiap halaman: judul tertimpa, label bertabrakan, ruang kosong bekas kartu atau kotak kesimpulan yang dilepas.

## Seminar proposal dan sidang
- Ikuti urutan bab naskah dan tulis penanda bab di atas judul.
- **Metode adalah bagian yang paling sering ditanya**: beri sekitar 35–40% halaman. Contoh urutan: alur penelitian, penyiapan data dan variabel, model, pengujian, cara membaca hasil, uji kredibilitas, keluaran.
- Proposal belum punya hasil: kurva dan titik contoh selalu berlabel ilustratif.
- Bila jumlah halaman melampaui batas, sebutkan halaman mana yang bisa dipindah ke lampiran.

## Sampul paparan akademik
Elegan berarti sedikit unsur: identitas, jenis paparan, judul resmi utuh, nama, pembimbing, **satu** visual. Buang tag kata kunci, panel kaca, garis hias, dan label peta berlebih. Kiri terang untuk teks, kanan gelap untuk visual. → `style: bersih` pada halaman cover.

## Judul halaman proposal
Di paparan akademik, judul yang lugas menyebut isi lebih diterima daripada kalimat pemancing.

| Terasa lebay | Natural |
|---|---|
| Risiko semestinya terbaca pada harga lahan | Pengaruh risiko terhadap harga lahan |
| Belum ada yang menguji semuanya sekaligus | Posisi penelitian terhadap studi terdahulu |
| Apakah harga melompat tepat di batas? | Uji harga di batas kawasan rawan |

Temuan atau penjelasan ditaruh di subjudul. Untuk deck konsultan berisi hasil, judul kesimpulan tetap berlaku.

## Kepala halaman
`head: akademik` + `logo:` di spec: penanda bab (`kicker`), nomor, dan logo dalam lingkaran berbayang berkumpul di kanan atas; judul memakai kiri atas. Pendekkan penanda bab ("Bab IV · Sasaran 2").

## Diagram hubungan harus tersambung
Pengaruh beberapa kelompok terhadap satu variabel: pakai `input_inti`. Setiap garis berpangkal di tepi panel dan berujung panah di tepi lingkaran; tidak ada garis menggantung. Panel terpenting tidak boleh jadi yang paling kecil atau pucat.

## Menahan warna
Satu keluarga utama (beberapa terang-gelap) untuk struktur, **satu** warna makna (mis. koral) hanya untuk bahaya atau kerugian. Bila dua seri jadi mirip setelah dikurangi (mis. tiga kurva), kembalikan warna makna pada satu seri daripada memaksakan satu warna. Cek dari lembar kontak seluruh deck, bukan per halaman.
