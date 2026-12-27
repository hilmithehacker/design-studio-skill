"""Peta yang bercerita: kelas dihitung dari data, sorotan bernomor, peringkat, dan kalimat temuan."""
import math
from blocks import panel, col, on, REGISTRY
from canvas import mix
import fx, maps

def nf(v): return (f"{v:,.1f}" if v != int(v) else f"{int(v):,}").replace(",", "X").replace(".", ",").replace("X", ".")

def feats(b):
    d = maps.load(b.get("data") or b["geojson"])["features"]
    out = []
    for f in d:
        rings = [r for kind, r in maps.coords(f["geometry"]) if kind == "pg"]
        if rings: out.append((f["properties"], rings))
    if not out: raise SystemExit("storymap: tidak ada poligon di GeoJSON")
    return out

def projector(fs, x, y, w, h):
    pts = [p for _, rs in fs for r in rs for p in r]; xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    f = math.cos(math.radians(sum(ys) / len(ys))) if max(map(abs, xs)) <= 180 and max(map(abs, ys)) <= 90 else 1
    s = min(w / ((max(xs) - min(xs)) * f), h / (max(ys) - min(ys)))
    ox = x + (w - (max(xs) - min(xs)) * f * s) / 2; oy = y + (h - (max(ys) - min(ys)) * s) / 2
    return lambda p: (ox + (p[0] - min(xs)) * f * s, oy + (max(ys) - p[1]) * s), s, f

def centroid(rs):
    r = max(rs, key=len); return (sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))

def quantiles(v, n):
    s = sorted(v); return [s[min(len(s) - 1, int(len(s) * (i + 1) / n))] for i in range(n - 1)]

def ramp(c, n, base):
    return [mix(mix(c.t["bg"], base, .1), mix(base, "#000000", .18), i / (n - 1)) for i in range(n)]

def draw(c, fs, P, vals, br, colors, outline="#FFFFFF"):
    with c.group():
        for (pr, rs), v in zip(fs, vals):
            fill = colors[sum(v >= q for q in br)]
            for r in rs:
                step = max(1, len(r) // 160); c.poly([P(p) for p in r[::step]], fill=fill, line=outline, lw=.75)

def _reg(f): REGISTRY["storymap"] = f; return f

@_reg
def storymap(c, x, y, w, h, b):
    """geojson|data, value: field angka, name: field nama, unit, label: nama indikator,
    classes (4), top (3), notes {nama: kalimat}, color"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; fs = feats(b)
    vf, nfld = b["value"], b.get("name", "name"); unit = b.get("unit", "")
    miss = [1 for pr, _ in fs if pr.get(vf) is None]
    if miss: raise SystemExit(f"storymap: {len(miss)} fitur tidak punya nilai '{vf}'")
    vals = [float(pr[vf]) for pr, _ in fs]; names = [str(pr.get(nfld, i + 1)) for i, (pr, _) in enumerate(fs)]
    n = b.get("classes", 4); br = quantiles(vals, n); colors = ramp(c, n, b.get("color", c.t["accent"]))
    side = w * .3; mw = w - side - .14
    c.rect(x, y, mw, h, fill=mix(c.t["bg"], "#3B82C4", .09), r=.06)
    P, scale, fxx = projector(fs, x + .9 * k, y + .14, mw - 1.8 * k, h - .28)
    draw(c, fs, P, vals, br, colors)
    order = sorted(range(len(fs)), key=lambda i: -vals[i]); top = order[:b.get("top", 3)]
    notes = b.get("notes", {})
    # gelembung cerita di kiri/kanan peta, garis penunjuk ke wilayah
    pts = [(i, P(centroid(fs[i][1]))) for i in top]
    cw, ch = 1.45 * k, .66 * k; used = {0: [], 1: []}
    for rank, (i, (px, py)) in enumerate(pts, 1):
        sd = 0 if px < x + mw / 2 else 1
        if len(used[sd]) > len(used[1 - sd]) + 1: sd = 1 - sd
        cy = min(max(py - ch / 2, y + .08), y + h - ch - .08)
        for u in sorted(used[sd]):
            if abs(cy - u) < ch + .08: cy = u + ch + .08
        if cy > y + h - ch - .08: cy = max(y + .08, min(used[sd]) - ch - .08)
        used[sd].append(cy); bx = x + .08 if sd == 0 else x + mw - cw - .08
        c.line(bx + (cw if sd == 0 else 0), cy + ch / 2, px, py, c.t["dark"], 1.25)
        c.oval(px, py, .11 * k, fill=c.t["highlight"], line=c.t["dark"], lw=1.25)
        c.text(px - .11 * k, py - .11 * k, .22 * k, .22 * k, str(rank), 9, on(c, c.t["highlight"]), True, False, "c", "m", fit=False)
        card = c.rect(bx, cy, cw, ch, fill="#FFFFFF", r=.08); fx.shadow(card, alpha=.22, blur=12, dist=4)
        c.text(bx + .08, cy + .03, cw - .12, .2 * k, f"{rank}  {names[i]}", 9.5, "#10161F", True, min_size=8)
        note = notes.get(names[i])
        c.text(bx + .08, cy + .22 * k, cw * (.45 if note else .9), .42 * k, nf(vals[i]), 20, c.t["accent"], True, True, valign="m", min_size=11)
        c.text(bx + (cw * .5 if note else .08 + .7 * k), cy + .24 * k, cw * .47, .4 * k, note or unit, 9, "#48536A", valign="m", min_size=8)
    # legenda & skala
    lx, ly = x + .12, y + h - .42 * k; sw = .38 * k
    c.rect(lx - .06, ly - .26 * k, n * sw + .12, .64 * k, fill="#FFFFFF", r=.05, alpha=.92)
    c.text(lx, ly - .24 * k, n * sw, .2 * k, b.get("label", vf), 9, "#10161F", True, fit=False)
    bounds = [min(vals)] + br
    for i in range(n):
        c.rect(lx + i * sw, ly, sw - .02, .13 * k, fill=colors[i]); c.text(lx + i * sw - .03, ly + .14 * k, sw, .18 * k, f"≥{nf(bounds[i])}", 9, "#10161F", fit=False)
    nx = x + mw - .24 * k; c.poly([(nx, y + .1), (nx + .09 * k, y + .4 * k), (nx, y + .33 * k), (nx - .09 * k, y + .4 * k)], fill=c.t["dark"])
    c.text(nx - .12 * k, y + .42 * k, .24 * k, .18 * k, "U", 9, "#10161F", True, False, "c", fit=False)
    if fxx != 1:
        kmin = 111.32 / scale; L = max([v for v in (.5, 1, 2, 5, 10, 20, 50, 100) if v / kmin <= 1.1 * k] or [.5]); ln = L / kmin
        sx, sy = x + mw - ln - .15, y + h - .16 * k
        c.rect(sx, sy, ln / 2, .045 * k, fill="#10161F"); c.rect(sx + ln / 2, sy, ln / 2, .045 * k, fill="#FFFFFF", line="#10161F")
        c.text(sx, sy - .19 * k, ln + .3, .17 * k, f"0 – {nf(L)} km", 9, "#10161F", fit=False)
    # panel baca-peta: temuan dihitung dari data
    sx = x + mw + .14; med = sorted(vals)[len(vals) // 2]; hi = order[0]; lo = order[-1]
    cnt = sum(v >= br[-1] for v in vals); label = b.get("label", vf)
    c.text(sx, y, side, .24 * k, "CARA MEMBACA PETA", 9, c.t["accent"], True, track=1.1)
    c.text(sx, y + .26 * k, side, .78 * k, f"{names[hi]} mencatat {label.lower()} tertinggi ({nf(vals[hi])}{(' ' + unit) if unit else ''}); terendah {names[lo]} ({nf(vals[lo])}).", 12.5, ink, True, True, min_size=9)
    c.text(sx, y + 1.08 * k, side * .34, .46 * k, f"{cnt}", 30, c.t["accent"], True, True, valign="m", min_size=14)
    c.text(sx + side * .36, y + 1.08 * k, side * .64, .46 * k, f"dari {len(vals)} wilayah berada di kelas teratas (≥{nf(br[-1])})", 9.5, mut, valign="m", min_size=8)
    ry = y + 1.66 * k; m = min(b.get("rank", 7), len(order)); rh = (y + h - ry - .24 * k) / max(m, 1)
    if rh > .15 * k:
        c.text(sx, ry, side, .2 * k, f"{m} tertinggi · median {nf(med)}", 9, mut, True)
        for q, i in enumerate(order[:m]):
            yy = ry + .24 * k + q * rh; bw = (side - 1.55 * k) * vals[i] / (vals[hi] or 1)
            c.text(sx, yy, 1.05 * k, rh, names[i], 9, ink, q < len(top), valign="m", min_size=8)
            c.rect(sx + 1.08 * k, yy + rh * .22, max(bw, .03), rh * .56, fill=colors[sum(vals[i] >= z for z in br)], r=.02)
            c.text(sx + 1.12 * k + bw, yy, .5 * k, rh, nf(vals[i]), 9, ink, True, valign="m", fit=False)

def multiples(c, x, y, w, h, b):
    """peta kecil berjajar: geojson|data, fields [[field, judul]], name"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; fs = feats(b); fl = b["fields"]; cw = w / len(fl)
    for j, (f, title) in enumerate(fl):
        vals = [float(pr[f]) for pr, _ in fs]; br = quantiles(vals, 4); colors = ramp(c, 4, col(c, j))
        px = x + j * cw
        c.text(px + .04, y, cw - .08, .28 * k, title, 11.5, ink, True, True, "c", "m", min_size=8.5)
        P = projector(fs, px + .08, y + .32 * k, cw - .16, h - .95 * k)[0]; draw(c, fs, P, vals, br, colors)
        i = max(range(len(vals)), key=vals.__getitem__); c.oval(*P(centroid(fs[i][1])), .06 * k, fill=c.t["highlight"], line="#10161F", lw=1)
        for q in range(4): c.rect(px + cw / 2 - .6 * k + q * .3 * k, y + h - .56 * k, .28 * k, .1 * k, fill=colors[q])
        c.text(px + .04, y + h - .42 * k, cw - .08, .4 * k, f"rentang {nf(min(vals))}–{nf(max(vals))}\ntertinggi: {fs[i][0].get(b.get('name', 'name'), i + 1)}", 9, mut, False, False, "c", min_size=8)

def flowmap(c, x, y, w, h, b):
    """nodes {nama:[lon,lat]}, flows [[dari, ke, nilai]], optional geojson/data sebagai dasar"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    nodes, flows = b["nodes"], b["flows"]
    fs = feats(b) if (b.get("data") or b.get("geojson")) else [({}, [list(nodes.values())])]
    P = projector(fs, x + .2, y + .15, w - .4, h - .3)[0]
    c.rect(x, y, w, h, fill=mix(c.t["bg"], ink, .04), r=.06)
    if b.get("data") or b.get("geojson"): draw(c, fs, P, [0] * len(fs), [1], [mix(c.t["bg"], ink, .12)])
    mx = max(f[2] for f in flows)
    for i, (a, z, v) in enumerate(sorted(flows, key=lambda f: f[2])):
        (ax, ay), (zx, zy) = P(nodes[a]), P(nodes[z]); dx, dy = zx - ax, zy - ay
        qx, qy = (ax + zx) / 2 - dy * .22, (ay + zy) / 2 + dx * .22
        pts = [((1 - t) ** 2 * ax + 2 * (1 - t) * t * qx + t * t * zx, (1 - t) ** 2 * ay + 2 * (1 - t) * t * qy + t * t * zy) for t in (q / 24 for q in range(25))]
        color = c.t["accent"] if v >= mx * .66 else c.t["accent2"]
        c.poly(pts[:-2], line=color, lw=1 + 9 * v / mx, closed=False)
        ex, ey = pts[-2]; ang = math.atan2(zy - ey, zx - ex); s = (.09 + .1 * v / mx) * k
        c.poly([(zx - .06 * math.cos(ang), zy - .06 * math.sin(ang)), (zx - s * 1.5 * math.cos(ang - .45), zy - s * 1.5 * math.sin(ang - .45)), (zx - s * 1.5 * math.cos(ang + .45), zy - s * 1.5 * math.sin(ang + .45))], fill=color)
        lx, ly = pts[12]; c.rect(lx - .24 * k, ly - .1 * k, .48 * k, .2 * k, fill="#FFFFFF", r=.1 * k)
        c.text(lx - .24 * k, ly - .1 * k, .48 * k, .2 * k, nf(v), 9, "#10161F", True, False, "c", "m", fit=False)
    for name, pt in nodes.items():
        px, py = P(pt); c.oval(px, py, .09 * k, fill=c.t["dark"], line="#FFFFFF", lw=1.5)
        c.text(px - .7 * k, py + .1 * k, 1.4 * k, .2 * k, name, 10, ink, True, False, "c", fit=False)

REGISTRY["multiples"] = multiples; REGISTRY["flowmap"] = flowmap
