"""Diagram konseptual (bentuk native)."""
import math
from blocks import panel, col, on, REGISTRY
from canvas import mix
import fx, ornaments as orn

def reg(f): REGISTRY[f.__name__.rstrip("_")] = f; return f
def soft(c, i, a=.16): return mix(c.t["bg"], col(c, i), a)

@reg
def venn(c, x, y, w, h, b):
    """sets [[judul, isi]] (2-3), center"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; s = b["sets"]; n = len(s)
    R = min(w / 5.8, h / (3.2 if n == 3 else 2.1)); cx, cy = x + w / 2, y + h / 2 + (R * .12 if n == 3 else 0)
    pos = [(cx - R * .62, cy), (cx + R * .62, cy)] if n == 2 else [(cx, cy - R * .55), (cx - R * .62, cy + R * .45), (cx + R * .62, cy + R * .45)]
    for i, (px, py) in enumerate(pos): c.oval(px, py, R, fill=col(c, i), alpha=.34, line=col(c, i), lw=1.5)
    for i, ((t, body), (px, py)) in enumerate(zip(s, pos)):
        side = -1 if px < cx - .01 else 1
        if n == 3 and i == 0: side = 1
        bx = x if side < 0 else cx + R * 1.75; bw = (cx - R * 1.75) - x if side < 0 else x + w - bx
        ly = py - (.62 if n == 3 and i == 0 else .36 if n == 2 or i == 0 else .12) * k
        c.line(px + side * R * .45, py, bx + (bw if side < 0 else 0), py, col(c, i), 1, True)
        c.text(bx, ly - .02, bw, .3 * k, t, 12.5, col(c, i), True, True, "r" if side < 0 else "l", "b", min_size=9)
        c.text(bx, ly + .42 * k, bw, .5 * k, body, 9.5, ink, False, False, "r" if side < 0 else "l", min_size=8)
    c.text(cx - R * .5, cy - R * .22, R, R * .44, b.get("center", ""), 11, ink, True, True, "c", "m", min_size=8)

@reg
def fishbone(c, x, y, w, h, b):
    """effect, bones [[kategori, [sebab...]]] (4 atau 6)"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; bones = b["bones"]; n = len(bones)
    cy = y + h / 2; hw = w * .19; sx = x + w - hw
    c.line(x + .1, cy, sx, cy, ink, 3)
    head = c.poly([(sx, cy - h * .17), (sx + hw * .2, cy - h * .2), (x + w, cy), (sx + hw * .2, cy + h * .2), (sx, cy + h * .17)], fill=c.t["dark"])
    c.text(sx + .05, cy - h * .14, hw * .74, h * .28, b["effect"], 13, on(c, c.t["dark"]), True, True, "c", "m", min_size=8.5)
    cols = (n + 1) // 2; cw = (sx - x) / cols
    for i, (cat, causes) in enumerate(bones):
        top = i < cols; j = i if top else i - cols
        bx = x + j * cw + cw * .72; ey = y + .34 * k if top else y + h - .34 * k
        c.line(bx - cw * .2, ey, bx + cw * .12, cy, col(c, i), 2)
        c.rect(bx - cw * .62, ey - .3 * k if top else ey, cw * .84, .3 * k, fill=col(c, i), r=.15 * k)
        c.text(bx - cw * .62, ey - .3 * k if top else ey, cw * .84, .3 * k, cat, 10.5, on(c, col(c, i)), True, True, "c", "m", min_size=8)
        span = abs(cy - ey) - .12 * k
        for q, s in enumerate(causes):
            f = (q + .6) / (len(causes) + .3); yy = ey + (cy - ey) * f
            lx = bx - cw * .2 + cw * .32 * f
            c.line(x + j * cw + .05, yy, lx, yy, mix(c.t["bg"], ink, .35), .75)
            c.text(x + j * cw + .05, yy - .23 * k, lx - x - j * cw - .1, .22 * k, s, 9, ink, False, False, "r", "b", min_size=8)

@reg
def flywheel(c, x, y, w, h, b):
    """steps [[judul, isi]], center"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; st = b["steps"]; n = len(st)
    R = min(h * .46, w * .22); cx, cy = x + w / 2, y + h / 2
    for i in range(n):
        a0 = -90 + i * 360 / n + 4; a1 = a0 + 360 / n - 14
        c.sector(cx, cy, R * .6, R, a0, a1, col(c, i))
        tip = math.radians(a1 + 11); a = math.radians(a1)
        P = lambda r, q: (cx + r * math.cos(q), cy + r * math.sin(q))
        c.poly([P(R * 1.08, a), P(R * .8, tip), P(R * .52, a)], fill=col(c, i))
        m = math.radians((a0 + a1) / 2); nx, ny = P(R * .8, m)
        c.text(nx - .25 * k, ny - .15 * k, .5 * k, .3 * k, f"{i+1}", 15, on(c, col(c, i)), True, True, "c", "m", fit=False)
    c.text(cx - R * .5, cy - R * .3, R, R * .6, b.get("center", ""), 13, ink, True, True, "c", "m", min_size=8)
    bw = w / 2 - R - .35 * k
    order = sorted(range(n), key=lambda i: math.radians(-90 + (i + .4) * 360 / n) and math.sin(math.radians(-90 + (i + .4) * 360 / n)))
    for side in (1, -1):
        ids = [i for i in order if (math.cos(math.radians(-90 + (i + .4) * 360 / n)) >= 0) == (side > 0)]
        for q, i in enumerate(ids):
            ty = y + (q + .5) * h / len(ids); bx = x + w - bw if side > 0 else x
            m = math.radians(-90 + (i + .4) * 360 / n)
            c.line(cx + R * 1.1 * math.cos(m), cy + R * 1.1 * math.sin(m), bx - .08 if side > 0 else bx + bw + .08, ty, col(c, i), 1, True)
            al = "l" if side > 0 else "r"
            c.text(bx, ty - .34 * k, bw, .3 * k, f"{i+1}. {st[i][0]}", 11.5, ink, True, True, al, "b", min_size=8.5)
            c.text(bx, ty + .02, bw, .42 * k, st[i][1], 9.5, mut, False, False, al, min_size=8)

@reg
def pyramid(c, x, y, w, h, b):
    """levels [[judul, isi]] dari puncak ke dasar"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; lv = b["levels"]; n = len(lv)
    pw = w * .46; cx = x + pw / 2; rh = h / n
    for i, (t, body) in enumerate(lv):
        w0, w1 = pw * (i + .25) / (n + .25), pw * (i + 1.25) / (n + .25); ty = y + i * rh
        c.poly([(cx - w0 / 2, ty + .02), (cx + w0 / 2, ty + .02), (cx + w1 / 2, ty + rh - .02), (cx - w1 / 2, ty + rh - .02)], fill=col(c, i))
        c.text(cx - w0 / 2, ty, max(w0, .5), rh, f"{i+1}", 16, on(c, col(c, i)), True, True, "c", "m", fit=False)
        c.line(cx + (w0 + w1) / 4, ty + rh / 2, x + pw + .2, ty + rh / 2, mix(c.t["bg"], ink, .35), .75, True)
        c.text(x + pw + .26, ty + .02, w - pw - .28, rh * .48, t, 12, col(c, i), True, True, valign="b", min_size=9)
        c.text(x + pw + .26, ty + rh * .52, w - pw - .28, rh * .46, body, 9.5, ink, min_size=8)

@reg
def matrix2x2(c, x, y, w, h, b):
    """axes [x, y], quads [TL,TR,BL,BR] [judul, isi], points [[label, x0-100, y0-100]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; g = .24 * k
    gx, gy, gw, gh = x + g, y, w - g, h - g
    for i, (t, body) in enumerate(b["quads"]):
        qx, qy = gx + (i % 2) * gw / 2, gy + (i // 2) * gh / 2; hi = i == b.get("focus", 1)
        c.rect(qx + .02, qy + .02, gw / 2 - .04, gh / 2 - .04, fill=mix(c.t["bg"], c.t["accent"], .22 if hi else .07))
        top = i < 2
        c.text(qx + .12, qy + (.08 if top else gh / 2 - .56 * k), gw / 2 - .24, .24 * k, t, 11, c.t["accent"] if hi else ink, True, True, min_size=8.5)
        c.text(qx + .12, qy + (.34 * k if top else gh / 2 - .3 * k), gw / 2 - .24, .24 * k, body, 9, mut, min_size=8)
    for i, (lab, px, py) in enumerate(b.get("points", [])):
        ax, ay = gx + gw * px / 100, gy + gh * (1 - py / 100)
        c.oval(ax, ay, .085 * k, fill=col(c, i), line="#FFFFFF", lw=1.5); c.text(ax + .11 * k, ay - .1 * k, 1.3 * k, .2 * k, lab, 9.5, ink, True, fit=False)
    c.text(gx, y + h - g + .03, gw, g - .03, b["axes"][0] + "  →", 10, mut, True, False, "c", "m")
    for i, ch in enumerate(["↑"]): c.text(x, gy + gh / 2 - .2 * k, g, .4 * k, ch, 13, mut, True, False, "c", "m", fit=False)
    c.text(x, gy, gw * .5, .2 * k, "", 9, mut)

@reg
def swimlane(c, x, y, w, h, b):
    """lanes [nama], steps [[lane_idx, kolom, label]] ; panah mengikuti urutan"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; ln = b["lanes"]; st = b["steps"]
    lw = 1.1 * k; nc = max(s[1] for s in st) + 1; rh = h / len(ln); cw = (w - lw) / nc
    for i, n in enumerate(ln):
        c.rect(x, y + i * rh + .02, w, rh - .04, fill=mix(c.t["bg"], col(c, i), .08)); c.rect(x, y + i * rh + .02, lw - .08, rh - .04, fill=col(c, i))
        c.text(x + .05, y + i * rh, lw - .18, rh, n, 10, on(c, col(c, i)), True, True, "c", "m", min_size=8)
    bh = min(rh * .7, .6 * k); P = lambda s: (x + lw + s[1] * cw + .06, y + s[0] * rh + (rh - bh) / 2)
    for a, z in zip(st, st[1:]):
        ax, ay = P(a); zx, zy = P(z); s_, e = (ax + cw - .12, ay + bh / 2), (zx, zy + bh / 2)
        mid = (s_[0] + e[0]) / 2
        c.poly([s_, (mid, s_[1]), (mid, e[1]), (e[0] - .06, e[1])], line=ink, lw=1.25, closed=False)
        c.poly([(e[0], e[1]), (e[0] - .09, e[1] - .055), (e[0] - .09, e[1] + .055)], fill=ink)
    for q, s in enumerate(st):
        px, py = P(s); r = c.rect(px, py, cw - .12, bh, fill="#FFFFFF", line=col(c, s[0]), lw=1.5, r=.08)
        c.text(px + .04, py, cw - .2, bh, s[2], 9.5, "#10161F", True, False, "c", "m", min_size=8)
        c.oval(px + .02, py + .02, .11 * k, fill=c.t["dark"]); c.text(px - .09 * k, py - .09 * k, .22 * k, .22 * k, str(q + 1), 8.5, on(c, c.t["dark"]), True, False, "c", "m", fit=False)

@reg
def stairs(c, x, y, w, h, b):
    """steps [[label, judul, isi, ikon?]] naik bertahap"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; st = b["steps"]; n = len(st); cw = w / n
    for i, (lab, t, body, *ic) in enumerate(st):
        sh = h * (.2 + .34 * i / max(n - 1, 1)); px = x + i * cw; py = y + h - sh
        s = c.rect(px + .03, py, cw - .06, sh, fill=col(c, i)); fx.grad(s, [col(c, i), mix(col(c, i), "#000000", .22)], 90)
        c.poly([(px + .03, py), (px + .14, py - .1 * k), (px + cw + .05, py - .1 * k), (px + cw - .03, py)], fill=mix(col(c, i), "#FFFFFF", .35))
        c.text(px + .12, py + .06, cw - .24, .4 * k, lab, 19, on(c, col(c, i)), True, True, valign="m", min_size=11)
        ty = py - 1.02 * k
        if ic: c.badge(ic[0], px + .1, ty - .42 * k, .36 * k, soft(c, i), col(c, i))
        c.text(px + .1, ty, cw - .16, .3 * k, t, 11.5, ink, True, True, valign="b", min_size=8.5)
        c.text(px + .1, ty + .34 * k, cw - .16, .52 * k, body, 9.5, mut, min_size=8)

@reg
def journey(c, x, y, w, h, b):
    """stages [[nama, skor 1-5, catatan]] : kurva pengalaman warga"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; st = b["stages"]; n = len(st); cw = w / n
    top, bot = y + .42 * k, y + h - .72 * k; Y = lambda s: bot - (bot - top) * (s - 1) / 4
    for i in range(n):
        c.rect(x + i * cw + .02, y, cw - .04, h, fill=mix(c.t["bg"], ink, .045 if i % 2 else .02))
        c.text(x + i * cw + .06, y + .05, cw - .12, .3 * k, st[i][0], 10.5, ink, True, True, "c", "m", min_size=8)
    pts = []
    for i in range(n - 1):
        (a, za), (b_, zb) = (x + (i + .5) * cw, Y(st[i][1])), (x + (i + 1.5) * cw, Y(st[i + 1][1]))
        pts += [(a + (b_ - a) * q / 14, za + (zb - za) * (3 * (q / 14) ** 2 - 2 * (q / 14) ** 3)) for q in range(15)]
    if pts: c.poly(pts, line=c.t["accent"], lw=2.75, closed=False)
    for i, (nm, s, note) in enumerate(st):
        px = x + (i + .5) * cw; good = "#1E8E5A" if s >= 4 else "#D08A11" if s == 3 else "#C0392B"
        c.oval(px, Y(s), .13 * k, fill=good, line="#FFFFFF", lw=2)
        c.text(px - .13 * k, Y(s) - .13 * k, .26 * k, .26 * k, str(s), 10, "#FFFFFF", True, False, "c", "m", fit=False)
        c.text(x + i * cw + .08, bot + .2 * k, cw - .16, .5 * k, note, 9, mut, False, False, "c", min_size=8)

@reg
def iceberg(c, x, y, w, h, b):
    """above [teks], below [teks]: gejala vs akar masalah"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; wl = y + h * .34; cx = x + w * .3; iw = w * .56
    c.rect(x, wl, w, y + h - wl, fill=mix(c.t["bg"], "#1F7FB8", .2))
    c.poly([(cx - iw * .17, wl), (cx - iw * .08, y + h * .14), (cx - iw * .02, y + h * .19), (cx + iw * .05, y + h * .03), (cx + iw * .19, wl)], fill=mix(c.t["bg"], "#1F7FB8", .12), line="#1F7FB8", lw=1.25)
    c.poly([(cx - iw * .17, wl), (cx + iw * .19, wl), (cx + iw * .42, y + h * .58), (cx + iw * .24, y + h * .9), (cx - iw * .06, y + h * .97), (cx - iw * .4, y + h * .72), (cx - iw * .34, y + h * .5)], fill=mix("#1F7FB8", "#0B2A4A", .45))
    orn.waves(c, x, wl - .04, w, .1, "#1F7FB8", 2, .03, 1.5)
    for lst, y0, y1, lab, color in ((b["above"], y, wl, "Yang tampak (gejala)", ink), (b["below"], wl, y + h, "Yang tersembunyi (akar)", ink)):
        bx = x + w * .62; c.text(bx, y0 + .05, w * .37, .26 * k, lab.upper(), 9.5, c.t["accent"], True, track=1)
        rh = min(.44 * k, (y1 - y0 - .34 * k) / max(len(lst), 1))
        for i, s in enumerate(lst):
            yy = y0 + .34 * k + i * rh; c.oval(bx + .05 * k, yy + .12 * k, .04 * k, fill=c.t["accent"])
            c.text(bx + .16 * k, yy, w * .38 - .18 * k, rh, s, 10, color, min_size=8)

@reg
def isostack(c, x, y, w, h, b):
    """lapisan isometrik (analisis overlay): layers [[judul, isi]] atas -> bawah"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; lv = b["layers"]; n = len(lv)
    pw = w * .46; ph = min(pw * .5, h * .44); step = (h - ph - .12) / max(n - 1, 1)
    for i in range(n - 1, -1, -1):
        cx, cy = x + pw / 2, y + i * step + ph / 2; color = col(c, i)
        top = [(cx, cy - ph / 2), (cx + pw / 2, cy), (cx, cy + ph / 2), (cx - pw / 2, cy)]
        c.poly([(cx - pw / 2, cy), (cx, cy + ph / 2), (cx, cy + ph / 2 + .08), (cx - pw / 2, cy + .08)], fill=mix(color, "#000000", .25))
        c.poly([(cx + pw / 2, cy), (cx, cy + ph / 2), (cx, cy + ph / 2 + .08), (cx + pw / 2, cy + .08)], fill=mix(color, "#000000", .12))
        c.poly(top, fill=mix(color, "#FFFFFF", .55), line=color, lw=1.25, alpha=.92)
        for q in (.3, .55, .75):   # tekstur data skematik
            px, py = cx + pw * (q - .5) * .7, cy + ph * (.55 - q) * .3
            c.poly([(px, py - ph * .12), (px + pw * .09, py), (px, py + ph * .08), (px - pw * .07, py - .01)], fill=mix(color, "#FFFFFF", .1 + q * .3))
    for i, (t, body) in enumerate(lv):
        cy = y + i * step + ph / 2; tx = x + pw + .3; rh = min(step, .62 * k)
        c.line(x + pw, cy, tx - .06, cy, col(c, i), 1, True)
        c.text(tx, cy - rh / 2, x + w - tx, rh * .46, t, 12, col(c, i), True, True, valign="b", min_size=9)
        c.text(tx, cy + .01, x + w - tx, rh * .48, body, 9.5, ink, min_size=8)

@reg
def beforeafter(c, x, y, w, h, b):
    """names [a, z], rows [[aspek, sebelum, sesudah]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k; rows = b["rows"]; nm = b.get("names", ["Sekarang", "Usulan"])
    aw = w * .18; cw = (w - aw - .45 * k) / 2; hh = .34 * k; rh = (h - hh) / len(rows)
    X0, X1 = x + aw, x + aw + cw + .45 * k
    for bx, t, f in ((X0, nm[0], mix(c.t["bg"], ink, .5)), (X1, nm[1], c.t["accent"])):
        c.rect(bx, y, cw, hh - .05, fill=f); c.text(bx, y, cw, hh - .05, t, 11, on(c, f), True, True, "c", "m")
    for i, (a, s, z) in enumerate(rows):
        ry = y + hh + i * rh
        c.text(x, ry, aw - .08, rh, a, 10.5, ink, True, True, valign="m", min_size=8.5)
        c.rect(X0, ry + .03, cw, rh - .06, fill=mix(c.t["bg"], ink, .06)); c.rect(X1, ry + .03, cw, rh - .06, fill=mix(c.t["bg"], c.t["accent"], .13))
        c.text(X0 + .1, ry, cw - .2, rh, s, 10, mut, valign="m", min_size=8); c.text(X1 + .1, ry, cw - .2, rh, z, 10, ink, True, valign="m", min_size=8)
        c.badge("arrow-right", X0 + cw + .09 * k, ry + rh / 2 - .135 * k, .27 * k, c.t["highlight"], on(c, c.t["highlight"]))
