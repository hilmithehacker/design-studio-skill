# Chart dan diagram

Tanyakan dulu: **hubungan apa yang ingin ditunjukkan?**

| Hubungan | Pilihan | Catatan | Di build_deck |
|---|---|---|---|
| Peringkat | batang horizontal terurut | label panjang aman | `chart: bar` + `highlight` |
| Perbandingan antarperiode | kolom berkelompok, ≤3 seri | | `chart: column` |
| Tren | garis; slope chart untuk 2 titik; small multiples bila >4 seri | | `chart: line` |
| Komposisi | bertumpuk 100%; donut ≤5 irisan; waffle; treemap | | `chart: stacked`, `donut` |
| Jembatan selisih | waterfall | set `good: down` bila turun itu baik | `waterfall` |
| Ukuran × porsi | Marimekko | | kode khusus |
| Distribusi | histogram, boxplot, ridgeline, beeswarm | | matplotlib |
| Korelasi | scatter, bubble, heatmap | korelasi bukan sebab-akibat | matplotlib |
| Deviasi | batang divergen, bullet chart (aktual vs target) | | |
| Aliran | Sankey, chord, flow map | | |
| Spasial | choropleth (rasio), simbol proporsional (jumlah), dot density, isokron | | GIS |
| Positioning | matriks 2×2, 3×3, perceptual map | sumbu harus bermakna | `matrix` |
| Evaluasi opsi | tabel skor, Harvey ball ○◔◑◕●, heatmap | cantumkan bobot | `table` |
| Proses | chevron, swimlane, value chain, funnel, siklus | ≤6 tahap | `process` |
| Waktu | Gantt, roadmap swimlane, milestone | | `timeline` |
| Struktur | issue tree, logic model, peta pemangku kepentingan, org chart | | whiteboard/kode |
| Angka kunci | KPI besar, satu dominan | beri pembanding | `kpi` |
| 3–4 pilar | kolom sejajar + metrik | | `columns` |

## Higiene
1. Label langsung pada data; legenda hanya bila seri >1.
2. Buang gridline, border, 3D, bayangan, dan sumbu yang tak dibaca.
3. Batang mulai dari nol. Garis boleh tidak, asal ditandai.
4. Abu/netral untuk konteks, aksen untuk pesan. Jangan bergantung pada warna saja (buta warna): tambah label/tanda.
5. Tulis satuan, tahun, sumber. Sebut n untuk survei.
6. Hindari dua sumbu-y; pecah menjadi dua panel.
7. Choropleth: normalisasi (per kapita/per ha), 4–6 kelas, sebut metode klasifikasi.
8. Pembulatan konsisten; total yang tidak pas 100% diberi catatan.

## Rujukan
FT Visual Vocabulary, From Data to Viz, Data Viz Project (lihat berkas 09).
