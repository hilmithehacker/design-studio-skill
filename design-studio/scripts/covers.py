"""Gaya cover tambahan: mosaic, year, notch, glass, mesh, wave."""
import random
from pathlib import Path
import ornaments as orn, fx, themes, blocks
from canvas import mix

def _g(t): return t.get("grad") or [t["dark"], t["accent"]]

def mosaic(c, p, doc, logo):
    """petak geometris + ikon bertema (laporan ESG/tahunan)"""
    t, W, H, k = c.t, c.W, c.H, c.k; tall = H > W; rng = random.Random(p.get("seed", 4))
    x0, y0, w, h = (0, H * .37, W, H * .63) if tall else (W * .46, 0, W * .54, H)
    nx = 6; s = w / nx; ny = int(h / s + .999); s2 = h / ny
    pal = t["series"][:5]; icons = p.get("icons") or ["leaf", "building-2", "users", "droplets", "sun", "recycle", "bus", "trees", "factory", "lightbulb", "wind", "solar-panel"]
    ii = 0
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * s, y0 + j * s2; col = pal[rng.randrange(len(pal))]; soft = mix(t["bg"], col, .22)
            kind = rng.choice(["icon", "icon", "solid", "quarter", "rings", "tri", "half", "empty", "dots"])
            if kind == "empty": continue
            if kind == "solid": c.rect(x, y, s, s2, fill=col)
            elif kind == "icon":
                c.rect(x, y, s, s2, fill=col); d = min(s, s2) * .62
                c.icon(icons[ii % len(icons)], x + (s - d) / 2, y + (s2 - d) / 2, d, "#FFFFFF", lw=2.2 * k); ii += 1
            elif kind == "quarter": c.rect(x, y, s, s2, fill=soft); c.sector(x, y + s2, 0, min(s, s2), 270, 360, col)
            elif kind == "rings":
                for q, cc in zip((1, .66, .33), (col, soft, col)): c.sector(x, y + s2, 0, min(s, s2) * q, 270, 360, cc)
            elif kind == "tri": c.poly([(x, y), (x, y + s2), (x + s, y + s2)], fill=col)
            elif kind == "half": c.rect(x, y, s, s2, fill=soft); c.sector(x + s / 2, y + s2, 0, min(s / 2, s2), 180, 360, col)
            else: orn.dots(c, x + .12, y + .12, s - .24, s2 - .24, col, .17 * k, .03 * k, False)
    m = .55 * k; cw = (W - 2 * m) if tall else W * .46 - 1.4 * m
    logo(c, m, m, t["accent"], doc.get("org", ""))
    c.text(m, H * (.09 if tall else .2), cw, H * (.19 if tall else .42), p["title"], 46 * (1.2 if tall else 1), t["accent"], True, True, valign="b", spacing=.95, min_size=22)
    c.text(m, H * (.29 if tall else .65), cw, H * .07 if tall else H * .14, p.get("subtitle", ""), 17, t["ink"], min_size=10)
    if not tall: c.text(m, H - m - .3 * k, cw, .3 * k, p.get("meta", ""), 11, t["muted"], True)

def year(c, p, doc, logo):
    """gradien hangat + angka tahun raksasa bertumpuk (pitch deck)"""
    t, W, H, k = c.t, c.W, c.H, c.k; g = _g(t); tall = H > W; m = .75 * k
    fx.mesh(c, 0, 0, W, H, g + [g[0]], p.get("seed", 6))
    orn.dots(c, m, m, W * .55, H - 2 * m, mix(g[1], "#FFFFFF", .4), .42 * k, .016 * k, False)
    yr = str(p.get("year", "2026"))
    for i, part in enumerate((yr[:2], yr[2:])):
        tb = c.sh.add_textbox(*(int(v * 914400) for v in (W - (5.6 if not tall else 4.6) * k, H * (.04 + .4 * i), 5.2 * k, H * .48)))
        tf = tb.text_frame; tf.word_wrap = False; r = tf.paragraphs[0].add_run(); r.text = part
        r.font.name = t["head"]; r.font.size = int(250 * k * 12700); r.font.color.rgb = __import__("canvas").rgb(t["highlight"])
        fx.grad_text(tb, [mix(t["highlight"], "#FFFFFF", .3), mix(g[0], g[1], .5)], 90)
    orn.waves(c, W * .4, H * .8, W * .62, H * .14, mix(g[1], "#FFFFFF", .35), 8, .22)
    logo(c, m, m, "#FFFFFF", doc.get("org", ""))
    c.text(m, H * .25, W * .52, H * .38, p["title"], 60, "#FFFFFF", False, True, valign="b", spacing=.92, min_size=26)
    c.text(m, H * .66, W * .58, H * .08, p.get("subtitle", ""), 16, "#FFFFFF", min_size=10)
    if p.get("button"):
        w = fx.chip(c, m, H * .78, p["button"] + "          ", "#FFFFFF", "#FFFFFF", .5, outline=True, size=12)
        fx.arrow_button(c, m + w - .46 * k, H * .78 + .06 * k, .38 * k, "#FFFFFF", g[0])

def notch(c, p, doc, logo):
    """foto/ilustrasi besar bersudut takik, judul duduk di takiknya (company profile)"""
    t, W, H, k = c.t, c.W, c.H, c.k; m = .45 * k; tall = H > W
    x, y, w, h = m, m + .55 * k, W - 2 * m, H - 2 * m - .55 * k
    blocks.photo(c, x, y, w, h, {"src": p.get("photo"), "seed": p.get("seed", 12)})
    nw, nh = w * (.8 if tall else .56), h * (.27 if tall else .42)
    c.rect(x - .02, y - .02, nw, nh, fill=t["bg"])
    for cx, cy in ((x + nw, y), (x, y + nh)):   # lengkung sambungan takik
        rr = .28 * k
        pts = [(cx, cy), (cx + rr, cy)] + [(cx + rr - rr * __import__("math").sin(i / 8 * 1.5708), cy + rr - rr * __import__("math").cos(i / 8 * 1.5708)) for i in range(9)]
        c.poly(pts, fill=t["bg"])
    logo(c, m, .3 * k, t["accent"], doc.get("org", ""))
    lines = p["title"].split("\n")
    lh = (nh - .25 * k) / max(len(lines), 2)
    for i, s in enumerate(lines):
        c.text(x, y + .1 * k + i * lh, nw - .25 * k, lh, s.upper(), 34, t["accent"] if i == 0 else t["ink"], True, True, valign="m", min_size=16)
    if p.get("subtitle"):
        fx.glass(c, x + .25 * k, y + nh + .2 * k, min(w - .5 * k, 5 * k), .6 * k, alpha=.6)
        c.text(x + .45 * k, y + nh + .2 * k, min(w - .9 * k, 4.6 * k), .6 * k, p["subtitle"], 13, "#10161F", valign="m", min_size=9)
    if p.get("meta"):
        bw, bh = (w * .8 if tall else w * .44), .9 * k
        c.rect(x + w - bw - .1, y + h - bh - .1, bw + .2, bh + .2, fill=t["bg"], r=.2)
        sp = c.rect(x + w - bw, y + h - bh, bw, bh, fill=t["accent"], r=.16 * k); fx.grad(sp, [t["accent"], t["accent2"]], 0)
        c.text(x + w - bw + .25 * k, y + h - bh, bw - .4 * k, bh, p["meta"], 13, themes.best_on(t["accent"]), True, valign="m", min_size=9)

def glass(c, p, doc, logo):
    """mesh gradien + objek 3D + kartu kaca (annual report modern)"""
    t, W, H, k = c.t, c.W, c.H, c.k; g = _g(t); m = .6 * k; tall = H > W
    fx.mesh(c, 0, 0, W, H, ["#F4F7FB"] + [mix(x_, "#FFFFFF", .62) for x_ in g] + ["#FFFFFF", mix(g[-1], "#FFFFFF", .3)], p.get("seed", 9), False)
    c.sector(-.2, H, 0, min(W, H) * .75, 270, 360, g[0], .75)
    cx, cy = W * .8, H * (.3 if not tall else .2)
    ring = c.oval(cx, cy, 1.55 * k, line="#FFFFFF", lw=14 * k); fx.shadow(ring, t["dark"], .25, 24, 10)
    fx.orb(c, cx, cy, 1.1 * k, g[0]); c.icon(p.get("icon", "leaf"), cx - .55 * k, cy - .55 * k, 1.1 * k, "#FFFFFF", lw=6 * k)
    fx.orb(c, W * .62, H * .14, .22 * k, g[-1]); fx.orb(c, W * .93, H * .66, .34 * k, g[0])
    gw = W * (.86 if tall else .62); fx.glass(c, m * 1.4, H * .42 if tall else H * .24, gw, H * .34 if tall else H * .56, alpha=.55, r=.3)
    logo(c, m, m, t["dark"], doc.get("org", ""))
    ty = H * .44 if tall else H * .29
    fx.chip(c, m * 1.4 + .35 * k, ty, p.get("kicker", "Laporan"), "#FFFFFF", t["dark"], .34)
    c.text(m * 1.4 + .35 * k, ty + .5 * k, gw - .6 * k, H * .22 if tall else H * .36, p["title"], 46, t["dark"], True, True, spacing=.95, min_size=22)
    c.text(m * 1.4 + .35 * k, H * (.69 if tall else .7), gw - .7 * k, .5 * k, p.get("subtitle", ""), 14, t["dark"], min_size=10)
    c.text(m, H - m - .2 * k, W - 2 * m, .34 * k, p.get("meta", ""), 12, t["dark"], True, align="r")

STYLES = {"mosaic": mosaic, "year": year, "notch": notch, "glass": glass}
