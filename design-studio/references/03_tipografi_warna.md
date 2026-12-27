# Tipografi dan warna

## Pasangan font (Google Fonts, lisensi terbuka)
| Judul + isi | Karakter |
|---|---|
| Bricolage Grotesque + Plus Jakarta Sans | tegas, kekinian |
| Instrument Serif + Plus Jakarta Sans | editorial, elegan |
| Fraunces + Figtree | hangat, bercerita |
| Source Serif 4 + Libre Franklin | kredibel, institusional |
| Newsreader + Manrope | jurnalistik tenang |
| Cormorant Garamond + Figtree | warisan, halus (jangan untuk teks kecil) |
| Space Grotesk + Manrope | teknis, data |
| Sora + Figtree | produk digital |
Angka/kode: JetBrains Mono. Pasang font sebelum membuka PPTX; `.pptx` dari script tidak menanam font. Bila akan dibuka di komputer lain, ekspor PDF juga, atau ganti lewat `theme_overrides: {head: Georgia, body: Verdana}`.
Hindari font berlisensi *trial* untuk karya yang dibagikan.

Font bawaan OS bukan dosa; wajib dipakai bila template kampus/klien memintanya (mis. Times New Roman untuk skripsi). Yang dihindari adalah memakainya tanpa keputusan.

## Skala (pt)
| Elemen | Deck proyeksi 960×540 | Deck baca | A4 | A3 poster |
|---|---|---|---|---|
| Judul sampul | 44–64 | 40–48 | 40–58 | 70–110 |
| Judul halaman | 24–30 | 20–26 | 22–28 | — |
| Isi | 14–18 | 11–13 | 9,5–11 | 14–18 |
| KPI | 44–72 | 28–44 | 24–36 | 40–80 |
| Catatan/sumber | 9–10 | 8–9 | 7–8 | 9–11 |

Leading: judul 1,0–1,15; isi 1,35–1,55. Tracking: judul besar −1 s.d. −2%; label kapital +8 s.d. +16%. Panjang baris 45–75 karakter. Maksimal 2 keluarga font dan 4 ukuran per halaman.

## Warna
- Peran: `bg, surface, ink, muted, accent, accent2, dark, highlight` (lihat `assets/themes.json`).
- Proporsi kira-kira 60 netral : 30 struktur : 10 aksen.
- Kontras teks ≥4,5:1 (teks besar ≥3:1). `python scripts/themes.py`.
- `highlight` untuk latar gelap dan ornamen; jangan untuk teks kecil di latar terang.
- Data: kategorikal ≤5 warna; sekuensial satu hue; divergen dua hue dengan tengah netral (ColorBrewer).
- Semantik: baik hijau, buruk merah — tentukan "baik" dari makna, bukan tanda plus/minus; selalu sertakan tanda atau kata.
- Gradasi: maksimal 2–3 stop dalam hue berdekatan; dipakai sebagai bidang, bukan di teks.

## Membuat tema baru
Salin satu entri di `assets/themes.json`, ambil warna dari konteks (foto lokasi, peta, identitas klien), jalankan `themes.py`. `motif`: contour, arc, blocks, stripes, dots, bar, rule.
