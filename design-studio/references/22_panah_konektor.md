# Panah dan konektor

Katalog 16 bentuk: `scripts/panah.py` (fungsi siap pakai), contoh visual `assets/gallery/panah.jpg`.

## Aturan ukuran dan gaya
- Lebar panah mengikuti objek yang dihubungkan: kira-kira sepertiga sampai setengah sisi objek; panah besar antarpanel 40-60% tinggi panel. Panah kecil dan kurus yang berdiri sendiri terlihat tertempel.
- Sediakan jarak dulu (≥45 px pada kanvas 1600x900). Kecilkan atau geser kartu; jangan menjejalkan panah ke celah sempit atau menimpa teks.
- Warna gradasi halus dari warna objek asal ke warna objek tujuan; pangkal memudar.
- Variasikan antarslide menurut hubungan isinya. Satu bentuk untuk semua hubungan terasa kaku.
- Tidak perlu menyatu dengan kotak; yang penting proporsinya sepadan dan posisinya sejajar sumbu objek.

## Pilih menurut hubungan
| Hubungan | Bentuk |
|---|---|
| banyak menuju satu | A blok, D kerucut |
| peralihan dari satu bagian ke bagian lain | B chevron, O takik |
| urutan langkah | C lengkung, E rantai, N pita tahapan |
| kartu bertumpuk yang rapat | F simpul, H tulang |
| menyempit lalu dijabarkan | G corong |
| tidak sejajar, berbelok | I siku, P pita lipat |
| satu dipecah sejajar | J cabang |
| berulang atau timbal balik | K busur |
| capaian bertingkat | L tangga |
| jadwal atau tahapan panjang | M jalan |

## Jangan menyiratkan hal yang tidak benar
J menyatakan cabang sejajar; kalau isinya berurutan, pakai bentuk urutan. K menyatakan siklus atau pengaruh timbal balik; jangan dipakai untuk sebab-akibat searah.

## Alur dengan pengguna
Kalau pengguna belum menyukai panahnya, tunjukkan papan katalog (`python scripts/panah.py -o keluar/`), minta huruf per slide, baru terapkan ke slide.
