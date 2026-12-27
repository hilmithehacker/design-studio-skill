# Pemanis: ornamen, garis, bayangan, gradien, huruf

## Takaran (satu halaman)
- 1 ornamen besar (pijar, mosaik, angka raksasa) **atau** 3–4 ornamen kecil, bukan keduanya.
- Maksimum 2 efek bertumpuk per objek (mis. gradien + bayangan).
- Ornamen tidak boleh menimpa angka, label, atau legenda.

## Kosakata ornamen kecil
| Elemen | Kunci / fungsi | Pakai untuk |
|---|---|---|
| tombol panah bulat | `arrow: true` pada blok | menandai kartu penting |
| tiga titik jendela | `dots: true` pada blok | kartu bergaya antarmuka |
| chip / pil navigasi | blok `nav`, `fx.chip` | penanda bab, kategori |
| batang aksen + chevron | otomatis di kepala halaman | arah baca |
| pola titik, lingkaran tipis | `ornaments.dots/rings` | mengisi ruang kosong tanpa bersaing |
| sudut bertakik | cover `notch`, `fx.notched` | judul menyatu dengan foto |
| angka raksasa bergradien/berongga | cover `year`, `fx.outline_text` | identitas tahun/bab |
| bola & cakram 3D | `fx.orb`, `fx.disc` | titik fokus, tahapan |

## Look (`look:` di spec, atau `--look`)
- `flat`: tegas, cetak hitam-putih aman. `soft`: kartu putih + bayangan lembut (default tema gradien).
- `outline`: garis tipis berwarna, hemat tinta. `glass`: kartu gradien bertepi terang, untuk layar.

## Bayangan
Lembut dan jauh: alpha 0,08–0,18; blur 12–22 pt; jarak 3–8 pt; arah bawah. Bayangan berwarna (senada objek)
hanya untuk satu elemen fokus. Jangan beri bayangan pada teks kecil.

## Garis
Pemisah 0,5–0,75 pt warna teks 10–15%. Leader peta/diagram putus-putus. Garis luar berwarna 1 pt.

## Gradien
Dua atau tiga warna serumpun/tetangga; sudut 0–70°. Teks di atas gradien harus kontras di ujung paling terang.
Data tidak diberi gradien pelangi: warna kategori tetap satu arti.

## Huruf
Maksimum 2 keluarga. Judul: Plus Jakarta Sans/Poppins (modern), Fraunces/Newsreader (editorial),
Space Grotesk (poster). Isi: Inter/Figtree. Skala 16:9: judul 24, subjudul 12, isi 10–11, catatan ≥8 pt.
