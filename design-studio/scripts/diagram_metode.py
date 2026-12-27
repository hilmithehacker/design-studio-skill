"""Diagram penjelas metode/riset (bentuk native, tanpa bingkai bila style: plain).
Semua gambar bersifat skema; data contoh wajib diberi label ilustratif lewat `note`."""
import math, random
from blocks import panel, col, on, REGISTRY
from canvas import mix
import fx

def reg(f): REGISTRY[f.__name__] = f; return f
def _area(c, x, y, w, h, b):
    b.setdefault("style", "plain")
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b)
    if b.get("note"): c.text(x, y + h - .24, w, .24, b["note"], 9, mut); h -= .3
    return x, y, w, h, ink, mut
def _grad(c, sp, color): fx.grad(sp, [mix(color, "#000000", .28), color], 0); return sp

@reg
def pasangan_risiko(c, x, y, w, h, b):
    """labels [aman, terpapar], nilai [1.0, .7], gap (label selisih): dua objek setara + batang nilai"""
    x, y, w, h, ink, mut = _area(c, x, y, w, h, b); lb = b.get("labels", ["Aman", "Terpapar"])
    v = b.get("nilai", [1, .7]); base = y + h - .42; s = min(w * .18, h * .4)
    c.rect(x, base, w, .07, fill=mix(c.t["bg"], ink, .2))
    for i, hx in enumerate((x + w * .04, x + w * .3)):
        k = col(c, i)
        c.rect(hx, base - s * .75, s, s * .75, fill=mix(c.t["bg"], k, .2))
        c.poly([(hx - s * .12, base - s * .75), (hx + s / 2, base - s * 1.3), (hx + s * 1.12, base - s * .75)], fill=k)
        c.rect(hx + s * .4, base - s * .36, s * .2, s * .36, fill=k)
        if i == 1:
            for j in (0, 1):
                c.poly([(hx - s * .2 + s * 1.4 * t / 30, base - s * (.22 - .1 * j) + .03 * math.sin(t * .9 + j)) for t in range(31)]
                       + [(hx + s * 1.2, base), (hx - s * .2, base)], fill="#4C93C4", alpha=.5)
        c.text(hx - s * .3, base + .12, s * 1.6, .28, lb[i], 11, k, True, True, "c")
    bw = w * .11; top = base - y - .3
    for i, bx in enumerate((x + w * .62, x + w * .8)):
        hh = top * v[i] / max(v); _grad(c, c.rect(bx, base - hh, bw, hh, fill=col(c, i), r=.06), col(c, i))
        c.text(bx - .2, base + .12, bw + .4, .28, lb[i], 10, mut, True, align="c")
    gh = top * (1 - v[1] / v[0])
    c.rect(x + w * .8, base - top * v[0] / max(v), bw, gh, line=col(c, 1), lw=1.5, r=.06)
    c.text(x + w * .8, base - top, bw, max(gh, .3), b.get("gap", "selisih"), 10, col(c, 1), True, align="c", valign="m")

@reg
def penampang(c, x, y, w, h, b):
    """surface [0..1 ketinggian tanah kiri->kanan], water (0..1), labels [tanah, air, semula]"""
    x, y, w, h, ink, mut = _area(c, x, y, w, h, b)
    zs = b.get("surface", [.62, .6, .48, .36, .29, .24]); wl = b.get("water", .42); lb = b.get("labels", ["", "genangan", "permukaan semula"])
    pts = [(x + w * i / (len(zs) - 1), y + h * (1 - z)) for i, z in enumerate(zs)]; wy = y + h * (1 - wl)
    wet = [(max(px, x), max(py, wy)) for px, py in pts]
    c.poly([(px, wy) for px, py in pts if py > wy] + [p for p in wet[::-1] if p[1] > wy], fill="#4C93C4", alpha=.6)
    c.poly(pts + [(x + w, y + h), (x, y + h)], fill="#D9B48A")
    old = [(px, py - (.28 if i > 1 else 0)) for i, (px, py) in enumerate(pts)]
    for i in range(len(old) - 1): c.line(*old[i], *old[i + 1], "#7A5A3A", 1.25, True)
    for i in range(3):
        px = x + w * (.07 + .13 * i); py = y + h * (1 - zs[0]) + .02 * i; s = min(.42, w * .08)
        c.rect(px, py - s, s, s, fill=col(c, i % 2)); c.poly([(px - .06, py - s), (px + s / 2, py - s * 1.55), (px + s + .06, py - s)], fill=ink)
    c.text(x + w * .46, y + h * .12, w * .3, .26, lb[2], 9.5, "#7A5A3A", True)
    c.text(x + w * .72, wy - .3, w * .27, .26, lb[1], 10, col(c, 0), True, align="r")

@reg
def desain_batas(c, x, y, w, h, b):
    """labels [dalam, luar], batas, seed: titik dua sisi batas (skema desain diskontinuitas)"""
    x, y, w, h, ink, mut = _area(c, x, y, w, h, b); lb = b.get("labels", ["di dalam", "di luar"]); r = random.Random(b.get("seed", 9))
    top, hh = y + .34, h - .8
    for i, (n, num) in enumerate(zip(lb, b.get("jumlah", [26, 50]))):
        px = x + i * w / 2; k = col(c, i)
        c.rect(px, top, w / 2, hh, fill=mix(c.t["bg"], k, .13))
        c.text(px, y, w / 2, .28, n, 11, k, True, True, "c")
        for _ in range(num): c.rect(px + r.uniform(.1, w / 2 - .2), top + r.uniform(.1, hh - .2), .1, .1, fill=k)
    c.line(x + w / 2, top - .06, x + w / 2, top + hh + .1, ink, 3.5)
    c.text(x, top + hh + .16, w, .28, b.get("batas", "batas kawasan"), 10.5, ink, True, align="c")

@reg
def cv_spasial(c, x, y, w, h, b):
    """judul [acak, spasial], folds, seed: pembagian data acak vs berblok ruang"""
    x, y, w, h, ink, mut = _area(c, x, y, w, h, b); r = random.Random(b.get("seed", 4)); n = b.get("folds", 5)
    pts = []
    while len(pts) < b.get("titik", 150):
        a, d = r.random(), r.random()
        if (a - .5) ** 2 / .27 + (d - .5) ** 2 / .25 < 1: pts.append((a, d))
    gw = (w - .3) / 2
    for m, t in enumerate(b.get("judul", ["Pembagian acak", "Pembagian spasial"])):
        px = x + m * (gw + .3)
        c.text(px, y, gw, .28, t, 11.5, col(c, 1 - m), True, True)
        c.rect(px, y + .36, gw, h - .36, fill=mix(c.t["bg"], ink, .05), r=.1)
        for a, d in pts:
            f = r.randrange(n) if m == 0 else int((math.atan2(d - .5, a - .5) + math.pi) / (2 * math.pi) * n) % n
            c.oval(px + .12 + a * (gw - .24), y + .48 + d * (h - .6), .045, fill=col(c, f))

@reg
def tangga_model(c, x, y, w, h, b):
    """models [[nama, watak, bentuk]] bentuk: lurus|lengkung|pohon|kernel|boost; urut sederhana -> kompleks"""
    x, y, w, h, ink, mut = _area(c, x, y, w, h, b); ms = b["models"]; n = len(ms); cw = w / n
    F = {"lurus": lambda t: .15 + .7 * t, "lengkung": lambda t: .2 + .6 * math.sin(t * 2.2),
         "pohon": lambda t: [.2, .35, .35, .6, .72, .72][min(5, int(t * 6))], "kernel": lambda t: .5 + .3 * math.sin(t * 4.2 - 1),
         "boost": lambda t: [.18, .18, .3, .55, .5, .66, .82, .8][min(7, int(t * 8))]}
    for i, (name, desc, shape) in enumerate(ms):
        px = x + i * cw; hh = h * (.62 + .38 * i / max(1, n - 1)); py = y + h - hh; k = col(c, i % 3)
        c.rect(px, py, cw - .09, hh, fill=mix(c.t["bg"], k, .1), r=.1)
        _grad(c, c.rect(px, py, cw - .09, .48, fill=k, r=.1), k)
        c.text(px, py, cw - .09, .48, name, 11.5, "#FFFFFF", True, True, "c", "m")
        c.poly([(px + .14 + (cw - .37) * t / 40, py + 1.14 - .48 * max(0, min(1, F[shape](t / 40)))) for t in range(41)], line=k, lw=2.25, closed=False)
        c.text(px + .04, py + 1.22, cw - .17, .46, desc, 9.5, ink, True, align="c")

@reg
def ukur_variabel(c, x, y, w, h, b):
    """objek [[ikon, nama]] (3-6), unit (nama unit amatan), zona (label area ber-batas)"""
    x, y, w, h, ink, mut = _area(c, x, y, w, h, b); ob = b["objek"]; cx, cy = x + w * .52, y + h * .52
    c.rect(x, y, w, h, fill=mix(c.t["bg"], col(c, 0), .06), r=.18)
    z = b.get("zona")
    if z:
        edge = [(x + w * .26, y + h * .12), (x + w * .34, y + h * .3), (x + w * .22, y + h * .46)]
        c.poly([(x, y + h * .12)] + edge + [(x, y + h * .42)], fill=mix(c.t["bg"], col(c, 1), .18))
        for a, d in zip(edge, edge[1:]): c.line(*a, *d, col(c, 1), 2)
        c.line(cx, cy, *edge[1], col(c, 1), 2); c.text(x + .12, y + h * .2, w * .22, .28, z, 10.5, col(c, 1), True, True)
    m = len(ob)
    for i, (icon, name) in enumerate(ob):
        a = math.radians(-110 + 250 * i / max(1, m - 1)); px, py = cx + w * .34 * math.cos(a), cy + h * .34 * math.sin(a)
        c.line(cx, cy, px, py, col(c, 0), 1, True); c.badge(icon, px - .26, py - .26, .52, col(c, 0), "#FFFFFF")
        c.text(px - .8, py + .29, 1.6, .24, name, 9.5, ink, True, align="c")
    c.poly([(cx - .35, cy - .22), (cx + .3, cy - .32), (cx + .45, cy + .22), (cx - .22, cy + .34)], fill="#FFFFFF", line=ink, lw=1.75)
    c.oval(cx, cy, .07, fill=ink); c.text(cx - .6, cy + .38, 1.2, .24, b.get("unit", "unit amatan"), 10, ink, True, align="c")
