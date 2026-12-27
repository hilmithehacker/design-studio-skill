"""Studio templates: dense, visual 16:9 pages (maps, charts, diagrams) from one YAML file.
Usage: python build_studio.py spec.yaml -o out/ [--theme pesisir-monsoon] [--pptx deck.pptx]
Outputs one PNG per page; --pptx also writes a deck whose text boxes stay editable.
Needs: playwright (chromium), pillow, pyyaml, python-pptx."""
import argparse, json, math, pathlib, random
import yaml
from PIL import Image, ImageOps
from web_render import render, halaman, ASET
from web_fx import uri
import viz as V
from viz import box, text, svg, path, circle, rect, poly, grad, icon, badge, mix

W, H, M = 1600, 900, 60
C = {}; DOC = {}; BASE = pathlib.Path(".")

def theme(name):
    t = json.loads((ASET.parent / "themes.json").read_text(encoding="utf-8"))[name]
    d = dict(dark=t["dark"], a=t["accent"], b=t["accent2"], h=t["highlight"], ink=t["ink"], mute=t["muted"], bg=t["bg"], soft=t["surface"])
    d["ramp"] = [mix("#ffffff", d["a"], x) for x in (.16, .34, .55, .78)] + [mix(d["a"], d["dark"], .35)]
    d["grey"] = mix("#ffffff", d["ink"], .14)
    return d

def font_css():
    import base64
    b = base64.b64encode((ASET / "plusjakartasans-latin-var.woff2").read_bytes()).decode()
    return f"@font-face{{font-family:'Plus Jakarta Sans';font-weight:200 800;src:url(data:font/woff2;base64,{b}) format('woff2')}} .grain{{opacity:.18}}"

def photo(src, x, y, w, h, style="", focus=(.5, .5)):
    im = ImageOps.exif_transpose(Image.open(BASE / src)).convert("RGB")
    im = ImageOps.fit(im, (int(w * 1.5), int(h * 1.5)), Image.LANCZOS, centering=tuple(focus))
    return box(x, y, w, h, "overflow:hidden;" + style, f"<img class='cover' src='{uri(im)}'>")

def shadow(x, y, w, h, r=20, bg="#fff", extra=""):
    return box(x, y, w, h, f"background:{bg};border-radius:{r}px;box-shadow:0 18px 40px rgba(10,25,49,.12),0 3px 10px rgba(10,25,49,.07);{extra}")

def bg_light(seed=1.7):
    return (box(0, 0, W, H, f"background:linear-gradient(155deg,#fff 30%,{mix('#ffffff', C['a'], .07)})")
            + svg(V.contours(1540, -30, C["a"], 11, 60, 28, .14, seed) + V.dots(M, H - 26, 16, 1, C["a"], 11, 2, .45)))

def header(p, n, dark=False, w=1100, right=W - M):
    ink = "#fff" if dark else C["ink"]; mute = mix(C["dark"], "#ffffff", .68) if dark else C["mute"]
    acc = mix(C["h"], "#ffffff", .25) if dark else C["a"]
    o = svg(rect(M, 36, 26, 8, C["h"], 4) + rect(M + 30, 36, 8, 8, C["b"], 4))
    o += text(M + 48, 30, 0, p.get("kicker", "").upper(), 14, acc, 800, extra="letter-spacing:2.4px")
    o += text(M, 58, w, p["title"], 38, ink, 800, extra="letter-spacing:-1.1px", lh=1.12)
    if p.get("subtitle"): o += text(M, 112, w, p["subtitle"], 17, mute, 500)
    o += text(right - 900, H - 36, 900, f"{p.get('source', DOC.get('source', ''))}   {n:02d}", 12, mute, 500, "right")
    return o

def legend(x, y, items, ink, gap=150):
    o, sh = "", ""
    for i, (lab, c) in enumerate(items):
        sh += rect(x + i * gap, y + 3, 14, 14, c, 4); o += text(x + i * gap + 21, y, 0, lab, 13, ink, 600)
    return svg(sh) + o

# ================= pages =================
def cover(p, n):
    o = box(0, 0, W, H, f"background:{C['dark']}") + photo(p["image"], 420, 0, 1180, H, focus=p.get("focus", (.5, .5)))
    o += box(420, 0, 1180, H, f"background:linear-gradient(90deg,{C['dark']} 0%,{C['dark']}cc 18%,{C['dark']}22 55%,{C['dark']}00),linear-gradient(0deg,{C['dark']}e6,{C['dark']}00 45%)")
    o += svg(V.contours(60, 40, "#ffffff", 14, 50, 30, .09) + V.dots(M, 470, 22, 3, C["h"], 14, 2, .55))
    reg = V.Region(BASE / p["geojson"], 800, 380, 700, 420); f = reg.iso(1185, 660, .98, .55, -.12)
    cls, _ = reg.classes(5)
    tops = [mix("#ffffff", C["a"], (.12, .3, .5, .72, .95)[c]) for c in cls]
    hi = reg.names.index(p["focus_area"]) if p.get("focus_area") in reg.names else None
    hs = [14 + c * 9 for c in cls]
    if hi is not None: tops[hi] = C["h"]; hs[hi] = 92
    shadow_ = "".join(path(reg.d(i, f), "#000", extra="opacity='.35' transform='translate(12,26)'") for i in range(len(reg.names)))
    o += svg(f"<g style='filter:blur(10px)'>{shadow_}</g>" + reg.extrude(f, hs, tops, C["dark"]))
    if hi is not None:
        x, y = f(reg.centroids[hi]); y -= hs[hi]
        o += svg(path(f"M{x},{y} L{x},{y-105} L{x+40},{y-105}", stroke="#fff", sw=1.6) + circle(x, y, 6, "#fff"))
        o += text(x + 50, y - 126, 0, p["focus_area"], 20, "#fff", 800, extra="text-shadow:0 2px 12px #000") + text(x + 50, y - 99, 0, p.get("focus_note", ""), 13, "#dbe7ff", 600)
    o += text(M, 74, 0, p.get("kicker", "").upper(), 15, mix(C["h"], "#ffffff", .2), 800, extra="letter-spacing:3px")
    o += text(M - 4, 120, 800, p["title"], 80, "#fff", 800, extra="letter-spacing:-3px", lh=1.02)
    o += text(M, 120 + 82 * p.get("title_lines", 3) + 28, 560, p.get("subtitle", ""), 20, "#cdd9f0", 500, lh=1.5)
    sh = ""
    for i, s in enumerate(p["stats"]):
        x = M + i * 215
        if len(set(s["trend"])) > 1: sh += V.spark(x, 728, 160, 36, s["trend"], mix(C["h"], "#ffffff", .15), f"cv{i}")
        o += text(x, 778, 0, s["value"], 40, "#fff", 800, extra="letter-spacing:-1px") + text(x, 830, 190, s["label"], 13, "#aebfdd", 600)
    o += svg(sh) + text(W - M - 900, H - 36, 900, p.get("source", ""), 12, "#c5d3ee", 500, "right")
    return o

def map_dashboard(p, n):
    o = bg_light() + header(p, n)
    sh = ""
    for i, k in enumerate(p["kpis"]):
        y = 168 + i * 226; col = [C["a"], C["b"], C["h"]][i % 3]
        sh += badge(k["icon"], M + 26, y + 26, 26, col, mix(col, C["dark"], .35), f"kp{i}")
        o += text(M + 64, y + 4, 230, k["label"], 14, C["mute"], 700, lh=1.3)
        o += text(M - 2, y + 62, 0, k["value"], 52, C["ink"], 800, extra="letter-spacing:-2px")
        o += text(M, y + 130, 290, k["note"], 13, col, 700)
        sh += V.spark(M, y + 158, 270, 36, k["trend"], col, f"ks{i}")
    reg = V.Region(BASE / p["geojson"], 380, 250, 740, 500)
    sh += V.contours(750, 500, C["a"], 7, 250, 36, .09, 4) + reg.flat(C["ramp"])
    cards = [(390, 165), (920, 165), (390, 725), (920, 725)]
    for (name, note), (cx, cy) in zip(p["callouts"], cards):
        i = reg.names.index(name); px, py = reg.centroids[i]
        ex, ey = cx + 95, cy + (76 if cy < 450 else 0)
        sh += path(f"M{px:.1f},{py:.1f} L{ex},{ey + (22 if cy < 450 else -22)} L{ex},{ey}", stroke=C["ink"], sw=1.2) + circle(px, py, 6, "#fff", C["ink"], 2.5)
        o_c = shadow(cx, cy, 200, 76, 14)
        o_c += text(cx + 16, cy + 9, 0, name, 13, C["mute"], 700) + text(cx + 16, cy + 27, 0, f"{reg.values[i]:,.0f} {p['unit']}", 21, C["a"], 800) + text(cx + 16, cy + 54, 0, note, 11, C["mute"], 600)
        o += o_c
    _, br = reg.classes(5)
    for i in range(5):
        sh += rect(600 + i * 68, 818, 64, 12, C["ramp"][i], 3)
        o += text(600 + i * 68, 834, 0, f"{br[i]:,.0f}", 11, C["mute"], 600)
    o += text(600, 795, 0, p["legend"], 12, C["ink"], 800)
    # right panel
    X = 1160
    o += shadow(X, 160, 380, 690, 26)
    o += text(X + 28, 184, 0, p["rank_title"], 17, C["ink"], 800)
    order = sorted(range(len(reg.names)), key=lambda i: -reg.values[i])[:7]; top = reg.values[order[0]]
    for j, i in enumerate(order):
        y = 222 + j * 37
        o += text(X + 28, y + 2, 96, reg.names[i], 13, C["mute"], 600, "right")
        sh2 = rect(X + 134, y + 3, 170, 16, C["soft"], 8) + rect(X + 134, y + 3, 170 * reg.values[i] / top, 16, C["a"] if j < 3 else mix("#ffffff", C["a"], .45), 8)
        o += svg(sh2) + text(X + 312, y + 2, 0, f"{reg.values[i]:,.0f}", 13, C["ink"], 800)
    d = p["donut"]; cols = [C["a"], C["b"], C["h"], C["grey"]]
    o += text(X + 28, 502, 0, d["title"], 17, C["ink"], 800)
    o += svg(V.donut(X + 118, 640, 90, 30, d["values"], cols))
    o += text(X + 68, 614, 100, d["center"], 28, C["ink"], 800, "center") + text(X + 68, 650, 100, d["center_label"], 11, C["mute"], 700, "center")
    for i, (lab, val) in enumerate(zip(d["labels"], d["values"])):
        y = 570 + i * 38
        o += svg(rect(X + 232, y + 3, 12, 12, cols[i], 4)) + text(X + 252, y, 0, f"{lab}  {val}%", 13, C["ink"], 700)
    o += text(X + 28, 758, 324, p["takeaway"], 14, C["ink"], 700, lh=1.5)
    return _layer(o, sh, p, n)

def trend(p, n):
    o = bg_light(3.1) + header(p, n, w=980, right=1110)
    x0, y0, cw, ch = M + 44, 196, 940, 350
    yrs = p["years"]; hi = p["ymax"]; fc = p["forecast_from"]
    X = lambda i: x0 + i * cw / (len(yrs) - 1); Y = lambda v: y0 + ch - v / hi * ch
    sh = rect(X(fc), y0 - 10, X(len(yrs) - 1) - X(fc), ch + 10, mix("#ffffff", C["h"], .1), 10)
    for k in range(5):
        v = hi * k / 4; sh += path(f"M{x0},{Y(v):.1f} L{x0+cw},{Y(v):.1f}", stroke=C["grey"], sw=1, extra="stroke-dasharray='3 5'")
        o += text(M - 6, Y(v) - 9, 40, f"{v:g}", 12, C["mute"], 600, "right")
    for i, yr in enumerate(yrs): o += text(X(i) - 30, y0 + ch + 10, 60, str(yr), 12, C["mute"], 700, "center")
    for j, s in enumerate(p["series"]):
        col = [C["a"], C["b"]][j]; pts = [(X(i), Y(v)) for i, v in enumerate(s["values"])]
        sh += grad(f"tr{j}", col, col, .30 - j * .12, 0) + path(V.smooth(pts) + f" L{X(len(yrs)-1)},{Y(0)} L{X(0)},{Y(0)} Z", f"url(#tr{j})")
        sh += f"<clipPath id='past{j}'><rect x='0' y='0' width='{X(fc)}' height='900'/></clipPath><clipPath id='fut{j}'><rect x='{X(fc)}' y='0' width='1600' height='900'/></clipPath>"
        sh += path(V.smooth(pts), stroke=col, sw=3.4, extra=f"clip-path='url(#past{j})'") + path(V.smooth(pts), stroke=col, sw=3, extra=f"clip-path='url(#fut{j})' stroke-dasharray='9 7'")
        sh += "".join(circle(x, y, 4.5, "#fff", col, 2.4) for x, y in pts)
    for a in p["notes"]:
        px, py = X(a["at"]), Y(p["series"][a.get("series", 0)]["values"][a["at"]])
        bx, by = px - 90, py - 100
        sh += path(f"M{px},{py-8} L{px},{by+52}", stroke=C["ink"], sw=1.2) + rect(bx, by, 180, 54, C["dark"], 12)
        o += text(bx, by + 7, 180, a["value"], 18, "#fff", 800, "center") + text(bx, by + 32, 180, a["text"], 11, "#c9d6ee", 600, "center")
    o += legend(x0, 156, [(s["name"], [C["a"], C["b"]][j]) for j, s in enumerate(p["series"])], C["ink"], 190)
    o += text(X(len(yrs) - 1) - 100, y0 + ch - 24, 0, "Projection", 12, mix(C["h"], C["ink"], .3), 800)
    # driver chain
    o += text(M, 602, 0, p["chain_title"], 19, C["ink"], 800)
    xs = [M + 40 + i * 262 for i in range(len(p["chain"]))]
    sh += path(V.smooth([(x, 690 + (14 if i % 2 else -6)) for i, x in enumerate(xs)]), stroke=C["a"], sw=2.4, extra="stroke-dasharray='2 8' stroke-linecap='round'")
    for i, (x, c) in enumerate(zip(xs, p["chain"])):
        y = 690 + (14 if i % 2 else -6); col = [C["a"], C["b"], C["h"], C["dark"]][i % 4]
        sh += circle(x, y, 44, mix("#ffffff", col, .14)) + badge(c["icon"], x, y, 32, col, mix(col, C["dark"], .4), f"ch{i}")
        o += text(x - 40, 752, 220, c["title"], 16, C["ink"], 800) + text(x - 40, 776, 215, c["text"], 13, C["mute"], 500, lh=1.45)
    # side panel
    X0 = 1140; side = ""
    o += box(X0, 0, W - X0, H, f"background:linear-gradient(170deg,{C['dark']},{mix(C['dark'], C['a'], .55)})")
    mark = len(o)
    g = p["gauge"]; lite = "#c4d3ef"
    side += V.contours(1590, 880, "#ffffff", 9, 40, 30, .10, 5) + V.gauge(1370, 250, 140, g["value"] / 100, C["h"], mix(C["b"], "#ffffff", .35), mix(C["dark"], "#ffffff", .14), "gg", 26)
    o += text(X0 + 40, 52, 380, g["title"], 18, "#fff", 800)
    o += text(1270, 182, 200, f"{g['value']}%", 58, "#fff", 800, "center", "letter-spacing:-2px") + text(1250, 268, 240, g["label"], 13, lite, 600, "center")
    o += text(X0 + 40, 330, 380, g["note"], 15, lite, 500, lh=1.55)
    for i, s in enumerate(p["minis"]):
        y = 448 + i * 122
        side += path(f"M{X0+40},{y} L{W-40},{y}", stroke="#fff", sw=1, extra="opacity='.16'")
        side += V.spark(X0 + 230, y + 30, 185, 50, s["trend"], mix(C["h"], "#ffffff", .2), f"mn{i}")
        o += text(X0 + 40, y + 18, 0, s["value"], 36, "#fff", 800) + text(X0 + 40, y + 68, 175, s["label"], 13, lite, 600, lh=1.4)
    o = o[:mark] + svg(side) + o[mark:]
    return _layer(o, sh, p, n, w=980, right=1110)

def _layer(o, sh, p, n, w=1100, right=W - M):
    """put shapes right above the header so labels stay on top"""
    h = header(p, n, w=w, right=right)
    return o.replace(h, h + svg(sh), 1) if h in o else svg(sh) + o

def framework(p, n):
    o = box(0, 0, W, H, f"background:radial-gradient(ellipse at 52% 48%,{mix(C['dark'], C['a'], .6)},{C['dark']} 68%)")
    o += svg(V.contours(800, 440, "#ffffff", 13, 170, 34, .055, 2.4) + V.dots(1430, 40, 8, 5, C["h"], 15, 2, .6))
    o += header(p, n, True)
    lite = "#c4d3ef"; sh = ""
    for x, lab in ((M, p["heads"][0]), (600, p["heads"][1]), (1150, p["heads"][2])):
        o += text(x, 160, 0, lab.upper(), 13, mix(C["h"], "#ffffff", .25), 800, extra="letter-spacing:2.4px")
    ins = p["inputs"]; hubs = p["hubs"]; outs = p["outputs"]
    hy = [268, 448, 628]
    for i, (ic, a, b) in enumerate(ins):
        y = 194 + i * 85; hb = i * len(hubs) // len(ins)
        o += box(M, y, 340, 70, "border-radius:40px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.22)")
        sh += badge(ic, M + 36, y + 35, 25, [C["a"], C["b"], C["h"]][hb % 3], mix([C["a"], C["b"], C["h"]][hb % 3], C["dark"], .3), f"in{i}")
        o += text(M + 74, y + 13, 0, a, 15, "#fff", 800) + text(M + 74, y + 37, 0, b, 12, lite, 500)
        sh += path(f"M{M+340},{y+35} C{M+470},{y+35} {M+450},{hy[hb]} 612,{hy[hb]}", stroke="#fff", sw=1.5, extra="opacity='.4'") + circle(M + 340, y + 35, 4, "#fff")
    for i, h in enumerate(hubs):
        y = hy[i]; col = [C["a"], C["b"], C["h"]][i]
        sh += circle(690, y, 86, "none", "#fff", 1, "opacity='.18' stroke-dasharray='3 6'") + badge(h["icon"], 690, y, 62, mix(col, "#ffffff", .15), mix(col, C["dark"], .25), f"hub{i}")
        o += text(792, y - 30, 250, h["title"], 21, "#fff", 800) + text(792, y + 2, 240, h["text"], 13, lite, 500, lh=1.45)
        sh += V.link(1042, y, 1146, hy[i], mix(col, "#ffffff", .35), 2.4)
    for i, ou in enumerate(outs):
        y = hy[i] - 76; col = [C["a"], C["b"], C["h"]][i]
        o += shadow(1150, y, 390, 152, 22)
        o += text(1176, y + 18, 240, ou["title"], 17, C["ink"], 800)
        o += text(1176, y + 46, 230, ou["text"], 13, C["mute"], 500, lh=1.45)
        o += text(1176, y + 104, 0, ou["value"], 28, col, 800)
        chart = V.spark(1420, y + 90, 96, 42, ou["trend"], col, f"ou{i}") if i != 1 else "".join(rect(1420 + k * 17, y + 132 - v * .42, 11, v * .42, col if k == len(ou["trend"]) - 1 else mix("#ffffff", col, .4), 3) for k, v in enumerate(ou["trend"][-6:]))
        o += svg(chart + circle(1500, y + 36, 24, mix("#ffffff", col, .14)) + icon(ou["icon"], 1486, y + 22, 28, col, 2))
    steps = p["steps"]; sw = (W - 2 * M) / len(steps)
    sh += path(f"M{M+20},752 L{W-M-60},752", stroke="#fff", sw=2, extra="opacity='.25'")
    for i, (a, b) in enumerate(steps):
        x = M + i * sw
        sh += circle(x + 20, 752, 20, C["h"] if i == len(steps) - 1 else mix(C["a"], "#ffffff", .15), C["dark"], 4)
        o += text(x, 741, 40, str(i + 1), 15, "#fff", 800, "center") + text(x, 786, sw - 30, a, 16, "#fff", 800) + text(x, 812, sw - 40, b, 12, lite, 500, lh=1.4)
    return o.replace(header(p, n, True), header(p, n, True) + svg(sh), 1)

def layers(p, n):
    o = bg_light(5.2) + header(p, n)
    reg = V.Region(BASE / p["geojson"], 0, 0, 600, 420); sh = ""
    rnd = random.Random(4); cen = reg.centroids
    edges, seen = [], {0}
    while len(seen) < len(cen):
        _, a, b = min((math.dist(cen[a], cen[b]), a, b) for a in seen for b in range(len(cen)) if b not in seen); seen.add(b); edges.append((a, b))
    cls, _ = reg.classes(5)
    ys = [715, 570, 425, 280]
    for k, lay in enumerate(reversed(p["layers"])):
        f = reg.iso(400, ys[k], 1.0, .40, -.20); kind = lay["kind"]
        col = {"base": C["dark"], "network": C["b"], "points": C["h"], "choropleth": C["a"]}[kind]
        slab = "".join(path(reg.d(i, lambda q: (f(q)[0], f(q)[1] + 16)), mix(col, "#000000", .15), extra="opacity='.25'") for i in range(len(reg.names)))
        face = [C["ramp"][c] for c in cls] if kind == "choropleth" else [mix("#ffffff", col, .12 if kind != "base" else .24)] * len(cls)
        g = slab + "".join(path(reg.d(i, f), face[i], mix("#ffffff", col, .55) if kind != "choropleth" else "#fff", 1.1) for i in range(len(reg.names)))
        if kind == "network":
            for a, b in edges:
                g += path(poly([f(cen[a]), f(cen[b])]), stroke=col, sw=3, extra="stroke-linecap='round'")
            g += "".join(circle(*f(c), 4, "#fff", col, 2) for c in cen)
        if kind == "points":
            for i, c in enumerate(cen):
                for _ in range(rnd.randint(1, 4)):
                    q = f((c[0] + rnd.uniform(-20, 20), c[1] + rnd.uniform(-18, 18)))
                    g += circle(*q, 9, col, extra="opacity='.22'") + circle(*q, 4, col, "#fff", 1.2)
        sh += g
        ex, ey = 735, ys[k]
        tip = max((f(q) for r in reg.rings for ring in r for q in ring), key=lambda q: q[0] - abs(q[1] - ey) * 2.5)
        sh += path(f"M{tip[0]:.1f},{tip[1]:.1f} L{ex},{ey}", stroke=col, sw=1.4) + circle(*tip, 5, col, "#fff", 2) + badge(lay["icon"], ex + 24, ey, 24, col, mix(col, C["dark"], .4), f"ly{k}")
        o += text(ex + 60, ey - 24, 0, lay["title"], 18, C["ink"], 800) + text(ex + 60, ey + 4, 220, lay["text"], 13, C["mute"], 500, lh=1.4)
    # right: radar + heat matrix
    X = 1090; r = p["radar"]
    o += shadow(X, 150, 450, 370, 26) + text(X + 28, 172, 0, r["title"], 17, C["ink"], 800)
    body, lab = V.radar(1315, 362, 116, [s["values"] for s in r["series"]], [C["a"], C["h"]], C["ink"])
    o += svg(body)
    for (x, y), a in zip(lab, r["axes"]): o += text(x - 60, y - 9, 120, a, 12, C["mute"], 700, "center")
    o += legend(X + 265, 174, [(s["name"], [C["a"], C["h"]][i]) for i, s in enumerate(r["series"])], C["ink"], 88)
    m = p["matrix"]; o += text(X, 548, 0, m["title"], 17, C["ink"], 800)
    cw = 320 / len(m["cols"])
    for j, c in enumerate(m["cols"]): o += text(X + 130 + j * cw, 584, cw, c, 12, C["mute"], 700, "center")
    for i, (name, vals) in enumerate(m["rows"]):
        y = 608 + i * 47
        o += text(X, y + 12, 122, name, 13, C["ink"], 700)
        for j, v in enumerate(vals):
            o += svg(rect(X + 130 + j * cw + 3, y, cw - 6, 41, C["ramp"][min(4, v // 20)], 9))
            o += text(X + 130 + j * cw, y + 11, cw, str(v), 14, "#fff" if v >= 60 else C["ink"], 800, "center")
    return _layer(o, sh, p, n)

def flows(p, n):
    o = bg_light(.6) + header(p, n)
    cats = p["categories"]; mat = p["matrix"]; cols = [C["b"], C["h"], C["a"], mix(C["a"], "#ffffff", .5), C["dark"]][:len(cats)]
    left = [sum(r) for r in mat]; right = [sum(mat[i][j] for i in range(len(cats))) for j in range(len(cats))]
    top, hh, gap = 200, 600, 16; k = (hh - gap * (len(cats) - 1)) / sum(left)
    xl, xr, bw = 230, 830, 26
    ly, ry = [], []; y = top
    for v in left: ly.append(y); y += v * k + gap
    y = top
    for v in right: ry.append(y); y += v * k + gap
    sh, lo, ro = "", ly[:], ry[:]
    for i in range(len(cats)):
        for j in range(len(cats)):
            t = mat[i][j] * k
            if t: sh += V.ribbon(xl + bw, lo[i], xr, ro[j], t, cols[i], .62 if i != j else .28); lo[i] += t; ro[j] += t
    for i, c in enumerate(cats):
        sh += rect(xl, ly[i], bw, left[i] * k, cols[i], 7) + rect(xr, ry[i], bw, right[i] * k, cols[i], 7)
        o += text(M, ly[i] + left[i] * k / 2 - 20, 152, c, 14, C["ink"], 800, "right") + text(M, ly[i] + left[i] * k / 2, 152, f"{left[i]:,} ha", 13, C["mute"], 600, "right")
        d = (right[i] - left[i]) / left[i] * 100
        o += text(xr + 40, ry[i] + right[i] * k / 2 - 20, 0, f"{right[i]:,} ha", 16, C["ink"], 800) + text(xr + 40, ry[i] + right[i] * k / 2 + 2, 0, f"{d:+.0f}%", 14, C["b"] if d > 0 else mix(C["h"], C["ink"], .25), 800)
    o += text(xl - 20, 162, 70, str(p["years"][0]), 16, C["a"], 800, "center") + text(xr - 20, 162, 70, str(p["years"][1]), 16, C["a"], 800, "center")
    # right column
    X = 1060
    o += box(X, 150, 480, 232, f"border-radius:28px 90px 28px 28px;background:linear-gradient(130deg,{C['dark']},{mix(C['dark'], C['a'], .8)});overflow:hidden", svg(V.contours(430, 30, "#ffffff", 8, 24, 22, .16), 480, 232))
    o += text(X + 34, 176, 300, p["big"]["label"], 15, "#c4d3ef", 700) + text(X + 30, 208, 0, p["big"]["value"], 82, "#fff", 800, extra="letter-spacing:-4px") + text(X + 34, 322, 400, p["big"]["note"], 14, "#c4d3ef", 500, lh=1.45)
    wf = p["waterfall"]; o += text(X, 412, 0, wf["title"], 17, C["ink"], 800)
    steps = wf["steps"]; run, spans = 0, []
    for i, (lab, v) in enumerate(steps):
        if i == 0 or i == len(steps) - 1: spans.append((0, v)); run = v if i == 0 else run
        else: spans.append((run, run + v)); run += v
    mx = max(max(a, b) for a, b in spans); sc = 280 / mx; bw2 = 480 / len(steps)
    for i, ((a, b), (lab, v)) in enumerate(zip(spans, steps)):
        x = X + i * bw2 + 8; end = i in (0, len(steps) - 1)
        col = C["a"] if end else (C["b"] if v > 0 else C["h"])
        sh += rect(x, 760 - max(a, b) * sc, bw2 - 16, abs(b - a) * sc, col, 8)
        if 0 < i: sh += path(f"M{x-16},{760-spans[i-1][1]*sc if i>1 else 760-spans[0][1]*sc} L{x},{760-spans[i-1][1]*sc if i>1 else 760-spans[0][1]*sc}", stroke=C["mute"], sw=1, extra="stroke-dasharray='3 3'")
        o += text(x - 8, 736 - max(a, b) * sc, bw2, f"{v:,}" if end else f"{v:+,}", 14, C["ink"], 800, "center") + text(x - 8, 772, bw2, lab, 12, C["mute"], 700, "center", lh=1.3)
    o += text(X, 820, 480, p["takeaway"], 13, C["ink"], 700, lh=1.45)
    return _layer(o, sh, p, n)

def priority(p, n):
    o = bg_light(2.2) + header(p, n)
    x0, y0, cw, ch = M + 30, 170, 830, 650; sh = ""
    for i, (lab, tint) in enumerate(zip(p["quadrants"], (C["grey"], C["a"], C["h"], C["b"]))):
        qx, qy = x0 + (i % 2) * cw / 2, y0 + (i // 2) * ch / 2
        sh += rect(qx + 4, qy + 4, cw / 2 - 8, ch / 2 - 8, mix("#ffffff", tint, .12), 22)
        o += text(qx + 22, qy + 18 if i < 2 else qy + ch / 2 - 38, cw / 2 - 44, lab, 14, mix(tint if tint != C["grey"] else C["mute"], C["ink"], .35), 800, "right" if i % 2 else "left")
    for name, ex, ey, size, hot in p["points"]:
        x, y = x0 + ex / 100 * cw, y0 + ch - ey / 100 * ch; r = 10 + math.sqrt(size) * 3
        col = C["b"] if hot else C["a"]
        sh += circle(x, y, r + 7, col, extra="opacity='.16'") + circle(x, y, r, col, "#fff", 2.5)
        o += text(x - 90, y + r + 8, 180, name, 13, C["ink"], 800, "center")
    o += text(x0, y0 + ch + 14, cw, p["xlabel"] + "  →", 13, C["mute"], 800, "center")
    o += text(M - 320, y0 + ch / 2 - 8, 660, p["ylabel"] + "  →", 13, C["mute"], 800, "center", "transform:rotate(-90deg)").replace("class='a t'", "class='a'")  # rotated text stays in the picture
    X = 970; o += text(X, 166, 0, p["table_title"], 19, C["ink"], 800)
    for j, c in enumerate(p["criteria"]): o += text(X + 228 + j * 62, 204, 62, c, 11, C["mute"], 800, "center")
    o += text(X + 484, 204, 86, "Score", 11, C["mute"], 800, "right")
    rows = sorted(p["rows"], key=lambda r: -sum(r[1]))
    for i, (name, vals) in enumerate(rows):
        y = 230 + i * 62; sc = round(sum(vals) / (len(vals) * 5) * 100)
        if i < 3: o += shadow(X - 12, y - 2, 582, 54, 14)
        else: sh += path(f"M{X},{y+57} L{X+558},{y+57}", stroke=C["grey"], sw=1)
        o += text(X + 6, y + 14, 0, f"{i+1}", 17, C["a"] if i < 3 else C["mute"], 800) + text(X + 34, y + 15, 180, name, 14, C["ink"], 800)
        for j, v in enumerate(vals):
            o += svg(circle(X + 259 + j * 62, y + 26, 13, mix("#ffffff", C["a"], v / 5 * .9 + .06)))
            o += text(X + 228 + j * 62, y + 17, 62, str(v), 12, "#fff" if v >= 3 else C["ink"], 800, "center")
        o += svg(rect(X + 484, y + 38, 74, 6, C["soft"], 3) + rect(X + 484, y + 38, 74 * sc / 100, 6, C["b"] if i < 3 else C["a"], 3))
        o += text(X + 484, y + 9, 76, str(sc), 20, C["ink"], 800, "right")
    o += text(X, 740, 560, p["takeaway"], 16, C["ink"], 700, lh=1.55)
    return _layer(o, sh, p, n)

def roadmap(p, n):
    o = bg_light(4.4) + header(p, n)
    ms = p["milestones"]; xs = [170 + i * (1260 / (len(ms) - 1)) for i in range(len(ms))]
    pts = [(40, 400)] + [(x, 300 if i % 2 == 0 else 400) for i, x in enumerate(xs)] + [(1570, 300)]
    d = V.smooth(pts)
    sh = path(d, stroke=C["dark"], sw=44, extra="opacity='.10' transform='translate(0,14)' stroke-linecap='round'")
    sh += grad("road", mix(C["a"], "#ffffff", .25), C["dark"], vert=False) + path(d, stroke="url(#road)", sw=40, extra="stroke-linecap='round'")
    sh += path(d, stroke="#fff", sw=2.5, extra="stroke-dasharray='10 12'")
    for i, (x, m) in enumerate(zip(xs, ms)):
        y = pts[i + 1][1]; up = i % 2 == 0; col = [C["a"], C["b"], C["h"]][i % 3]
        sh += circle(x, y, 40, "#fff", col, 6) + icon(m["icon"], x - 18, y - 18, 36, col, 2)
        ty = 166 if up else 462
        sh += path(f"M{x},{y-46 if up else y+46} L{x},{ty+86 if up else ty-6}", stroke=col, sw=1.6, extra="stroke-dasharray='3 4'")
        o += text(x - 120, ty, 240, str(m["year"]), 30, col, 800, "center") + text(x - 120, ty + 40 if up else ty + 40, 240, m["title"], 15, C["ink"], 800, "center")
        o += text(x - 115, ty + 62, 230, m["text"], 12, C["mute"], 500, "center")
    g = p["gantt"]; o += shadow(M, 572, 990, 290, 26) + text(M + 26, 590, 0, g["title"], 17, C["ink"], 800)
    gx, gw = M + 230, 730; yrs = g["years"]; span = yrs[1] - yrs[0] + 1
    for k in range(span):
        x = gx + k * gw / span
        sh2 = path(f"M{x},620 L{x},846", stroke=C["grey"], sw=1, extra="stroke-dasharray='2 4'")
        o += svg(sh2) + text(x, 594, gw / span, str(yrs[0] + k), 12, C["mute"], 800, "center")
    for i, (name, a, b, grp) in enumerate(g["tasks"]):
        y = 624 + i * 37; col = [C["a"], C["b"], C["h"]][grp]
        o += text(M + 26, y + 4, 196, name, 13, C["ink"], 700)
        o += svg(rect(gx + (a - yrs[0]) * gw / span + 4, y + 4, (b - a + 1) * gw / span - 8, 19, col, 9.5) + circle(gx + (b - yrs[0] + 1) * gw / span - 13, y + 13.5, 5, "#fff"))
    b = p["budget"]; X = 1090; cols = [C["a"], C["b"], C["h"], C["grey"]]
    o += shadow(X, 572, 450, 290, 26) + text(X + 26, 590, 0, b["title"], 17, C["ink"], 800)
    o += svg(V.donut(X + 128, 736, 96, 34, b["values"], cols))
    o += text(X + 68, 708, 120, b["center"], 24, C["ink"], 800, "center") + text(X + 68, 740, 120, b["center_label"], 11, C["mute"], 700, "center")
    for i, (lab, v) in enumerate(zip(b["labels"], b["values"])):
        y = 658 + i * 42
        o += svg(rect(X + 250, y + 3, 14, 14, cols[i], 4)) + text(X + 272, y, 0, lab, 13, C["ink"], 800) + text(X + 272, y + 18, 0, f"{v}%", 12, C["mute"], 600)
    return _layer(o, sh, p, n)

def budget(p, n):
    o = bg_light(1.1) + header(p, n)
    t = p["treemap"]; o += text(M, 160, 0, t["title"], 17, C["ink"], 800)
    items = sorted(t["items"], key=lambda i: -i[1]); tot = sum(i[1] for i in items)
    fills = [mix(C["a"], C["dark"], .5), C["a"], mix(C["a"], C["b"], .5), C["b"], mix(C["b"], C["h"], .5), C["h"], mix(C["h"], "#ffffff", .45), mix(C["a"], "#ffffff", .6)]
    for i, ((name, v, ic), (x, y, w, h)) in enumerate(zip(items, V.squarify([i[1] for i in items], M, 192, 760, 650))):
        col = fills[i % len(fills)]; light = i >= 6
        ink = C["ink"] if light else "#fff"
        o += box(x + 4, y + 4, w - 8, h - 8, f"border-radius:18px;background:linear-gradient(145deg,{mix(col,'#ffffff',.08)},{mix(col,'#000000',.1)});overflow:hidden",
                 svg(icon(ic, w - min(w, h) * .62, h - min(w, h) * .62, min(w, h) * .7, "#fff", 1.1), int(w), int(h), "opacity:.22"))
        big = 40 if w > 260 and h > 200 else 24 if h > 90 else 18
        o += text(x + 18, y + 18, w - 26, name, 14 if w > 160 else 12, ink, 800) + text(x + 18, y + 48 if h > 90 else y + 36, 0, f"{v/tot*100:.0f}%", big, ink, 800)
        if h > 150: o += text(x + 18, y + 52 + big * 1.3, 0, f"{t['unit']} {v:,}", 13, ink, 600)
    X = 860; c = p["columns"]; o += text(X, 160, 0, c["title"], 17, C["ink"], 800)
    sh = ""; mx = max(a + b for a, b in zip(*[s["values"] for s in c["series"]])); sc = 230 / mx; bw = 680 / len(c["labels"])
    for i, lab in enumerate(c["labels"]):
        a, b = c["series"][0]["values"][i], c["series"][1]["values"][i]; x = X + i * bw + bw * .2
        sh += rect(x, 460 - a * sc, bw * .6, a * sc, C["a"], 8) + rect(x, 460 - (a + b) * sc - 3, bw * .6, b * sc, C["h"], 8)
        o += text(x - 20, 434 - (a + b) * sc, bw * .6 + 40, f"{a+b:,}", 14, C["ink"], 800, "center") + text(x - 20, 470, bw * .6 + 40, str(lab), 12, C["mute"], 700, "center")
    o += legend(X + 450, 162, [(s["name"], [C["a"], C["h"]][i]) for i, s in enumerate(c["series"])], C["ink"], 120)
    cy = p["cycle"]; o += text(X, 526, 0, cy["title"], 17, C["ink"], 800)
    cx, ccy, r = 1200, 700, 108; cols = [C["a"], C["b"], C["h"], C["dark"]]
    sh += V.donut(cx, ccy, r, 30, [1] * 4, cols, 16)
    for i in range(4):
        a = math.radians(-90 + (i + 1) * 90); px, py = cx + (r - 15) * math.cos(a), ccy + (r - 15) * math.sin(a)
        sh += f"<g transform='translate({px:.1f},{py:.1f}) rotate({(i+1)*90})'>" + path("M-9,-16 L10,0 L-9,16 Z", cols[i]) + "</g>"
    o += text(cx - 60, ccy - 24, 120, cy["center"], 18, C["ink"], 800, "center", lh=1.3)
    spots = [(1330, 586, "left"), (1330, 752, "left"), (X, 752, "right"), (X, 586, "right")]
    for i, ((a, b), (x, y, al)) in enumerate(zip(cy["steps"], spots)):
        o += text(x, y, 210, a, 16, mix(cols[i], C["ink"], .25), 800, al) + text(x, y + 26, 210, b, 12, C["mute"], 500, al, lh=1.45)
    return _layer(o, sh, p, n)

def photo_story(p, n):
    o = box(0, 0, W, H, f"background:linear-gradient(120deg,#fff,{mix('#ffffff', C['h'], .1)})")
    ph = p["photos"]
    o += photo(ph[0]["src"], 0, 0, 900, H, "clip-path:path(&quot;M0,0 L890,0 C790,190 940,340 860,500 C770,690 910,790 810,900 L0,900 Z&quot;)", ph[0].get("focus", (.5, .5)))
    o += box(0, 0, 900, H, f"background:linear-gradient(0deg,{C['dark']}f2 0%,{C['dark']}99 18%,{C['dark']}00 36%);clip-path:path(&quot;M0,0 L890,0 C790,190 940,340 860,500 C770,690 910,790 810,900 L0,900 Z&quot;)")
    o += text(M, 752, 620, ph[0]["caption"], 24, "#fff", 800, lh=1.3) + text(M, 836, 620, ph[0]["credit"], 12, "#c9d5ea", 500)
    sh = V.contours(1600, 0, C["h"], 9, 50, 26, .2, 3) + V.dots(930, 862, 14, 1, C["a"], 14, 2.2, .6)
    o += svg(sh)
    o += text(940, 54, 0, p["kicker"].upper(), 14, C["a"], 800, extra="letter-spacing:2.6px")
    o += text(938, 84, 600, p["title"], 40, C["ink"], 800, extra="letter-spacing:-1.2px", lh=1.14)
    for i, (a, b) in enumerate(p["notes"]):
        y = 262 + i * 94; col = [C["a"], C["b"], C["h"]][i % 3]
        o += svg(circle(960, y + 22, 21, col)) + text(939, y + 11, 42, str(i + 1), 16, "#fff", 800, "center")
        o += text(1000, y + 2, 500, a, 17, C["ink"], 800) + text(1000, y + 30, 500, b, 13, C["mute"], 500, lh=1.45)
    ring = "border:8px solid #fff;box-shadow:0 18px 36px rgba(10,25,49,.25)"
    o += photo(ph[1]["src"], 940, 560, 300, 250, "border-radius:28px 120px 28px 28px;" + ring, ph[1].get("focus", (.5, .5)))
    o += photo(ph[2]["src"], 780, 610, 190, 190, "border-radius:50%;" + ring, ph[2].get("focus", (.5, .5)))
    o += text(942, 818, 290, ph[1]["caption"] + "\n" + ph[1]["credit"], 11, C["mute"], 600, lh=1.45)
    reg = V.Region(BASE / p["geojson"], 1270, 590, 280, 180); hi = reg.names.index(p["locate"])
    o += svg("".join(path(reg.d(i), C["h"] if i == hi else mix("#ffffff", C["a"], .28), "#fff", .8) for i in range(len(reg.names))) + circle(*reg.centroids[hi], 18, "none", C["dark"], 2))
    o += text(1270, 772, 280, p["locate"] + " in Central Java", 13, C["ink"], 800, "center")
    o += text(1060, H - 34, 480, f"{ph[2]['caption']}: {ph[2]['credit']}   {n:02d}", 11, C["mute"], 500, "right")
    return o

PAGES = {f.__name__: f for f in (cover, map_dashboard, trend, framework, layers, flows, priority, roadmap, budget, photo_story)}

def main():
    global BASE
    a = argparse.ArgumentParser(); a.add_argument("spec"); a.add_argument("-o", default="out"); a.add_argument("--theme"); a.add_argument("--pptx"); a.add_argument("--only", help="comma separated page numbers"); a = a.parse_args()
    spec = pathlib.Path(a.spec).resolve(); BASE = spec.parent
    DOC.update(yaml.safe_load(spec.read_text(encoding="utf-8"))); C.update(theme(a.theme or DOC.get("theme", "cobalt-civic")))
    only = {int(x) for x in a.only.split(",")} if a.only else None
    css = font_css()
    pages = [halaman(PAGES[p["template"]](p, i), W, H, "#fff", css) for i, p in enumerate(DOC["pages"], 1) if not only or i in only]
    out = render(pages, a.o, scale=1.5, pptx=a.pptx, nama="studio")
    print(f"{len(out)} pages -> {a.o}")

if __name__ == "__main__":
    main()
