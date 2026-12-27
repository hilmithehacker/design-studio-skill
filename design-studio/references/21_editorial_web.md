# Editorial kaya (HTML/CSS): carousel, poster peta, dan deck padat

Pakai jalur ini saat hasil harus terasa seperti karya desainer, bukan susunan kotak:
duotone, gradien berlapis, bayangan lembut, potongan miring, teks garis luar, dan campuran huruf
jauh lebih mudah di HTML daripada di python-pptx.

`scripts/web_render.py` (render PNG + PPTX berteks asli), `scripts/web_fx.py` (duotone, peta SVG
dari GeoJSON, citra sejajar peta, kontur, titik), `scripts/demo_web.py` (contoh). Butuh playwright
dan Chrome/Chromium; peta citra butuh pyproj dan opencv.

## Lapisan tiap halaman (dari bawah)
1. Latar: foto/citra duotone untuk sampul; halaman isi terang (putih dengan semburat warna tipis).
2. Gradien penutup, arah disesuaikan letak teks: atas, bawah, kiri, kanan, diagonal; boleh dua arah.
3. Ornamen tipis: kontur, kisi titik, angka/kata raksasa 8-15% opasitas atau garis luar, pita pendek.
4. Konten: angka raksasa (Anton), kartu berbayang, bar, ikon dalam ubin bergradien, sisipan foto.
5. Aksen: catatan tangan (Caveat) + panah, stiker/chip, selotip polaroid, nomor bulat.
6. Butiran halus (otomatis).

## Huruf
Judul: satu huruf sans (Plus Jakarta Sans 800, spasi rapat). Penekanan lewat warna, bukan ganti ke serif miring:
campuran serif miring dalam judul cepat terbaca sebagai buatan AI. Fraunces hanya bila diminta.
Angka: Anton. Catatan: Caveat. Maksimal tiga peran ini; satu judul hanya satu penekanan warna.

## Kepadatan
Deck: tiap slide punya 1 visual utama + 2-4 blok pendukung + 1 simpulan atau catatan + sumber.
Ruang kosong diisi informasi yang menjawab pertanyaan lanjutan (angka banding, peta lokasi,
definisi, konsekuensi, langkah), bukan hiasan. Kalau bahan kurang, perbesar visual, jangan mengarang.
Teks terkecil: 11 px pada kanvas 1600 (deck), 13 px pada 1080 (carousel); isi utama di atas 15/18 px.

## Terang, lapang di tepi, tidak serba kotak
- Warna cerah dan jenuh di atas dasar terang. Hindari campuran abu-kusam.
- Gelap hanya sorotan kecil (balon catatan, satu kartu angka), bukan panel besar. Isi deck terang semua;
  sampul boleh gelap.
- Margin tepi: minimal 56 px pada A3 (1684 px), 64 px pada deck 1600 px.
- Kotak hanya bila mengelompokkan sesuatu. Banyak halaman cukup angka besar, garis pemisah, dan diagram.

## Variasi antarhalaman
Jangan dua halaman berurutan memakai susunan sama. Pilihan: peta dengan penunjuk langsung + grafik +
rantai sebab-akibat; tiga langkah di atas garis gelombang + grafik mini; diagram alir bertingkat;
radial dengan foto bundar; angka besar + peta koroplet + batang + donat; jalur ala peta metro +
corong data; peta lipatan + tangga kompleksitas + petak latih-uji; daftar kartu zigzag.

## Peta komik modern
Judul satu huruf sans di kiri atas, dasar terang, laut biru muda bergelombang, kelas tematik satu
keluarga hangat yang cerah. Sisipan bundar dari citra dengan batas tematik, garis penunjuk yang tidak
bersilangan (sisipan di sisi yang sama dengan lokasinya), kartu angka kecil, dua balon catatan, panel
putih di samping (angka utama sebagai satu-satunya kartu berwarna pekat, komposisi, peringkat, lokator,
sumber), skala, utara. Periksa balon dan legenda tidak menutup label atau kartu. Angka dihitung dari lapisan.

## Teks yang bisa diedit
Beri class `t` pada blok teks. PPTX berisi latar gambar + kotak teks asli; bentuk dan peta tidak
bisa diedit. Teks miring, bergradien, atau garis luar biarkan menjadi gambar. Pasang hurufnya
(Plus Jakarta Sans, Anton, Caveat) di komputer yang membuka. Jalankan pemeriksaan
bawaan `render` (teks keluar halaman / menimpa) lalu lihat gambarnya.

## Kejujuran visual
Foto/citra diberi kredit. Skema dan kurva ilustrasi diberi label "ilustrasi". Duotone dan
pemotongan boleh; menambah atau menghapus objek di foto peristiwa nyata tidak.
