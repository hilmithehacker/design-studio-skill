#!/usr/bin/env python3
"""Pustaka tata letak & resep halaman.
  python templates.py list                         -> semua tata letak & resep
  python templates.py new eksekutif peta kebijakan -o spec.yaml [--theme x]
Di spec: {layout: bento, template: hero-kiri-3, blocks: [...tanpa 'at']}; 'template: auto' memilih sendiri.
'mirror: x|y|xy' mencerminkan tata letak apa pun."""
import argparse, copy, sys

def L(s): return [[int(v) for v in q.split(",")] for q in s.split()]
# grid 12 x 6 (16:9 & lanskap)
WIDE = {
 "penuh": "0,0,12,6",
 "belah": "0,0,6,6 6,0,6,6", "belah-7-5": "0,0,7,6 7,0,5,6", "hero-kiri": "0,0,8,6 8,0,4,6", "atas-bawah": "0,0,12,3 0,3,12,3",
 "kolom-3": "0,0,4,6 4,0,4,6 8,0,4,6", "hero-kiri-2": "0,0,8,6 8,0,4,3 8,3,4,3", "hero-kanan-2": "0,0,4,3 0,3,4,3 4,0,8,6",
 "hero-atas-2": "0,0,12,3 0,3,6,3 6,3,6,3", "tengah-lebar": "0,0,3,6 3,0,6,6 9,0,3,6",
 "hero-kiri-3": "0,0,7,6 7,0,5,2 7,2,5,2 7,4,5,2", "kuadran": "0,0,6,3 6,0,6,3 0,3,6,3 6,3,6,3", "pita-kpi-2": "0,0,12,2 0,2,7,4 7,2,5,4",
 "hero-atas-3": "0,0,12,3 0,3,4,3 4,3,4,3 8,3,4,3", "zigzag-4": "0,0,7,3 7,0,5,3 0,3,5,3 5,3,7,3", "kolom-4": "0,0,3,6 3,0,3,6 6,0,3,6 9,0,3,6",
 "peta-3": "0,0,8,6 8,0,4,2 8,2,4,2 8,4,4,2", "bento-5": "0,0,5,4 5,0,7,2 5,2,4,4 9,2,3,4 0,4,5,2", "kpi-3-hero": "0,0,4,2 4,0,4,2 8,0,4,2 0,2,8,4 8,2,4,4",
 "kiri-tinggi-4": "0,0,4,6 4,0,4,3 8,0,4,3 4,3,4,3 8,3,4,3", "tiga-dua": "0,0,4,3 4,0,4,3 8,0,4,3 0,3,6,3 6,3,6,3",
 "kpi-4-2": "0,0,3,2 3,0,3,2 6,0,3,2 9,0,3,2 0,2,7,4 7,2,5,4", "enam": "0,0,4,3 4,0,4,3 8,0,4,3 0,3,4,3 4,3,4,3 8,3,4,3",
 "hero-tengah-4": "0,0,3,3 0,3,3,3 3,0,6,6 9,0,3,3 9,3,3,3", "bento-6": "0,0,5,3 5,0,4,3 9,0,3,3 0,3,3,3 3,3,5,3 8,3,4,3",
 "kpi-4-hero-2": "0,0,3,2 0,2,3,2 0,4,3,2 3,0,6,6 9,0,3,3 9,3,3,3", "mozaik-7": "0,0,4,2 4,0,4,4 8,0,4,2 0,2,4,4 8,2,4,4 4,4,2,2 6,4,2,2",
 "dasbor-8": "0,0,3,2 3,0,3,2 6,0,3,2 9,0,3,2 0,2,6,4 6,2,3,4 9,2,3,2 9,4,3,2", "dasbor-9": "0,0,4,2 4,0,4,2 8,0,4,2 0,2,4,2 4,2,4,4 8,2,4,2 0,4,4,2 8,4,4,2",
}
# grid 12 x 16 (potret A4..A1)
TALL = {
 "p-tumpuk-3": "0,0,12,5 0,5,12,6 0,11,12,5", "p-hero-atas": "0,0,12,8 0,8,6,8 6,8,6,8", "p-laporan": "0,0,12,3 0,3,7,7 7,3,5,7 0,10,12,6",
 "p-dua-kolom": "0,0,6,8 6,0,6,5 0,8,6,8 6,5,6,6 6,11,6,5", "p-peta": "0,0,12,9 0,9,4,7 4,9,4,7 8,9,4,7",
 "p-kpi": "0,0,4,3 4,0,4,3 8,0,4,3 0,3,12,6 0,9,6,7 6,9,6,7", "p-poster-8": "0,0,8,6 8,0,4,6 0,6,4,5 4,6,8,5 0,11,4,5 4,11,4,5 8,11,4,3 8,14,4,2",
 "p-majalah": "0,0,5,10 5,0,7,4 5,4,7,6 0,10,12,6",
}
LAYOUTS = {n: {"grid": [12, 6], "slots": L(s)} for n, s in WIDE.items()} | {n: {"grid": [12, 16], "slots": L(s)} for n, s in TALL.items()}

def apply(page, portrait, index=0):
    """isi 'at' & 'grid' dari nama template; 'auto' = berdasarkan jumlah blok, digilir antar-halaman"""
    name = page.get("template")
    if not name: return page
    blocks = page["blocks"]; n = len(blocks)
    if name == "auto":
        cand = [k for k, v in LAYOUTS.items() if len(v["slots"]) == n and k.startswith("p-") == portrait]
        if not cand: cand = [k for k, v in LAYOUTS.items() if len(v["slots"]) == n]
        if not cand: raise SystemExit(f"tidak ada template untuk {n} blok; tulis 'at' manual")
        name = cand[index % len(cand)]
    if name not in LAYOUTS: raise SystemExit(f"template tidak dikenal: {name} (lihat: templates.py list)")
    slots = LAYOUTS[name]["slots"]
    if n != len(slots): raise SystemExit(f"template {name} perlu {len(slots)} blok, ada {n}")
    page = {**page, "grid": LAYOUTS[name]["grid"], "blocks": [{**b, "at": s} for b, s in zip(blocks, slots)]}
    return page

# ---------- resep halaman (angka di sini CONTOH: wajib diganti data asli) ----------
def B(type, **k): return dict(type=type, **k)
def K(v, lab, st="card", **k): return B("kpi", value=v, label=lab, style=st, **k)
def T(s, body, ic="target", **k): return B("text", title=s, text=body, **k)
def IT(title, rows, **k): return B("items", title=title, items=rows, **k)
def CH(title, kind="bar", **k): return B("chart", title=title, chart=kind, categories=["2022", "2023", "2024", "2025", "2026"], series=[{"name": "Contoh", "values": [42, 48, 55, 61, 70]}], **k)
def R(title, template, *blocks): return dict(layout="bento", title=title, template=template, blocks=list(blocks))
ROWS = [["Temuan pertama", "Tulis bukti dan angkanya"], ["Temuan kedua", "Sebut lokasi dan kelompok terdampak"], ["Temuan ketiga", "Jelaskan implikasi keputusannya"]]
RECIPES = {
 "eksekutif": R("[Kesimpulan utama dalam satu kalimat]", "kpi-4-2", K("[x]", "indikator 1", "accent"), K("[x]", "indikator 2"), K("[x]", "indikator 3"), K("[x]", "indikator 4", "dark"), CH("Tren indikator kunci", "area"), IT("Tiga hal yang perlu diputuskan", ROWS)),
 "profil-wilayah": R("[Apa yang khas dari wilayah ini]", "bento-6", B("popyramid", title="Penduduk (ribu)", groups=["0-14", "15-29", "30-44", "45-59", "60+"], left=[12, 14, 13, 9, 5], right=[11, 14, 13, 10, 6]), B("treemap", title="Guna lahan", items=[["Permukiman", 41], ["Sawah", 27], ["Tambak", 18], ["Industri", 9], ["RTH", 5]]), K("[x]", "luas wilayah (ha)", "accent"), B("waffle", title="Mata pencaharian", items=[["Jasa", 46], ["Industri", 34], ["Tani & nelayan", 20]]), CH("Pertumbuhan penduduk", "line"), B("pictogram", title="Akses air", value=7, total=10, glyph="house", cols=5, label="rumah tersambung")),
 "diagnosis": R("[Akar masalah, bukan daftar gejala]", "hero-kiri-2", B("tree", title="Pohon masalah", root="[Masalah inti]", branches=[["Sebab 1", ["Faktor a", "Faktor b"]], ["Sebab 2", ["Faktor c", "Faktor d"]], ["Sebab 3", ["Faktor e", "Faktor f"]]]), B("radar", title="Profil layanan", axes=["Air", "Akses", "Hunian", "RTH", "Ekonomi"], series=[{"name": "Eksisting", "values": [40, 62, 45, 20, 58]}, {"name": "Target", "values": [80, 75, 70, 40, 70]}]), B("dumbbell", title="Kesenjangan", names=["Eksisting", "Target"], rows=[["Air", 61, 90], ["Sanitasi", 55, 85], ["RTH", 9, 30]])),
 "kebijakan": R("[Pilihan kebijakan yang disarankan]", "atas-bawah", B("cards", items=[["Opsi A", "Uraikan manfaat, biaya, dan syarat", "shield"], ["Opsi B", "Uraikan manfaat, biaya, dan syarat", "house"], ["Opsi C", "Uraikan manfaat, biaya, dan syarat", "map-pin"]]), B("table", title="Penilaian opsi", rows=[["Kriteria", "Opsi A", "Opsi B", "Opsi C"], ["Efektivitas", "ball:4", "ball:3", "ball:2"], ["Biaya", "ball:2", "ball:3", "ball:4"], ["Kesiapan", "ball:3", "ball:4", "ball:1"]])),
 "roadmap": R("[Urutan pelaksanaan dan syarat tiap tahap]", "atas-bawah", B("milestones", items=[["2027", "Siapkan", "Data dan regulasi"], ["2028", "Uji coba", "Lokasi percontohan"], ["2029", "Perluas", "Kawasan prioritas"], ["2030", "Evaluasi", "Ukur dampak"]]), B("gantt", title="Jadwal", periods=["TW1", "TW2", "TW3", "TW4"], rows=[["Survei", 1, 1], ["Analisis", 2, 3], ["Konsultasi", 3, 4]])),
 "pasar": R("[Seberapa besar peluangnya]", "hero-kiri-3", B("bubbles", title="Potensi pasar", items=[["Total", "[x]", "seluruh pasar"], ["Terjangkau", "[x]", "bisa dilayani"], ["Sasaran", "[x]", "5 tahun"]]), B("discs", title="Tahapan", items=[["Total", "100"], ["Siap", "60"], ["Target", "25"]]), B("lollipop", title="Segmen", items=[["A", 62], ["B", 48], ["C", 31]]), K("[x]%", "pertumbuhan tahunan", "accent", arrow=True)),
 "anggaran": R("[Ke mana uang pergi dan dari mana]", "kuadran", B("treemap", title="Alokasi", items=[["Drainase", 34], ["Tanggul", 26], ["Air", 18], ["RTH", 12], ["Data", 10]]), B("flow", title="Sumber ke program", links=[["APBD", "Drainase", 34], ["APBD", "RTH", 12], ["APBN", "Tanggul", 26], ["KPBU", "Air", 18]]), B("waterfall", title="Perubahan pagu", steps=[["2025", 80], ["Tambah", 24], ["Efisiensi", -9]], total="2026"), B("waffle", title="Porsi sumber", items=[["APBD", 54], ["APBN", 31], ["KPBU", 15]])),
 "statistik": R("[Hubungan yang ditemukan data]", "hero-kiri-2", B("scatter", title="Hubungan dua variabel", x="variabel X", y="variabel Y", points=[[1, 2.1], [2, 2.6], [3, 3.9], [4, 4.1], [5, 5.6], [6, 5.9], [7, 7.4], [8, 7.6]]), B("heatgrid", title="Matriks korelasi (contoh)", cols=["A", "B", "C"], rows=[["A", 1, .4, .2], ["B", .4, 1, .6], ["C", .2, .6, 1]]), IT("Cara membaca", ROWS)),
 "angka": R("Capaian tahun ini dalam angka", "penuh", B("mosaic", cols=6, rows=3, items=[{"v": "14,8%", "label": "RTH publik", "span": [2, 1]}, {"icon": "trees"}, {"v": "82", "label": "skor"}, {"v": "Rp41 M", "label": "anggaran", "span": [2, 2]}, {"icon": "bus"}, {"v": "12 km", "label": "tanggul", "span": [2, 1]}, {"icon": "recycle"}, {"icon": "users"}, {"v": "6", "label": "program", "span": [2, 1]}, {"icon": "droplets"}, {"icon": "house"}])),
 "ekosistem": R("[Siapa berperan apa]", "hero-kiri-2", B("hub", center="Program", items=[["Pemda", "regulasi", "landmark"], ["Warga", "pengelola", "users"], ["Kampus", "riset", "graduation-cap"], ["Swasta", "pendanaan", "building-2"]]), IT("Peran kunci", ROWS), B("radial", title="Kesiapan mitra", center="skor", items=[["Pemda", 80], ["Warga", 65], ["Kampus", 72], ["Swasta", 40]])),
}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["list", "new"]); ap.add_argument("names", nargs="*")
    ap.add_argument("-o", "--out", default="spec.yaml"); ap.add_argument("--theme", default="pesisir-rob"); a = ap.parse_args()
    if a.cmd == "list":
        for n, v in LAYOUTS.items(): print(f"tata letak  {n:16s} {len(v['slots'])} blok")
        for n, v in RECIPES.items(): print(f"resep       {n:16s} {v['title']}")
        return
    import yaml
    bad = [n for n in a.names if n not in RECIPES]
    if bad or not a.names: sys.exit(f"resep tidak dikenal: {bad}. Pilihan: {', '.join(RECIPES)}")
    pages = [{"layout": "cover", "style": "glass", "title": "[Judul]", "subtitle": "[Subjudul]", "meta": "[Tahun]"}] + [copy.deepcopy(RECIPES[n]) for n in a.names]
    with open(a.out, "w", encoding="utf-8") as f: yaml.safe_dump({"theme": a.theme, "org": "[Organisasi]", "pages": pages}, f, allow_unicode=True, sort_keys=False, width=110)
    print("ditulis", a.out, "- ganti semua [..] dan angka contoh")

if __name__ == "__main__": main()
