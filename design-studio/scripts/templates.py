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
        if not cand: raise SystemExit(f"no template for {n} blocks; write 'at' manually")
        name = cand[index % len(cand)]
    if name not in LAYOUTS: raise SystemExit(f"unknown template: {name} (see: templates.py list)")
    slots = LAYOUTS[name]["slots"]
    if n != len(slots): raise SystemExit(f"template {name} needs {len(slots)} blocks, got {n}")
    page = {**page, "grid": LAYOUTS[name]["grid"], "blocks": [{**b, "at": s} for b, s in zip(blocks, slots)]}
    return page

# ---------- resep halaman (angka di sini CONTOH: wajib diganti data asli) ----------
def B(type, **k): return dict(type=type, **k)
def K(v, lab, st="card", **k): return B("kpi", value=v, label=lab, style=st, **k)
def T(s, body, ic="target", **k): return B("text", title=s, text=body, **k)
def IT(title, rows, **k): return B("items", title=title, items=rows, **k)
def CH(title, kind="bar", **k): return B("chart", title=title, chart=kind, categories=["2022", "2023", "2024", "2025", "2026"], series=[{"name": "Sample", "values": [42, 48, 55, 61, 70]}], **k)
def R(title, template, *blocks): return dict(layout="bento", title=title, template=template, blocks=list(blocks))
ROWS = [["First finding", "State the evidence and figure"], ["Second finding", "Name the place and affected group"], ["Third finding", "Explain what it means for the decision"]]
RECIPES = {
"executive": R("[Main conclusion in one sentence]", "kpi-4-2", K("[x]", "indicator 1", "accent"), K("[x]", "indicator 2"), K("[x]", "indicator 3"), K("[x]", "indicator 4", "dark"), CH("Key indicator trend", "area"), IT("Three things to decide", ROWS)),
 "area-profile": R("[What is distinctive about this area]", "bento-6", B("popyramid", title="Population (thousand)", groups=["0-14", "15-29", "30-44", "45-59", "60+"], left=[12, 14, 13, 9, 5], right=[11, 14, 13, 10, 6]), B("treemap", title="Land use", items=[["Housing", 41], ["Rice fields", 27], ["Fish ponds", 18], ["Industry", 9], ["Green", 5]]), K("[x]", "area (ha)", "accent"), B("waffle", title="Livelihoods", items=[["Services", 46], ["Industry", 34], ["Farm & fishing", 20]]), CH("Population growth", "line"), B("pictogram", title="Water access", value=7, total=10, glyph="house", cols=5, label="homes connected")),
 "diagnosis": R("[Root causes, not a list of symptoms]", "hero-kiri-2", B("tree", title="Problem tree", root="[Core problem]", branches=[["Cause 1", ["Factor a", "Factor b"]], ["Cause 2", ["Factor c", "Factor d"]], ["Cause 3", ["Factor e", "Factor f"]]]), B("radar", title="Service profile", axes=["Water", "Access", "Housing", "Green", "Economy"], series=[{"name": "Current", "values": [40, 62, 45, 20, 58]}, {"name": "Target", "values": [80, 75, 70, 40, 70]}]), B("dumbbell", title="Gap", names=["Current", "Target"], rows=[["Water", 61, 90], ["Sanitation", 55, 85], ["Green", 9, 30]])),
 "policy": R("[Recommended policy option]", "atas-bawah", B("cards", items=[["Option A", "Describe benefit, cost and conditions", "shield"], ["Option B", "Describe benefit, cost and conditions", "house"], ["Option C", "Describe benefit, cost and conditions", "map-pin"]]), B("table", title="Option scoring", rows=[["Criterion", "Option A", "Option B", "Option C"], ["Effectiveness", "ball:4", "ball:3", "ball:2"], ["Cost", "ball:2", "ball:3", "ball:4"], ["Readiness", "ball:3", "ball:4", "ball:1"]])),
 "roadmap": R("[Delivery order and conditions per stage]", "atas-bawah", B("milestones", items=[["2027", "Prepare", "Data and rules"], ["2028", "Pilot", "Trial sites"], ["2029", "Expand", "Priority areas"], ["2030", "Evaluate", "Measure impact"]]), B("gantt", title="Schedule", periods=["Q1", "Q2", "Q3", "Q4"], rows=[["Survey", 1, 1], ["Analysis", 2, 3], ["Consultation", 3, 4]])),
 "market": R("[How big is the opportunity]", "hero-kiri-3", B("bubbles", title="Market potential", items=[["Total", "[x]", "whole market"], ["Serviceable", "[x]", "can be served"], ["Target", "[x]", "5 years"]]), B("discs", title="Stages", items=[["Total", "100"], ["Ready", "60"], ["Target", "25"]]), B("lollipop", title="Segments", items=[["A", 62], ["B", 48], ["C", 31]]), K("[x]%", "annual growth", "accent", arrow=True)),
 "budget": R("[Where the money goes and comes from]", "kuadran", B("treemap", title="Allocation", items=[["Drainage", 34], ["Seawall", 26], ["Water", 18], ["Green", 12], ["Data", 10]]), B("flow", title="Source to program", links=[["Local", "Drainage", 34], ["Local", "Green", 12], ["National", "Seawall", 26], ["PPP", "Water", 18]]), B("waterfall", title="Ceiling change", steps=[["2025", 80], ["Added", 24], ["Savings", -9]], total="2026"), B("waffle", title="Funding share", items=[["Local", 54], ["National", 31], ["PPP", 15]])),
 "statistics": R("[Relationship found in the data]", "hero-kiri-2", B("scatter", title="Two variables", x="variable X", y="variable Y", points=[[1, 2.1], [2, 2.6], [3, 3.9], [4, 4.1], [5, 5.6], [6, 5.9], [7, 7.4], [8, 7.6]]), B("heatgrid", title="Correlation matrix (sample)", cols=["A", "B", "C"], rows=[["A", 1, .4, .2], ["B", .4, 1, .6], ["C", .2, .6, 1]]), IT("How to read it", ROWS)),
 "numbers": R("This year in numbers", "penuh", B("mosaic", cols=6, rows=3, items=[{"v": "14.8%", "label": "public green", "span": [2, 1]}, {"icon": "trees"}, {"v": "82", "label": "score"}, {"v": "Rp41B", "label": "budget", "span": [2, 2]}, {"icon": "bus"}, {"v": "12 km", "label": "seawall", "span": [2, 1]}, {"icon": "recycle"}, {"icon": "users"}, {"v": "6", "label": "programs", "span": [2, 1]}, {"icon": "droplets"}, {"icon": "house"}])),
 "ecosystem": R("[Who plays which role]", "hero-kiri-2", B("hub", center="Program", items=[["Government", "rules", "landmark"], ["Residents", "operators", "users"], ["University", "research", "graduation-cap"], ["Private", "funding", "building-2"]]), IT("Key roles", ROWS), B("radial", title="Partner readiness", center="score", items=[["Government", 80], ["Residents", 65], ["University", 72], ["Private", 40]])),
}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["list", "new"]); ap.add_argument("names", nargs="*")
    ap.add_argument("-o", "--out", default="spec.yaml"); ap.add_argument("--theme", default="pesisir-rob"); a = ap.parse_args()
    if a.cmd == "list":
        for n, v in LAYOUTS.items(): print(f"layout  {n:16s} {len(v['slots'])} blocks")
        for n, v in RECIPES.items(): print(f"recipe  {n:16s} {v['title']}")
        return
    import yaml
    bad = [n for n in a.names if n not in RECIPES]
    if bad or not a.names: sys.exit(f"unknown recipe: {bad}. Choices: {', '.join(RECIPES)}")
    pages = [{"layout": "cover", "style": "glass", "title": "[Title]", "subtitle": "[Subtitle]", "meta": "[Year]"}] + [copy.deepcopy(RECIPES[n]) for n in a.names]
    with open(a.out, "w", encoding="utf-8") as f: yaml.safe_dump({"theme": a.theme, "org": "[Organisation]", "pages": pages}, f, allow_unicode=True, sort_keys=False, width=110)
    print("wrote", a.out, "- replace every [..] and sample figure")

if __name__ == "__main__": main()
