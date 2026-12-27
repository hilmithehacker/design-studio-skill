# Alur fleksibel: bertanya, meracik gaya, merevisi

Kemauan pengguna mengalahkan semua bawaan skill ini (tema, template, anti slop, rasio apa pun). Yang tetap: data tidak dikarang, teks terbaca, tidak ada yang bertumpuk.

## 1. Tanya sebelum bekerja
Periksa dulu percakapan, berkas, dan referensi. Tanyakan hanya yang belum ada **dan** mengubah hasil, sekaligus dalam satu pesan, paling banyak 4 hal. Setiap hal boleh dijawab "bebas".

- **Isi/data** yang kurang atau bertentangan (angka, sumber, versi naskah).
- **Bentuk karya**: jenis, jumlah halaman, format berkas.
- **Warna**: mis. "sejuk, hangat, cerah, lembut, gelap-mewah, warna lembaga, atau bebas".
- **Suasana dan kepadatan**: mis. "bersih, editorial, teknis, berani; lapang atau padat".

Contoh: *"Sebelum mulai: (1) warnanya mau yang seperti apa: cerah segar, lembut, atau gelap elegan? (2) padat atau lapang? Boleh jawab 'bebas', nanti saya yang meracik."*

Langsung kerjakan bila arah sudah jelas, pengguna bilang terserah, atau permintaannya revisi yang spesifik. Hal kecil yang mudah diubah: putuskan sendiri dan sebutkan satu baris. Jangan bertanya ulang. Form bergambar (`scripts/form_gaya.py`) hanya bila pengguna ingin memilih secara visual.

## 2. Racik gaya, jangan mengulang
Tema, template, dan contoh adalah bahan, bukan cetakan. Untuk karya baru, susun resep dari sumbu berikut, lalu boleh menambah pilihan sendiri.

| Sumbu | Contoh pilihan |
|---|---|
| Komposisi | pita mendatar, dua sisi, satu visual penuh, kolom majalah, alur diagonal, pusat-orbit |
| Wadah | terbuka, sebagian kartu, bidang warna, panel samping, bingkai tipis |
| Warna | satu hue, dua hue berlawanan, netral + satu aksen, warna dari foto |
| Huruf | sans modern, sans padat, display tebal, serif (hanya bila diminta) |
| Visual utama | peta, grafik besar, diagram, foto, ilustrasi isometrik, angka besar |
| Penghubung | panah blok, garis siku, chevron, nomor berurutan, tanpa penghubung |
| Aksen | polos, kontur/tekstur halus, bentuk geometris dari subjek, bayangan lembut |

`python scripts/racik_gaya.py -n 3` mengusulkan resep yang saling berbeda; ubah sesuai isi dan kemauan pengguna. Jangan pakai resep yang sama dengan karya sebelumnya kecuali diminta serupa. Dalam satu karya, warna dan huruf tetap konsisten; yang bervariasi komposisi, wadah, dan bentuk visual mengikuti isi.

## 3. Wadah mengikuti isi
Tanya per kelompok isi: tanpa batas, apakah pembaca masih tahu mana yang satu kelompok? Kalau tidak (daftar setara, tahapan, tahap proses, keterbatasan, jadwal), beri kotak atau bidang. Kalau sudah jelas dari bentuknya (peta, grafik, satu kalimat besar), biarkan terbuka. Tidak ada jatah persentase halaman berkotak.

## 4. Revisi
- Catat yang disukai dan ditolak di setiap putaran. Ubah hanya yang diminta.
- "Terlalu X" berarti geser satu tingkat, bukan balik ke kebalikannya. "Terlalu kotak" bukan hapus semua kotak; "terlalu ramai" bukan jadi polos.
- Bila pengguna mengirim diagram atau sketsa sendiri, ikuti isi, urutan, arti bentuk, dan legendanya; yang dirapikan tata letaknya. Cocokkan dengan naskah dan sebutkan bila berbeda.

## 5. Dua kali ditolak: tawarkan pilihan
Bila hal yang sama sudah dua kali belum diterima, berhenti menebak satu versi. Buat 3 opsi **hanya untuk bagian itu** (satu halaman atau elemen), berbeda pada komposisi, wadah, atau bentuk visual, bukan sekadar warna. Beri huruf A, B, C dalam satu gambar, jelaskan bedanya satu baris, sarankan satu, dan biarkan pengguna memilih atau menggabungkan. Terapkan ke seluruh karya setelah dipilih. Opsi juga boleh ditawarkan lebih awal bila diminta.

## 6. Hemat
- Satu berkas pembangun, satu fungsi per halaman, warna dan huruf sebagai variabel di atas, supaya revisi cukup menyentuh satu tempat.
- Saat revisi, sunting fungsinya, jangan menulis ulang karya.
- Lihat hanya halaman yang berubah; lembar kontak penuh sekali sebelum kirim.
- Pratinjau opsi beresolusi kecil; baca referensi lain hanya yang dibutuhkan.
