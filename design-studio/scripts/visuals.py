"""Mesin chart & infografis tambahan (bentuk native). Mendaftar ke blocks.REGISTRY."""
import math, random
from blocks import panel, col, on, REGISTRY, spark
from canvas import mix, rgb, measure
import fx, ornaments as orn

def reg(f): REGISTRY[f.__name__.rstrip("_")] = f; return f
def nf(v): return (f"{v:,.1f}" if v != int(v) else f"{int(v):,}").replace(",", "X").replace(".", ",").replace("X", ".")
def soft(c, i, t=.16): return mix(c.t["bg"], col(c, i), t)

@reg
def bubbles(c, x, y, w, h, b):
    """lingkaran bersarang TAM/SAM/SOM; items [[label, nilai, ket]] besar -> kecil"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; it = b["items"]; n = len(it)
    R = min(h / 2, w * .26); cx, base = x + R + .05, y + h / 2 + R
    for i, (lab, val, *d) in enumerate(it):
        r = R * (1 - i * .27); s = c.oval(cx, base - r, r, fill=col(c, 0))
        fx.grad(s, [mix(c.t["bg"], c.t["accent"], .18 + .3 * i), mix(c.t["bg"], c.t["accent"], .42 + .29 * i)], 70)
        if i == n - 1: fx.shadow(s, c.t["accent"], .4, 16, 5)
    for i, (lab, val, *d) in enumerate(it):
        r = R * (1 - i * .27); ay = base - 2 * r + .24 * k
        rh = h / n; ry = y + i * rh; bx = cx + R + .3 * k; bw = x + w - bx
        c.line(cx, ay, bx, ry + rh / 2, mix(mut, c.t["bg"], .35), .75, True); c.oval(cx, ay, .045 * k, fill=c.t["dark"], line="#FFFFFF", lw=1)
        card = c.rect(bx, ry + .05, bw, rh - .1, fill=c.t["bg"], r=.12); fx.shadow(card, alpha=.1, blur=12, dist=3)
        if rh < .8 * k:   # baris rendah: nilai kiri, label+ket kanan
            c.text(bx + .1, ry + .05, bw * .42, rh - .1, val, 18, c.t["accent"], True, True, valign="m", min_size=11)
            c.text(bx + bw * .44, ry + .05, bw * .55, rh - .1, lab + ("\n" + d[0] if d else ""), 9, c.t["ink"], True, valign="m", min_size=8)
        else:
            c.text(bx + .12, ry + .08, bw - .2, rh * .42, val, 20, c.t["accent"], True, True, valign="b", min_size=11)
            c.text(bx + .12, ry + rh * .53, bw - .2, rh * .2, lab, 10, c.t["ink"], True, min_size=8)
            if d: c.text(bx + .12, ry + rh * .72, bw - .2, rh * .22, d[0], 9, c.t["muted"], min_size=8)

@reg
def radial(c, x, y, w, h, b):
    """busur konsentris bergradien; items [[label, persen]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; it = b["items"]
    n = len(it); R = min(h * .48, w * .27); cx, cy = x + R + .05, y + h / 2; th = R * .75 / n
    rh = min(h / n, .42 * k); ly0 = cy - rh * n / 2; bx = x + w * .6
    for i, (lab, v) in enumerate(it):
        r1 = R - i * th; r0 = r1 - th * .7
        c.sector(cx, cy, r0, r1, -90, 180, mix(c.t["surface"], c.t["ink"], .09))
        c.sector(cx, cy, r0, r1, -90, -90 + 270 * v / 100, col(c, i))
        ay = cy - r1 + th * .35; ly = ly0 + rh * (i + .5)
        c.line(cx, ay, bx - .25 * k, ay, mix(c.t["surface"], c.t["ink"], .25), .5, True)
        c.line(bx - .25 * k, ay, bx, ly, mix(c.t["surface"], c.t["ink"], .25), .5, True)
        c.rect(bx, ly - rh * .42, x + w - bx, rh * .84, fill=col(c, i), r=rh * .42)
        c.text(bx + .08, ly - rh * .42, x + w - bx - .12, rh * .84, f"{nf(v)}%  {lab}", 9.5, on(c, col(c, i)), True, valign="m", min_size=8)
    if b.get("center"): c.text(cx - R * .25, cy - R * .14, R * .5, R * .28, b["center"], 12, ink, True, True, "c", "m", min_size=8)

@reg
def discs(c, x, y, w, h, b):
    """tumpukan cakram 3D; items [[label, nilai]] besar -> kecil"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; it = b["items"]; n = len(it)
    R = min(w * .3, h * .36); cx = x + w * .34
    ys = [y + R * .4 + i * (h - R * .85) / max(n - 1, 1) for i in range(n)]
    for i in range(n - 1, -1, -1):
        r = R * (1 - i * .22); fx.disc(c, cx, ys[i], r, .2 * k, col(c, i))
    for i, (lab, val) in enumerate(it):
        r = R * (1 - i * .22)
        c.text(cx - r, ys[i] - r * .22, 2 * r, r * .44, val, 17, on(c, col(c, i)), True, True, "c", "m", min_size=9)
        c.line(cx + r + .03, ys[i], x + w * .68, ys[i], mix(mut, c.t["surface"], .3), .75, True)
        c.text(x + w * .7, ys[i] - .25 * k, w * .3, .5 * k, lab, 10, ink, True, valign="m", min_size=8)

@reg
def mosaic(c, x, y, w, h, b):
    """petak angka & warna; items [{v, label, span:[w,h], icon, fill}] pada grid cols×rows"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, {**b, "style": b.get("style", "plain")}); k = c.k
    nc, nr = b.get("cols", 4), b.get("rows", 3); g = .07 * k; cw, ch = (w - g * (nc - 1)) / nc, (h - g * (nr - 1)) / nr
    taken = set(); n = 0
    def rect(i, j, sw, sh): return x + i * (cw + g), y + j * (ch + g), sw * cw + (sw - 1) * g, sh * ch + (sh - 1) * g
    for it in b["items"]:
        sw, sh = it.get("span", [1, 1])
        spot = next(((i, j) for j in range(nr) for i in range(nc) if i + sw <= nc and j + sh <= nr and not any((i + a, j + q) in taken for a in range(sw) for q in range(sh))), None)
        if not spot: c.warn.append(f"petak tidak muat (hal {c.page})"); continue
        i, j = spot; taken |= {(i + a, j + q) for a in range(sw) for q in range(sh)}
        px, py, pw, ph = rect(i, j, sw, sh); fill = col(c, it.get("fill", n)); n += 1; fg = on(c, fill)
        c.rect(px, py, pw, ph, fill=fill)
        if it.get("icon"):
            d = min(pw, ph) * (.62 if not it.get("v") else .3)
            c.icon(it["icon"], px + ((pw - d) / 2 if not it.get("v") else pw - d - .1), py + ((ph - d) / 2 if not it.get("v") else .1), d, fg, lw=2 * k)
        if it.get("v"):
            c.text(px + .1, py + ph * .28, pw - .2, ph * .42, it["v"], min(34, ph / k * 34), fg, True, True, valign="b", min_size=12)
            c.text(px + .1, py + ph * .72, pw - .2, ph * .24, it.get("label", ""), 9.5, fg, min_size=8)
    for j in range(nr):   # isi petak kosong dengan tekstur halus
        for i in range(nc):
            if (i, j) not in taken:
                px, py, pw, ph = rect(i, j, 1, 1); c.rect(px, py, pw, ph, fill=mix(c.t["bg"], c.t["ink"], .07))
                orn.dots(c, px + .12, py + .12, pw - .24, ph - .24, mix(c.t["bg"], c.t["ink"], .2), .15 * k, .012 * k, False)

@reg
def cards(c, x, y, w, h, b):
    """kartu fitur tinggi bergradien bernomor; items [[judul, isi, ikon]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, {**b, "style": b.get("style", "plain")}); k = c.k
    it = b["items"]; n = len(it); g = .14 * k; cw = (w - g * (n - 1)) / n; g_ = c.t.get("grad") or [c.t["dark"], c.t["accent"]]
    for i, (title, body, *ic) in enumerate(it):
        px = x + i * (cw + g); s = c.rect(px, y, cw, h, fill=g_[0], r=.18 * k)
        fx.grad(s, [g_[-1], g_[0]], 70); fx.shadow(s, g_[0], .28, 18, 7)
        c.sector(px + cw, y, 0, cw * .55, 90, 180, "#FFFFFF", .12)
        c.text(px + .18 * k, y + .14 * k, cw * .6, .55 * k, f"{i + 1:02d}", 30, "#FFFFFF", True, True, min_size=16)
        if ic: fx_d = .42 * k; c.oval(px + cw - .38 * k, y + .38 * k, fx_d / 2 + .03, fill="#FFFFFF"); c.icon(ic[0], px + cw - .38 * k - fx_d * .3, y + .38 * k - fx_d * .3, fx_d * .6, g_[0])
        c.text(px + .18 * k, y + h * .34, cw - .36 * k, h * .2, title, 15, "#FFFFFF", True, True, valign="b", min_size=10)
        c.line(px + .18 * k, y + h * .57, px + .7 * k, y + h * .57, "#FFFFFF", 2)
        c.text(px + .18 * k, y + h * .61, cw - .36 * k, h * .36, body, 10.5, "#FFFFFF", min_size=8)

@reg
def milestones(c, x, y, w, h, b):
    """kartu panah berurutan; items [[kode, judul, isi]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, {**b, "style": b.get("style", "plain")}); k = c.k
    it = b["items"]; n = len(it); cw = w / n; tip = .16 * k; g_ = c.t.get("grad") or [c.t["dark"], c.t["accent"]]
    for i, (code, title, body) in enumerate(it):
        px = x + i * cw; fill = mix(g_[0], g_[-1], i / max(n - 1, 1))
        s = c.poly([(px, y), (px + cw - tip, y), (px + cw - tip, y + h * .4), (px + cw, y + h * .5), (px + cw - tip, y + h * .6), (px + cw - tip, y + h), (px, y + h)], fill=fill)
        fx.shadow(s, c.t["dark"], .2, 10, 4, 0); fg = on(c, fill)
        c.text(px + .12 * k, y + .12 * k, cw - .4 * k, .45 * k, code, 22, fg, True, True, min_size=13)
        c.text(px + .12 * k, y + .62 * k, cw - .38 * k, .45 * k, title, 11.5, fg, True, min_size=9)
        c.text(px + .12 * k, y + 1.14 * k, cw - .38 * k, h - 1.24 * k, body, 9.5, fg, min_size=8)

@reg
def hub(c, x, y, w, h, b):
    """inti di tengah + pil berikon di sekeliling; items [[judul, isi, ikon]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; it = b["items"]; n = len(it)
    cx, cy = x + w / 2, y + h / 2; R = min(h * .2, w * .12)
    orn.rings(c, cx, cy, R * 2.1, mix(c.t["surface"], c.t["accent"], .3), 2)
    pw, ph = w * .36, min(.78 * k, h / ((n + 1) // 2) - .1)
    left = (n + 1) // 2
    for i, (t, body, ic) in enumerate(it):
        L = i < left; m = left if L else n - left; j = i if L else i - left
        px = x if L else x + w - pw; py = y + (j + .5) * h / m - ph / 2
        c.line(px + pw if L else px, py + ph / 2, cx, cy, mix(c.t["surface"], c.t["accent"], .35), 1, True)
        s = c.rect(px, py, pw, ph, fill=col(c, i), r=ph / 2); fx.grad(s, [col(c, i), mix(col(c, i), "#FFFFFF", .22)], 0); fx.shadow(s, col(c, i), .3, 12, 4)
        d = ph * .74; ox = px + ph * .13
        c.oval(ox + d / 2, py + ph / 2, d / 2, fill="#FFFFFF"); c.icon(ic, ox + d * .22, py + ph / 2 - d * .28, d * .56, col(c, i))
        c.text(ox + d + .1, py + .05, pw - d - .4 * k, ph * .42, t, 11, on(c, col(c, i)), True, valign="b", min_size=8.5)
        c.text(ox + d + .1, py + ph * .5, pw - d - .4 * k, ph * .46, body, 9, on(c, col(c, i)), min_size=8)
    fx.orb(c, cx, cy, R, c.t["accent"])
    c.text(cx - R * .85, cy - R * .6, R * 1.7, R * 1.2, b.get("center", ""), 13, on(c, c.t["accent"]), True, True, "c", "m", min_size=8)

@reg
def waffle(c, x, y, w, h, b):
    """100 petak; items [[label, persen]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; it = b["items"]
    s = min(h / 10, w * .55 / 10); seq = sum(([i] * round(v) for i, (_, v) in enumerate(it)), [])
    for q in range(100):
        i, j = q % 10, q // 10
        c.rect(x + i * s, y + (9 - j) * s, s * .82, s * .82, fill=col(c, seq[q]) if q < len(seq) else mix(c.t["surface"], ink, .12), r=s * .2)
    lx = x + 10 * s + .2; rh = h / len(it)
    for i, (lab, v) in enumerate(it):
        c.text(lx, y + i * rh, x + w - lx, rh * .58, f"{nf(v)}%", 22, col(c, i), True, True, valign="b", min_size=11)
        c.text(lx, y + i * rh + rh * .6, x + w - lx, rh * .38, lab, 9.5, ink, min_size=8)

@reg
def pictogram(c, x, y, w, h, b):
    """isotype; value dari total, ikon berulang"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    tot, v = b.get("total", 10), b["value"]; nc = b.get("cols", min(tot, 10)); nr = math.ceil(tot / nc)
    hh = h * .34; s = min(w / nc, (h - hh) / nr)
    c.text(x, y, w * .42, hh, b.get("big", f"{v}/{tot}"), 30, c.t["accent"], True, True, valign="m", min_size=14)
    c.text(x + w * .45, y, w * .55, hh, b.get("label", ""), 10.5, ink, valign="m", min_size=8)
    for q in range(tot):
        c.icon(b.get("glyph", "user"), x + (q % nc) * s + s * .08, y + hh + (q // nc) * s + s * .08, s * .84,
               c.t["accent"] if q < v else mix(c.t["surface"], ink, .2), lw=2.4 * k)

@reg
def dumbbell(c, x, y, w, h, b):
    """sebelum vs sesudah; rows [[label, a, z]], names [a, z]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; rows = b["rows"]
    vals = [v for r in rows for v in r[1:3]]; lo, hi = b.get("min", 0), b.get("max", max(vals) * 1.08)
    lw = w * .26; hh = .28 * k; rh = (h - hh) / len(rows); X = lambda v: x + lw + (v - lo) / (hi - lo) * (w - lw - .35 * k)
    for i, nm in enumerate(b.get("names", ["Awal", "Akhir"])):
        ox = x + lw + i * 1.3 * k; c.oval(ox, y + hh / 2, .06 * k, fill=mix(mut, c.t["surface"], .35) if i == 0 else c.t["accent"])
        c.text(ox + .12 * k, y, 1.1 * k, hh, nm, 9, mut, True, valign="m")
    for i, (lab, a, z) in enumerate(rows):
        cy = y + hh + rh * (i + .5)
        c.line(x + lw, cy, x + w, cy, mix(c.t["surface"], ink, .09))
        c.text(x, cy - rh / 2, lw - .1, rh, lab, 10, ink, True, valign="m", min_size=8)
        c.rect(min(X(a), X(z)), cy - .035 * k, abs(X(z) - X(a)), .07 * k, fill=mix(c.t["accent"], c.t["surface"], .5))
        for v, fill, up in ((a, mix(mut, c.t["surface"], .35), v_ if (v_ := a < z) else False), (z, c.t["accent"], not a < z)):
            c.oval(X(v), cy, .085 * k, fill=fill, line="#FFFFFF", lw=1.25)
            c.text(X(v) - (.5 * k if up else -.12 * k), cy - .11 * k, .38 * k, .22 * k, nf(v), 9, ink, True, align="r" if up else "l", valign="m", fit=False)

@reg
def lollipop(c, x, y, w, h, b):
    """peringkat; items [[label, nilai]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; it = b["items"]; mx = max(v for _, v in it)
    rh = h / len(it); lw = w * .3
    for i, (lab, v) in enumerate(it):
        cy = y + rh * (i + .5); L = (w - lw - .6 * k) * v / mx; color = c.t["accent"] if i < b.get("top", 1) else mix(mut, c.t["surface"], .35)
        c.text(x, cy - rh / 2, lw - .1, rh, f"{i + 1}. {lab}", 9.5, ink, i < b.get("top", 1), valign="m", min_size=8)
        s = c.rect(x + lw, cy - .03 * k, L, .06 * k, fill=color, r=.03 * k)
        fx.grad(s, [mix(color, c.t["surface"], .65), color], 0)
        c.oval(x + lw + L, cy, .09 * k, fill=color, line="#FFFFFF", lw=1.5)
        c.text(x + lw + L + .16 * k, cy - .12 * k, .5 * k, .24 * k, nf(v), 10, ink, True, valign="m", fit=False)

@reg
def radar(c, x, y, w, h, b):
    """axes [..], series [{name, values 0-100}]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; ax = b["axes"]; n = len(ax)
    R = min(w * .3, (h - .6 * k) / 2); cx, cy = x + w / 2, y + (h - .25 * k) / 2
    P = lambda i, v: (cx + R * v / 100 * math.cos(-math.pi / 2 + 2 * math.pi * i / n), cy + R * v / 100 * math.sin(-math.pi / 2 + 2 * math.pi * i / n))
    for q in (25, 50, 75, 100): c.poly([P(i, q) for i in range(n)], line=mix(c.t["surface"], ink, .14), lw=.75)
    for i, a in enumerate(ax):
        c.line(cx, cy, *P(i, 100), mix(c.t["surface"], ink, .14))
        px, py = P(i, 120); al = "c" if abs(px - cx) < .1 else "l" if px > cx else "r"
        c.text(px - (.55 * k if al == "c" else 0 if al == "l" else 1.1 * k), py - .12 * k, 1.1 * k, .24 * k, a, 9, ink, True, False, al, "m", min_size=8)
    for j, s in enumerate(b["series"]):
        pts = [P(i, v) for i, v in enumerate(s["values"])]
        c.poly(pts, fill=col(c, j), alpha=.18); c.poly(pts, line=col(c, j), lw=2.25)
        for p in pts: c.oval(*p, .04 * k, fill=col(c, j), line="#FFFFFF", lw=.75)
        c.oval(x + j * 1.5 * k + .08, y + h - .09 * k, .06 * k, fill=col(c, j)); c.text(x + j * 1.5 * k + .2, y + h - .2 * k, 1.2 * k, .22 * k, s["name"], 9, ink, True, valign="m")

def _squarify(vals, x, y, w, h):
    if not vals: return []
    if len(vals) == 1: return [(x, y, w, h)]
    tot = sum(vals); acc = 0
    for i, v in enumerate(vals):
        acc += v
        if acc >= tot / 2: break
    i = max(1, min(i + 1, len(vals) - 1)); f = sum(vals[:i]) / tot
    if w >= h: return _squarify(vals[:i], x, y, w * f, h) + _squarify(vals[i:], x + w * f, y, w * (1 - f), h)
    return _squarify(vals[:i], x, y, w, h * f) + _squarify(vals[i:], x, y + h * f, w, h * (1 - f))

@reg
def treemap(c, x, y, w, h, b):
    """items [[label, nilai]] urut besar ke kecil"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); it = sorted(b["items"], key=lambda r: -r[1]); tot = sum(v for _, v in it)
    for i, ((lab, v), (px, py, pw, ph)) in enumerate(zip(it, _squarify([v for _, v in it], x, y, w, h))):
        fill = mix(c.t["accent"], c.t["bg"], min(.72, i * .13)); c.rect(px + .02, py + .02, pw - .04, ph - .04, fill=fill, r=.05)
        if pw > .6 and ph > .4:
            c.text(px + .1, py + .06, pw - .18, ph * .45, f"{v / tot * 100:.0f}%", min(24, ph / c.k * 30), on(c, fill), True, True, min_size=10)
            c.text(px + .1, py + ph - .34 * c.k, pw - .18, .3 * c.k, lab, 9.5, on(c, fill), True, valign="b", min_size=8)

@reg
def heatgrid(c, x, y, w, h, b):
    """matriks nilai; cols, rows [[label, v...]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; cols, rows = b["cols"], b["rows"]
    vals = [v for r in rows for v in r[1:]]; lo, hi = min(vals), max(vals)
    lw = w * .24; hh = .28 * k; cw, rh = (w - lw) / len(cols), (h - hh) / len(rows)
    for j, cl in enumerate(cols): c.text(x + lw + j * cw, y, cw, hh, cl, 9, mut, True, False, "c", "m", min_size=8)
    for i, (lab, *vs) in enumerate(rows):
        ry = y + hh + i * rh; c.text(x, ry, lw - .08, rh, lab, 9.5, ink, True, valign="m", min_size=8)
        for j, v in enumerate(vs):
            fill = mix(mix(c.t["bg"], c.t["accent"], .08), c.t["accent"], (v - lo) / ((hi - lo) or 1))
            c.rect(x + lw + j * cw + .02, ry + .02, cw - .04, rh - .04, fill=fill, r=.05)
            c.text(x + lw + j * cw, ry, cw, rh, nf(v), 9.5, on(c, fill), True, align="c", valign="m", min_size=8)

@reg
def waterfall(c, x, y, w, h, b):
    """steps [[label, delta]] ; baris pertama = nilai awal, total dihitung"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; st = b["steps"]
    cum = []; run = 0
    for i, (lab, d) in enumerate(st): a = run; run += d; cum.append((lab, a if i else 0, run, d, i == 0))
    cum.append((b.get("total", "Total"), 0, run, run, True))
    hi = max(max(a, z) for _, a, z, _, _ in cum); base = y + h - .42 * k; H = base - y - .3 * k; cw = w / len(cum)
    for i, (lab, a, z, d, tot) in enumerate(cum):
        top, bot = base - H * max(a, z) / hi, base - H * min(a, z) / hi
        fill = c.t["dark"] if tot else "#1E8E5A" if d > 0 else "#C0392B"
        s = c.rect(x + i * cw + cw * .18, top, cw * .64, max(bot - top, .02), fill=fill, r=.04); fx.grad(s, [mix(fill, "#FFFFFF", .22), fill], 90)
        c.text(x + i * cw, top - .25 * k, cw, .22 * k, (("+" if d > 0 and not tot else "") + nf(d)), 10, ink, True, align="c", fit=False)
        c.text(x + i * cw + .02, base + .06, cw - .04, .36 * k, lab, 9, mut, align="c", min_size=8)
        if i < len(cum) - 1: c.line(x + i * cw + cw * .82, base - H * z / hi, x + i * cw + cw * 1.18, base - H * z / hi, mut, .75, True)
    c.line(x, base, x + w, base, mix(c.t["surface"], ink, .3))

@reg
def scatter(c, x, y, w, h, b):
    """points [[x,y,label?]]; garis regresi & R² dihitung dari data"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; pts = b["points"]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; n = len(pts); mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((v - mx) ** 2 for v in xs); sxy = sum((a - mx) * (d - my) for a, d in zip(xs, ys)); syy = sum((v - my) ** 2 for v in ys)
    m = sxy / sxx; q = my - m * mx; r2 = sxy ** 2 / (sxx * syy)
    ex, ey = (max(xs) - min(xs)) * .08, (max(ys) - min(ys)) * .1
    x0, x1, y0, y1 = min(xs) - ex, max(xs) + ex, min(ys) - ey, max(ys) + ey
    gx, gy, gw, gh = x + .42 * k, y, w - .42 * k, h - .42 * k
    P = lambda a, d: (gx + (a - x0) / (x1 - x0) * gw, gy + gh - (d - y0) / (y1 - y0) * gh)
    for i in range(5):
        yy = gy + gh * i / 4; c.line(gx, yy, gx + gw, yy, mix(c.t["surface"], ink, .1))
        c.text(x, yy - .09 * k, .36 * k, .18 * k, nf(round(y1 - (y1 - y0) * i / 4, 1)), 9, mut, align="r", fit=False)
        c.text(gx + gw * i / 4 - .25 * k, gy + gh + .03, .5 * k, .18 * k, nf(round(x0 + (x1 - x0) * i / 4, 1)), 9, mut, align="c", fit=False)
    ends = [(a, min(max(m * a + q, y0), y1)) for a in (min(xs), max(xs))]
    c.line(*P(*ends[0]), *P(*ends[1]), c.t["highlight"], 2.25)
    for p in pts:
        px, py = P(p[0], p[1]); c.oval(px, py, .06 * k, fill=c.t["accent"], line="#FFFFFF", lw=.75, alpha=.85)
        if len(p) > 2: c.text(px + .08 * k, py - .1 * k, .9 * k, .2 * k, p[2], 9, ink, fit=False)
    fx.chip(c, gx + gw - 1.7 * k, gy + .05, f"R² = {r2:.2f}".replace(".", ",") + f"  ·  n = {n}", c.t["dark"], on(c, c.t["dark"]))
    c.text(gx, y + h - .2 * k, gw, .2 * k, f"{b.get('x', 'X')} →   ·   ↑ {b.get('y', 'Y')}", 9, mut, True, False, "c")

@reg
def popyramid(c, x, y, w, h, b):
    """groups [..] dari muda ke tua, left [..], right [..]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; g, L, R = b["groups"], b["left"], b["right"]
    mx = max(L + R); mid = .7 * k; side = (w - mid) / 2; hh = .28 * k; rh = (h - hh) / len(g); names = b.get("names", ["Laki-laki", "Perempuan"])
    c.text(x, y, side, hh, names[0], 10, col(c, 0), True, False, "r", "m"); c.text(x + side + mid, y, side, hh, names[1], 10, col(c, 1), True, False, "l", "m")
    for i, lab in enumerate(g):
        ry = y + h - (i + 1) * rh
        c.text(x + side, ry, mid, rh, lab, 9, mut, True, False, "c", "m", min_size=8)
        for j, v in enumerate((L[i], R[i])):
            bw = (side - .4 * k) * v / mx; bx = x + side - bw if j == 0 else x + side + mid
            c.rect(bx, ry + rh * .12, bw, rh * .76, fill=col(c, j), r=rh * .2)
            c.text(bx - .4 * k if j == 0 else bx + bw + .05, ry, .35 * k, rh, nf(v), 9, ink, True, False, "r" if j == 0 else "l", "m", fit=False)

@reg
def flow(c, x, y, w, h, b):
    """sankey dua sisi; links [[dari, ke, nilai]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; ln = b["links"]
    A = list(dict.fromkeys(l[0] for l in ln)); Z = list(dict.fromkeys(l[1] for l in ln)); tot = sum(l[2] for l in ln)
    lw = w * .2; gap = .08 * k; nw = .13 * k
    def stack(names, idx):
        sc = (h - gap * (len(names) - 1)) / tot; pos, yy = {}, y
        for n in names:
            v = sum(l[2] for l in ln if l[idx] == n); pos[n] = [yy, v * sc, yy, v]; yy += v * sc + gap
        return pos, sc
    a, sa = stack(A, 0); z, sz = stack(Z, 1); x0, x1 = x + lw + nw, x + w - lw - nw
    for s, t, v in sorted(ln, key=lambda l: (A.index(l[0]), Z.index(l[1]))):
        h0, h1 = v * sa, v * sz; y0, y1 = a[s][2], z[t][2]; a[s][2] += h0; z[t][2] += h1
        S = lambda u: u * u * (3 - 2 * u)
        top = [(x0 + (x1 - x0) * i / 20, y0 + (y1 - y0) * S(i / 20)) for i in range(21)]
        bot = [(x0 + (x1 - x0) * i / 20, y0 + h0 + (y1 + h1 - y0 - h0) * S(i / 20)) for i in range(20, -1, -1)]
        c.poly(top + bot, fill=col(c, A.index(s)), alpha=.42)
    for names, pos, bx, left in ((A, a, x + lw, True), (Z, z, x + w - lw - nw, False)):
        for i, n in enumerate(names):
            py, ph, _, v = pos[n]; c.rect(bx, py, nw, ph, fill=col(c, i) if left else c.t["dark"])
            c.text(x if left else x + w - lw + .06, py + ph / 2 - .18 * k, lw - .06, .36 * k, f"{n}\n{nf(v)}", 9, ink, True, False, "r" if left else "l", "m", min_size=8)

@reg
def nav(c, x, y, w, h, b):
    """tab navigasi antar-bagian; items [..], active"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, {**b, "style": "plain"}); px = x
    for i, s in enumerate(b["items"]):
        act = i == b.get("active", 0)
        px += fx.chip(c, px, y + max(0, (h - .28 * c.k) / 2), s, c.t["accent"] if act else mix(c.t["bg"], c.t["ink"], .18), on(c, c.t["accent"]) if act else mut, outline=not act) + .08 * c.k
