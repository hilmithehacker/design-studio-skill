"""Mesin peta tematik tambahan: kategori (pola ruang), titik/gelembung, jaringan, inset, kartu data."""
import json, math
from pathlib import Path
from blocks import panel, col, on, REGISTRY
from canvas import mix
import fx

def load(src):
    return src if isinstance(src, dict) else json.loads(Path(src).read_text(encoding="utf-8"))

def coords(g):
    t, co = g["type"], g["coordinates"]
    if t == "Point": return [("pt", [co])]
    if t == "MultiPoint": return [("pt", co)]
    if t == "LineString": return [("ln", co)]
    if t == "MultiLineString": return [("ln", l) for l in co]
    if t == "Polygon": return [("pg", co[0])]
    return [("pg", p[0]) for p in co]

def sitemap(c, x, y, w, h, b):
    """layers [{geojson, type: area|line|point, field, classes:{nilai:[warna,label]}, color, width, size_field, label_field, hatch}]
    cards [[x_frac, y_frac, judul, [[angka, ket],...], lon, lat]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    layers = [(l, load(l.get("data") or l["geojson"])["features"]) for l in b["layers"]]
    pts = [p for _, fs in layers for f in fs for _, r in coords(f["geometry"]) for p in r]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; geo = max(map(abs, xs)) <= 180 and max(map(abs, ys)) <= 90
    fxx = math.cos(math.radians(sum(ys) / len(ys))) if geo else 1
    leg = 1.55 * k; mw = w - leg
    s = min(mw / ((max(xs) - min(xs)) * fxx), h / (max(ys) - min(ys))) * .96
    ox = x + (mw - (max(xs) - min(xs)) * fxx * s) / 2; oy = y + (h - (max(ys) - min(ys)) * s) / 2
    P = lambda p: (ox + (p[0] - min(xs)) * fxx * s, oy + (max(ys) - p[1]) * s)
    c.rect(x, y, mw, h, fill=b.get("sea", "#DCEBF5"), r=.08)
    for i in range(1, 6): c.line(x + mw * i / 6, y, x + mw * i / 6, y + h, "#C3DAEA", .5, True)
    for i in range(1, 4): c.line(x, y + h * i / 4, x + mw, y + h * i / 4, "#C3DAEA", .5, True)
    legend = []
    for li, (l, fs) in enumerate(layers):
        color = l.get("color") or col(c, li); classes = l.get("classes", {}); kind = l.get("type", "area")
        smax = max((float(f["properties"].get(l.get("size_field"), 1) or 1) for f in fs), default=1)
        with c.group():
            for f in fs:
                pr = f["properties"]; key = str(pr.get(l.get("field"), "")); cc = classes.get(key, [color])[0]
                for gk, r in coords(f["geometry"]):
                    if kind == "area" and gk == "pg":
                        step = max(1, len(r) // 180); c.poly([P(p) for p in r[::step]], fill=cc, line="#FFFFFF", lw=.75)
                    elif kind == "line" and gk == "ln":
                        q = [P(p) for p in r]
                        c.poly(q, line="#FFFFFF", lw=(l.get("width", 2) + 2) * k, closed=False); c.poly(q, line=cc, lw=l.get("width", 2) * k, closed=False)
                    elif kind == "point":
                        px, py = P(r[0]); rad = .07 * k
                        if l.get("size_field"):
                            rad = .06 * k + .24 * k * math.sqrt(float(pr[l["size_field"]]) / smax)
                            c.oval(px, py, rad, fill=cc, line="#FFFFFF", lw=1, alpha=.62)
                        elif l.get("icon"):
                            c.oval(px, py, .15 * k, fill=cc, line="#FFFFFF", lw=1.5); c.icon(l["icon"], px - .09 * k, py - .09 * k, .18 * k, "#FFFFFF")
                        else: c.oval(px, py, rad, fill=cc, line="#FFFFFF", lw=1.25)
                        if l.get("label_field"): c.text(px + rad + .03, py - .09 * k, 1.1 * k, .18 * k, str(pr[l["label_field"]]), 9, "#10161F", True, fit=False)
        if classes: legend += [(kind, v[0], v[1] if len(v) > 1 else n) for n, v in classes.items()]
        elif l.get("label"): legend.append((kind, color, l["label"]))
    for fxr, fyr, title, rows, *at in b.get("cards", []):
        cw, ch = 1.55 * k, (.3 + .26 * len(rows)) * k; bx, by = x + fxr * (mw - cw), y + fyr * (h - ch)
        if at:
            tx, ty = P(at); c.line(bx + cw / 2, by + ch / 2, tx, ty, c.t["dark"], 1); c.oval(tx, ty, .05 * k, fill=c.t["dark"], line="#FFFFFF", lw=1)
        card = c.rect(bx, by, cw, ch, fill="#FFFFFF", r=.08); fx.shadow(card, alpha=.22, blur=12, dist=4)
        c.rect(bx + .08, by + .08, .05 * k, .17 * k, fill=c.t["accent"])
        c.text(bx + .18 * k, by + .05, cw - .24 * k, .23 * k, title.upper(), 9, "#10161F", True, valign="m", min_size=8)
        for i, (v, lab) in enumerate(rows):
            ry = by + (.3 + .26 * i) * k
            c.text(bx + .1, ry, .62 * k, .24 * k, v, 13, c.t["accent"], True, True, valign="m", min_size=9)
            c.text(bx + .76 * k, ry, cw - .82 * k, .24 * k, lab, 9, "#48536A", valign="m", min_size=8)
    lx = x + mw + .14; yy = y + .05
    c.text(lx, yy, leg - .16, .26 * k, b.get("legend", "Legenda"), 10.5, ink, True); yy += .34 * k
    for kind, color, lab in legend:
        if kind == "line": c.rect(lx, yy + .07 * k, .28 * k, .05 * k, fill=color)
        elif kind == "point": c.oval(lx + .14 * k, yy + .09 * k, .07 * k, fill=color)
        else: c.rect(lx, yy, .28 * k, .18 * k, fill=color, r=.03)
        c.text(lx + .36 * k, yy - .02, leg - .5 * k, .24 * k, lab, 9, ink, valign="m", min_size=8); yy += .28 * k
    ny = y + h - .7 * k
    c.poly([(lx + .1 * k, ny), (lx + .2 * k, ny + .3 * k), (lx + .1 * k, ny + .22 * k), (lx, ny + .3 * k)], fill=ink)
    c.text(lx - .04, ny + .32 * k, .28 * k, .18 * k, "U", 9, ink, True, False, "c", fit=False)
    if geo:
        kmin = 111.32 / s; L = max([n for n in (.5, 1, 2, 5, 10, 20, 50, 100) if n / kmin <= .9 * k] or [.5]); ln = L / kmin
        c.rect(lx + .42 * k, y + h - .22 * k, ln / 2, .05 * k, fill=ink); c.rect(lx + .42 * k + ln / 2, y + h - .22 * k, ln / 2, .05 * k, fill="#FFFFFF", line=ink)
        c.text(lx + .42 * k, y + h - .42 * k, ln + .4, .18 * k, f"0 – {L:g} km".replace(".", ","), 9, ink, fit=False)

REGISTRY["sitemap"] = sitemap
