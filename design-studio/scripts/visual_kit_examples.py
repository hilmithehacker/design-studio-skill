"""Example covers, maps and charts built with cover_kit, map_kit and chart_kit.
All numbers, places and titles are invented; the region is fictional. Photos in assets/examples
keep their licence credit. These are starting points to vary, not templates.

    python visual_kit_examples.py OUTDIR
"""
import json, pathlib, random, sys
from consult_kit import Palette, Page, save, INK, MUTE
from cover_kit import *
from map_kit import GeoMap, small_multiples
import chart_kit as ck

A = pathlib.Path(__file__).resolve().parent.parent / "assets"
EX, GEO = A / "examples", A / "specs" / "fictional_region.geojson"
NAVY = Palette("#1F3A5F", "#1F6F6B", "#5C6570", "#D9A441")
PINE = Palette("#20523F", "#8A5A2B", "#5E5F55", "#E0B44C")
WINE = Palette("#7A1F2B", "#1F5C63", "#6A6063", "#D89B3C")
CRED = json.loads((EX / "credits.json").read_text(encoding="utf-8"))
def pic(n): return EX / f"{n}.jpg"
def cred(*n): return "Photo: " + ", ".join(f"{CRED[k]['author']} ({CRED[k]['license']})" for k in n)

def covers():
    meta = "Name of presenter · Organisation · Month Year"
    wide = [
        full_bleed(NAVY, pic("city"), "Sample report", "A city that stays walkable after dark", "Where lighting, shade and crossings come first", meta, focus=(.5, .5), highlight="after dark", credit=cred("city")),
        diagonal(PINE, pic("hills"), "Field study", "Keeping the upper slopes green", "A three-year plan for water, paths and farms", meta, credit=cred("hills")),
        window(WINE, pic("blenduk"), "Heritage programme", "Old buildings, new daily use", "Five blocks to reopen first, and what each one needs", meta, highlight="daily use", tags=("Survey", "Design", "Budget"), credit=cred("blenduk")),
        card(NAVY, pic("kotalama"), "Proposal", "Shade and seats on every main street", "A small-works programme for one year", meta, credit=cred("kotalama")),
        collage(PINE, [pic("oldtown1"), pic("kotalama"), pic("becak")], "Annual review", "What changed on our streets this year", "Three places, told in pictures and figures", meta, credit=cred("oldtown1", "kotalama", "becak")),
        big_word(WINE, pic("city2"), "Transit", "Sample discussion paper", "Making the first and last kilometre easier to walk", meta, credit=cred("city2")),
    ]
    tall = [
        band(NAVY, pic("tugu"), "Annual report", "Roundabouts that people can cross", "Findings and next steps", meta, number="2026", credit=cred("tugu")),
        full_bleed(PINE, pic("hills"), "Guide", "Planting along the river", "A short manual for neighbourhood teams", meta, size="a4", side="bottom", credit=cred("hills")),
        window(WINE, pic("oldtown2"), "Sample study", "Markets as public rooms", "How trading hours shape the street", meta, size="a4", credit=cred("oldtown2")),
        card(NAVY, pic("becak"), "Briefing", "Room for slow vehicles", "Lanes, stands and crossings", meta, size="a4", light=False, credit=cred("becak")),
    ]
    return wide, tall

def data():
    d = json.loads(GEO.read_text(encoding="utf-8")); r = random.Random(7)
    for f in d["features"]:
        p = f["properties"]; v = p["value"]
        p.update(b=round(r.uniform(5, 60) + v * 2), y1=round(v * r.uniform(.6, .9), 1), y2=round(v * r.uniform(.8, 1.1), 1), y3=v, kind=r.choice(["Homes", "Mixed", "Farm"]))
    return d

def page(pal, title, n):
    return Page(pal, "clean", title, (), 0, n, "Invented sample data on a fictional region.", running="Map kit")

def maps():
    d = data(); names = [f["properties"]["name"] for f in d["features"]]
    top = [f["properties"]["name"] for f in sorted(d["features"], key=lambda f: -f["properties"]["value"])[:3]]
    probe = GeoMap(Page(NAVY), d, 0, 0, 900, 640); r = random.Random(3)
    ll = lambda i: (probe.x0 + (probe.centres[i][0] - probe.ox) / (probe.s * probe.k), probe.y1 - (probe.centres[i][1] - probe.oy) / probe.s)
    cen = [ll(i) for i in range(len(names))]
    pts = [(cen[i][0] + r.gauss(0, .009), cen[i][1] + r.gauss(0, .007)) for i in (2, 3, 8, 9, 10) for _ in range(60)]
    out = []

    p = page(NAVY, "Three districts hold most of the reported cases, all of them along the northern edge", 1)
    m = GeoMap(p, d, 200, 170, 920, 650); m.choropleth(); m.highlight(top)
    br, lo, hi = m.breaks(); e = [lo] + br + [hi]; m.legend(48, 620, [(f"{e[i]:g} – {e[i+1]:g}", c) for i, c in enumerate(m.ramp(5))], "Cases per 1,000")
    for k, n in enumerate(top): m.callout(n, 1180, 210 + k * 130, f"cases per 1,000 in {n}", f"{m.values[m.names.index(n)]:g}", 340)
    m.lens(top[0], 1360, 690, 125, 1.25); m.north(1080, 180); m.scalebar(360, 780); out.append(p)

    p = page(PINE, "Demand flows toward two centres, with Vil. F sending the most trips", 2)
    m = GeoMap(p, d, 40, 170, 1100, 650); m.base(); m.flows([(names[i], names[9], v) for i, v in ((0, 30), (5, 80), (17, 55), (21, 40))] + [(names[i], names[13], v) for i, v in ((19, 70), (7, 35))])
    m.points([(names[9], "Centre A"), (names[13], "Centre B")], kind="building-2" , size=14)
    m.route([cen[i] for i in (1, 4, 9, 13, 18)], dash="12 7")
    m.north(1090, 180); m.scalebar()
    p.heading(1200, 210, 340, "How to read"); p.T(1200, 250, 340, "Arrow width follows the number of trips a day. The dashed line is the proposed bus route.", 17, MUTE, 500, lh=1.5)
    ck.bars(p, 1180, 380, 370, 300, [names[i] for i in (5, 19, 17, 21, 7, 0)], [80, 70, 55, 40, 35, 30], highlight=names[5], label_w=80); out.append(p)

    p = page(WINE, "The same points read three ways: hexagons, soft density and distance bands", 3)
    for k, (t, x) in enumerate((("Hexagon count", 40), ("Density", 550), ("Distance bands", 1060))):
        p.heading(x + 8, 190, 480, t); m = GeoMap(p, d, x, 230, 500, 540); m.base()
        if k == 0: m.hexbin(pts, 13)
        elif k == 1: m.heat(pts[::3], 34, strength=.14)
        else: m.buffers(cen[9], (1.5, 3, 4.5)); m.points([(cen[9], "Clinic"), (cen[2], "Post 1"), (cen[20], "Post 2")], kind="diamond", size=10)
        m.scalebar()
        p.T(x + 8, 700, 470, ("Counts per cell: use when the number matters.", "Smooth surface: use to show where it concentrates.", "Rings by distance: use for service reach.")[k], 17, MUTE, 500, lh=1.45)
    out.append(p)

    p = page(NAVY, "Height shows the count, so the tallest blocks stand out at a glance", 4)
    m = GeoMap(p, d, 120, 190, 1000, 600); m.extrude("b", 150)
    for k, n in enumerate(sorted(names, key=lambda n: -d["features"][names.index(n)]["properties"]["b"])[:2]): m.callout(n, 1200, 250 + k * 150, f"households in {n}", str(d["features"][names.index(n)]["properties"]["b"]), 320)
    p.heading(1200, 580, 340, "When to use it"); p.T(1200, 620, 340, "One value per area and a single message. For exact comparison, use a flat map or ranked bars.", 17, MUTE, 500, lh=1.5)
    out.append(p)

    p = page(PINE, "Four other encodings: symbols, spikes, dots and two variables at once", 5)
    for k, t in enumerate(("Proportional symbols", "Spikes", "Dot density", "Two variables")):
        x, y = 40 + (k % 2) * 770, 170 + (k // 2) * 340; p.heading(x + 8, y, 700, t); m = GeoMap(p, d, x + 140, y + 30, 560, 300)
        if k < 3: m.base(lift=False)
        if k == 0: m.bubbles(max_r=24, legend_xy=(x + 10, y + 230))
        elif k == 1: m.spikes(height=80)
        elif k == 2: m.dot_density(8, [f["properties"]["b"] for f in d["features"]], r=2)
        else: m.bivariate("value", "b", (x + 10, y + 180), ("Cases", "Households"))
    out.append(p)

    p = page(WINE, "Three years side by side show where the count is rising", 6)
    tmp = pathlib.Path(__import__("tempfile").mkdtemp()) / "g.geojson"; tmp.write_text(json.dumps(d), encoding="utf-8")
    small_multiples(p, tmp, 40, 210, 1520, 480, ["y1", "y2", "y3"], ["2024", "2025", "2026"])
    ck.legend(p, 560, 740, [(t, WINE.tint(WINE.a, .1 + .9 * i / 4)) for i, t in enumerate(("Lowest", "Low", "Middle", "High", "Highest"))]); out.append(p)
    return out

def charts():
    out = []
    def pg(pal, title, n): return Page(pal, "clean", title, (), 0, n, "Invented sample data.", running="Chart kit")
    def cell(p, i, t, cols=3):
        w = 1504 / cols; x, y = 48 + (i % cols) * w, 168 + (i // cols) * 336; p.heading(x, y, w - 40, t); return x, y + 36, w - 40, 270
    p = pg(NAVY, "Comparison and time: pick by the question the reader is asking", 1)
    x, y, w, h = cell(p, 0, "Ranking"); ck.bars(p, x, y, w, h, list("ABCDE"), [62, 48, 41, 30, 18], highlight="A", label_w=40)
    x, y, w, h = cell(p, 1, "Before and after"); ck.dumbbell(p, x, y, w, h, list("ABCDE"), [20, 35, 28, 40, 15], [48, 52, 33, 70, 39], label_w=40)
    x, y, w, h = cell(p, 2, "Change in rank or value"); ck.slope(p, x, y, w, h, list("ABCD"), [20, 34, 41, 52], [55, 30, 46, 58], ("2024", "2026"), highlight="A")
    x, y, w, h = cell(p, 3, "Trend with a note"); ck.lines(p, x, y, w, h, [2021, 2022, 2023, 2024, 2025, 2026], [[12, 15, 19, 31, 38, 47], [22, 24, 25, 27, 26, 29]], ["North", "South"], highlight="North", note=(0, 2, "New route opens"), area=True)
    x, y, w, h = cell(p, 4, "Composition"); ck.columns_grouped(p, x, y, w, h, ["2024", "2025", "2026"], [[30, 36, 44], [25, 24, 22], [15, 14, 12]], ["Walk", "Bike", "Car"], stacked=True)
    x, y, w, h = cell(p, 5, "Above and below zero"); ck.diverging(p, x, y, w, h, list("ABCDE"), [18, 9, 3, -6, -14], label_w=40)
    out.append(p)
    p = pg(PINE, "Share, pattern and contribution: one highlight per exhibit", 2)
    x, y, w, h = cell(p, 0, "Share of a whole"); ck.donut(p, x + 110, y + 130, 108, ["Homes", "Shops", "Public", "Other"], [46, 28, 17, 9], "46%", "homes")
    x, y, w, h = cell(p, 1, "Out of a hundred"); ck.waffle(p, x + 20, y + 6, 190, 63, "of trips under 2 km"); ck.gauge(p, x + 355, y + 120, 85, .72, "72%", "of target")
    x, y, w, h = cell(p, 2, "Areas by size"); ck.treemap(p, x, y, w, h, ["Roads", "Drains", "Parks", "Lights", "Signs", "Other"], [40, 25, 14, 10, 7, 4])
    x, y, w, h = cell(p, 3, "Two categories"); ck.heatmap(p, x, y, w, h, ["Mon", "Wed", "Fri", "Sun"], ["06", "09", "12", "15", "18"], [[9, 31, 18, 22, 40], [8, 29, 17, 21, 43], [10, 33, 24, 28, 52], [4, 12, 30, 34, 26]], 50)
    x, y, w, h = cell(p, 4, "What makes up the change"); ck.waterfall(p, x, y, w, h, [("2025", 120), ("New", 34), ("Moved", 12), ("Closed", -21)], "2026")
    x, y, w, h = cell(p, 5, "Actual against target"); ck.bullet(p, x, y + 20, w, [("Lamps", 68, 80, 100), ("Crossings", 45, 40, 100), ("Trees", 30, 70, 100), ("Seats", 82, 90, 100)], 100, 58)
    out.append(p)
    p = pg(WINE, "Relationship, profile and stages", 3)
    x, y, w, h = cell(p, 0, "Priority quadrant"); ck.scatter(p, x, y + 14, w, h - 14, [(2, 8, "A", True), (7, 7, "B", False), (3, 3, "C", False), (7.2, 4.1, "D", False), (5, 6, "E", False), (6.5, 8.5, "F", True)], "cost", "benefit", ("Do first", "Plan", "Easy extras", "Leave"))
    x, y, w, h = cell(p, 1, "Profile"); ck.radar(p, x + w / 2, y + 112, 92, ["Safety", "Shade", "Access", "Comfort", "Activity"], [[.8, .4, .7, .5, .9], [.5, .7, .4, .8, .5]], ["Street A", "Street B"])
    x, y, w, h = cell(p, 2, "Stages with drop-off"); ck.funnel(p, x, y + 10, w, 240, ["Heard", "Visited", "Joined", "Stayed"], [820, 510, 260, 180])
    x, y, w, h = cell(p, 3, "Milestones"); ck.timeline(p, x, y + 20, w, [("Jan", "Survey", "4 sites"), ("Mar", "Design", "options"), ("Jun", "Build", "phase 1"), ("Sep", "Review", "results")], 230)
    x, y, w, h = cell(p, 4, "A loop"); ck.cycle(p, x + w / 2, y + 142, 74, [("search", "Observe"), ("users", "Discuss"), ("target", "Try"), ("chart-line", "Measure")])
    x, y, w, h = cell(p, 5, "Hierarchy"); ck.tree(p, x, y + 8, w, "Programme", [("Streets", ["Shade", "Seats"]), ("Water", ["Drains", "Ponds"]), ("Light", ["Lamps", "Paths"])])
    out.append(p)
    return out

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "visual_kit_out")
    wide, tall = covers()
    save_covers(wide, out / "covers_wide", name="wide"); save_covers(tall, out / "covers_a4", name="tall", scale=1)
    save(maps(), out / "maps"); save(charts(), out / "charts")
