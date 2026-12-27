"""Gaya halaman: kotak/tanpa kotak, kepala halaman, garis kolom, pita kesimpulan."""
from canvas import mix, rgb, measure
import themes, ornaments as orn, fx

GAYA = {
 # nama: box, head, look, gap, fonts
 "modern":    dict(box="card",  head="clean",     look="soft",    gap=.12),
 "clean":     dict(box="none",  head="rule",      look="flat",    gap=.3),
 "editorial": dict(box="column",head="editorial", look="flat",    gap=.34, font=("Fraunces", "Figtree")),
 "swiss":     dict(box="bar",   head="side",      look="flat",    gap=.24, font=("Space Grotesk", "Inter")),
 "blok":      dict(box="blok",  head="band",      look="flat",    gap=.05),
 "garis":     dict(box="line",  head="center",    look="outline", gap=.14),
 "panel":     dict(box="none",  head="side",      look="flat",    gap=.28),
 "majalah":   dict(box="tint",  head="side-right",look="flat",    gap=.14, font=("Newsreader", "Libre Franklin")),
 "kaca":      dict(box="card",  head="center",    look="glass",   gap=.14),
}
CYCLE = ["modern", "clean", "blok", "editorial", "panel", "swiss", "garis", "majalah", "kaca"]

def pick(doc, page, index):
    name = page.get("gaya") or doc.get("gaya") or "modern"
    if name == "campur": name = CYCLE[index % len(CYCLE)]
    if name not in GAYA: raise SystemExit(f"gaya tidak dikenal: {name}. Pilihan: campur, {', '.join(GAYA)}")
    return name, GAYA[name]

def header(c, p, doc, kind, m):
    """gambar kepala; kembalikan area isi (x, y, w, h)"""
    t, W, H, k = c.t, c.W, c.H, c.k
    title, sub, kick = p["title"], p.get("subtitle", ""), p.get("kicker", "")
    foot = .4 * k
    if W < H and kind.startswith("side"): kind = "rule"
    if kind == "rule":
        if kick: c.text(m, .18 * k, W - 2 * m, .2 * k, kick.upper(), 9.5, t["accent"], True, track=1.4)
        c.text(m, .36 * k, W - 2 * m, .5 * k, title, 23, t["ink"], True, True, valign="m", min_size=14)
        c.line(m, .92 * k, W - m, .92 * k, t["ink"], 1.25); c.rect(m, .9 * k, .9 * k, .055 * k, fill=t["accent"])
        if sub: c.text(m, .98 * k, W - 2 * m, .24 * k, sub, 11, t["muted"], min_size=9)
        top = 1.3 * k if sub else 1.12 * k
        return m, top, W - 2 * m, H - top - foot
    if kind == "editorial":
        c.line(m, .16 * k, W - m, .16 * k, t["ink"], 2.5); c.line(m, .22 * k, W - m, .22 * k, t["ink"], .5)
        c.text(m, .27 * k, 3 * k, .2 * k, (kick or doc.get("org", "")).upper(), 9, t["accent"], True, track=2)
        c.text(W - m - 3 * k, .27 * k, 3 * k, .2 * k, p.get("edisi", doc.get("edisi", "")), 9, t["muted"], align="r")
        c.text(m, .48 * k, W - 2 * m, .56 * k, title, 29, t["ink"], False, True, align="c", valign="m", min_size=16)
        if sub: c.text(m + W * .1, 1.04 * k, W * .8 - 2 * m, .25 * k, sub, 11.5, t["muted"], align="c", min_size=9)
        c.line(m, 1.34 * k, W - m, 1.34 * k, t["ink"], .75)
        return m, 1.48 * k, W - 2 * m, H - 1.48 * k - foot
    if kind == "center":
        if kick: fx.chip(c, W / 2 - .7 * k, .13 * k, kick.upper(), t["accent"], themes.best_on(t["accent"]), .24, size=8.5)
        c.text(m + .5 * k, .4 * k, W - 2 * m - k, .46 * k, title, 23, t["ink"], True, True, align="c", valign="m", min_size=14)
        free = (W - measure(title, t['head'], 23 * k, True)) / 2 - m - .25 * k
        for sx in ((m, W - m - .9 * k) if free > .9 * k else ()):
            c.line(sx, .63 * k, sx + .9 * k, .63 * k, mix(t["bg"], t["accent"], .55), 1)
        if free > .9 * k: c.oval(m + .9 * k, .63 * k, .045 * k, fill=t["accent"]); c.oval(W - m - .9 * k, .63 * k, .045 * k, fill=t["accent"])
        if sub: c.text(m, .86 * k, W - 2 * m, .24 * k, sub, 11, t["muted"], align="c", min_size=9)
        return m, 1.2 * k, W - 2 * m, H - 1.2 * k - foot
    if kind.startswith("side"):
        right = kind == "side-right"; sw = 3.15 * k; sx = W - sw if right else 0
        sp = c.rect(sx, 0, sw, H, fill=t["dark"]); fx.grad(sp, [t["dark"], mix(t["dark"], (t.get("grad") or [t["accent"]])[-1], .55)], 75)
        on = themes.best_on(t["dark"]); soft = mix(on, t["dark"], .18); ix, iw = sx + .3 * k, sw - .6 * k
        if not p.get("stat"): orn.burst(c, sx + sw / 2, H - .85 * k, .55 * k, mix(t["dark"], t["highlight"], .5), 30)
        c.rect(ix, .34 * k, .5 * k, .07 * k, fill=t["highlight"])
        if kick: c.text(ix, .5 * k, iw, .22 * k, kick.upper(), 9.5, t["highlight"], True, track=1.3)
        c.text(ix, .76 * k, iw, 1.55 * k, title, 24, on, True, True, min_size=15, spacing=.98)
        y = 2.4 * k
        if sub: c.text(ix, y, iw, .8 * k, sub, 11.5, soft, min_size=9); y += .86 * k
        pts = p.get("points", [])
        bottom = H - (1.45 * k if p.get("stat") else .5 * k)
        rh = min(.82 * k, (bottom - y) / max(len(pts), 1))
        for i, s in enumerate(pts):
            c.line(ix, y + i * rh, ix + iw, y + i * rh, mix(t["dark"], on, .22), .5)
            c.text(ix, y + i * rh + .08 * k, .42 * k, .3 * k, f"{i+1:02d}", 13, t["highlight"], True, True)
            c.text(ix + .46 * k, y + i * rh + .09 * k, iw - .46 * k, rh - .12 * k, s, 10.5, on, min_size=8.5)
        if p.get("stat"):
            v, lab = p["stat"]
            c.text(ix, H - 1.4 * k, iw, .62 * k, v, 40, t["highlight"], True, True, valign="b", min_size=18)
            c.text(ix, H - .74 * k, iw, .4 * k, lab, 10, soft, min_size=8.5)
        x = m if right else sw + m * .7
        return x, .26 * k, W - sw - 1.7 * m, H - .26 * k - foot
    return None

def takeaway(c, p, gname, area):
    """pita kesimpulan di bawah area isi; kembalikan area yang tersisa"""
    text = p.get("takeaway")
    if not text: return area
    x, y, w, h = area; t, k = c.t, c.k; th = .5 * k; ty = y + h - th
    if GAYA[gname]["box"] in ("none", "column", "bar"):
        c.line(x, ty + .04 * k, x + w, ty + .04 * k, t["ink"], 1)
        c.text(x, ty + .08 * k, 1.35 * k, th - .1 * k, p.get("label_takeaway", "Jadi apa?"), 14, t["accent"], True, True, valign="m")
        c.text(x + 1.45 * k, ty + .08 * k, w - 1.45 * k, th - .1 * k, text, 12.5, t["ink"], valign="m", min_size=9)
    else:
        sp = c.rect(x, ty + .04 * k, w, th - .06 * k, fill=t["dark"], r=.0 if gname == "blok" else .1 * k)
        on = themes.best_on(t["dark"]); c.badge("lightbulb", x + .1 * k, ty + .1 * k, .32 * k, t["highlight"], themes.best_on(t["highlight"]))
        c.text(x + .52 * k, ty + .06 * k, w - .65 * k, th - .1 * k, text, 12, on, True, valign="m", min_size=9)
    return x, y, w, h - th - .08 * k
