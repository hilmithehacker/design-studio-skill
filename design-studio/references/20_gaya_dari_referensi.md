# Gaya dari referensi: peta komik, carousel foto, diagram konsep, infografis

Komponen ada di `scripts/studio.py`; citra terbuka lewat `scripts/satelit.py`; contoh jalan: `python scripts/demo_studio.py --foto foto.jpg -o demo.pptx`.
Referensi dipelajari prinsipnya saja. Jangan menyalin logo, maskot, ikon merek, atau tata letak satu karya secara persis.

## Pilih gaya dari tujuannya

| Tujuan | Gaya | Komponen inti |
|---|---|---|
| Menjelaskan "di mana dan apa artinya" | 1 Peta komik | `satelit`, `nada`, `sisipan`, `balon`, `siku`, `pin` |
| Kerangka pikir, hubungan banyak faktor | 2 Diagram radial | `cincin`, `simpul`, `pin`, foto lingkaran di pusat |
| Metode, produksi, rantai pasok | 3 Proses isometrik | `alur_iso`, `balok`, `kartu_tahap` |
| Cerita budaya, lapangan, orang | 4 Carousel dokumenter | `latar`, `judul_sorot`, `polaroid` |
| Kampanye, layanan, profil | 5 Gelombang + foto | `gelombang`, `foto_bulat`, kapsul ikon |
| Ajakan, kutipan, penutup | 6 Bingkai motif | `latar`, `segi_enam`, `ikon_raksasa` |
| Sampul berani, seri konten | 7 Gradien + garis raksasa | gradien satu hue + `ikon_raksasa`; halaman isi putih berikon |
| Dasbor kawasan yang tenang | 8 Atlas pucat | peta dipudarkan, serif, teal + satu koral, grafik mini di tepi |

## Resep

**1. Peta komik.** Peta penuh selembar (A3L/16:9), dipudarkan (`nada(..., gelap="#7F9AB2", tengah="#C9D6E0", terang="#FFFFFF", kuat=.86)`) sehingga hanya data yang berwarna. 3–6 `sisipan` di tepi, diurutkan bernomor, garis penunjuk bersiku tidak saling silang. 1–3 `balon` berisi pengamatan yang tidak diulang di keterangan. Tambah satu grafik mini, legenda, sumber, arah utara. Balon dan kartu tidak boleh menutup titik yang ditunjuk.

**2. Radial.** Pusat = objek studi (peta/foto lingkaran), cincin dibagi 3 kelompok berwarna, 6–8 simpul. Warna simpul harus sama dengan busur tempatnya menempel. Legenda menjelaskan arti warna.

**3. Isometrik.** 4–7 tahap diagonal naik, kartu selang-seling atas dan bawah. Ikon di atap balok; warna aksen hanya untuk tahap hasil. Tinggi balok dekorasi saja kecuali diberi legenda; jangan sampai terbaca sebagai nilai.

**4. Dokumenter.** Foto asli penuh, gradasi gelap di area teks, `judul_sorot` 2–4 baris pendek, 1–3 polaroid miring ≤6 derajat, kepala dan kaki halaman tetap. Slide teks panjang: bidang putih/marun solid di 40–50% halaman.

**5. Gelombang.** Foto di atas 50–60%, dua lengkung (warna + putih), satu foto lingkaran menumpang batas, judul dua warna, 3 kapsul ikon.

**6. Bingkai motif.** Satu bentuk dari identitas (segi enam, lingkaran, kubah) membingkai subjek; diulang di seluruh seri dengan posisi sama.

**Carousel (urutan).** Kail → masalah → bukti → cara/penjelasan → arti → ajakan. Ganti susunan tiap slide, pertahankan palet, font, posisi nomor, dan kredit. 4:5 (1080×1350), teks isi ≥14 pt.

## Foto sebagai latar

1. Sumber: foto pengguna dulu; lalu citra Sentinel-2 (`satelit.py`); lalu foto berlisensi terbuka (catat pembuat dan lisensi). Jangan foto berita berhak cipta, jangan foto lokasi lain atau buatan AI yang disajikan sebagai lokasi studi.
2. `nada` kuat .3–.5 agar menyatu dengan palet tanpa kehilangan isi foto.
3. `lapis`: opasitas .85–.95 tepat di belakang teks, .1–.35 di area yang ingin dilihat. Gradasi halus, tanpa tepi terlihat.
4. Cek: foto masih terbaca? Teks kontras? Kredit tercetak?
Jangan memakai `Canvas.image` untuk PNG transparan (alfa hilang); pakai `studio.pasang(..., jpg=False)` atau `studio.lapis`.

## Ciri hasil yang hidup, bukan kaku

- Satu elemen menembus batas (lingkaran di garis gelombang, balon di atas peta).
- Skala kontras: satu hal sangat besar, lainnya kecil dan rapi.
- Penunjuk menunjuk hal nyata pada data, bukan hiasan kosong.
- Komentar berbahasa manusia, pendek, berisi pengamatan. Semua angka bersumber.
