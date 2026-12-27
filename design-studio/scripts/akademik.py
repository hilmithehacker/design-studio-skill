"""Gaya paparan akademik: kepala kanan atas (bab, nomor, logo), sampul bersih, diagram masukan ke inti."""
import themes, blocks, covers2, fx
from blocks import col, REGISTRY
from canvas import mix

def logo_bulat(c, cx, cy, r, src):
    """logo utuh di dalam lingkaran putih berbayang; rasio gambar dipertahankan"""
    fx.shadow(c.oval(cx, cy, r, fill="#FFFFFF"), "#12233B", .22, 12, 3)
    from PIL import Image
    iw, ih = Image.open(src).size; s = r * 1.4 / max(iw, ih)
    c.sh.add_picture(str(src), int((cx - iw * s / 2) * 914400), int((cy - ih * s / 2) * 914400), int(iw * s * 914400), int(ih * s * 914400))

def kepala(c, p, doc, m):
    """head: akademik. Judul kiri; penanda bab, nomor, logo di kanan atas. Mengembalikan area isi."""
    t, W, H, k = c.t, c.W, c.H, c.k
    right = W - m
    if doc.get("logo"): logo_bulat(c, right - .28 * k, .42 * k, .28 * k, doc["logo"]); right -= .7 * k
    c.rect(right - .6 * k, .28 * k, .6 * k, .28 * k, fill=t["accent"], r=.14 * k)
    c.text(right - .6 * k, .28 * k, .6 * k, .28 * k, f"{c.page:02d}", 10.5, themes.best_on(t["accent"]), True, align="c", valign="m")
    if p.get("kicker"): c.text(right - 5.2 * k, .28 * k, 4.5 * k, .28 * k, p["kicker"], 10.5, t["accent"], True, align="r", valign="m")
    c.text(m, .5 * k, W - 2 * m - 1.2 * k, .52 * k, p["title"], 26, t["ink"], True, True, valign="m", min_size=16)
    if p.get("subtitle"): c.text(m, 1.04 * k, W - 2 * m, .28 * k, p["subtitle"], 12, t["muted"], min_size=9)
    return (m, 1.45 * k, W - 2 * m, H - 1.45 * k - .42 * k)

def sampul_bersih(c, p, doc, _logo):
    """kiri terang: identitas dan judul; kanan gelap: satu visual (`visual: {type: ...}` atau photo)"""
    t, W, H, k = c.t, c.W, c.H, c.k
    sx = W * .59; ink, mut = t["ink"], t["muted"]; m = .7 * k
    c.gradient(sx, 0, W - sx, H, mix(t["dark"], "#000000", .2), mix(t["dark"], t["accent"], .35), 60)
    v = p.get("visual")
    if v: REGISTRY[v["type"]](c, sx + .35 * k, .8 * k, W - sx - .7 * k, H - 1.6 * k, v)
    else: blocks.photo(c, sx + .35 * k, .8 * k, W - sx - .7 * k, H - 1.6 * k, {"src": p.get("photo"), "seed": p.get("seed", 4)})
    x = m
    if doc.get("logo"): logo_bulat(c, m + .38 * k, .95 * k, .38 * k, doc["logo"]); x += .92 * k
    c.text(x, .66 * k, sx - x - .3, .3 * k, doc.get("org", ""), 13, ink, True)
    c.text(x, .98 * k, sx - x - .3, .28 * k, doc.get("unit", ""), 10.5, mut)
    c.text(m, 2.08 * k, sx - 2 * m, .3 * k, p.get("kicker", ""), 12.5, t["accent"], True)
    c.rect(m, 2.48 * k, .7 * k, .06 * k, fill=t["accent"])
    c.text(m, 2.76 * k, sx - m - .4 * k, 2.6 * k, p["title"], 30, ink, True, True, spacing=1.08, min_size=20)
    people = p.get("people", [])[:2]
    if people:
        c.line(m, 5.72 * k, sx - .5 * k, 5.72 * k, mix(t["bg"], ink, .15), 1)
        for i, (role, name, note) in enumerate(people):
            px = m + i * (sx - 2 * m) / 2
            c.text(px, 5.92 * k, 3 * k, .24 * k, role, 9.5, mut)
            c.text(px, 6.2 * k, (sx - 2 * m) / 2, .32 * k, name, 15, ink, True, True, min_size=10)
            c.text(px, 6.54 * k, 3 * k, .26 * k, note, 10.5, mut)
covers2.STYLES["bersih"] = sampul_bersih

def input_inti(c, x, y, w, h, b):
    """inti [atas, besar, bawah]; kiri/kanan/bawah: {huruf, judul, items: [..], sorot: bool}.
    Penghubung selalu menempel pada tepi panel dan lingkaran. `sorot` memberi warna kedua (hanya untuk satu panel)."""
    t = c.t; cx = x + w / 2; bh = h * .3 if b.get("bawah") else 0; th = h - bh - (.35 if bh else 0)
    cy = y + th / 2; r = min(th * .34, w * .11); pw = w * .3
    def panel(d, px, py, pww, phh, warna):
        c.rect(px, py, pww, phh, fill=mix(t["bg"], warna, .08), r=.12)
        hd = c.rect(px, py, pww, .6, fill=warna, r=.12); fx.grad(hd, [mix(warna, "#000000", .3), warna], 0)
        c.oval(px + .38, py + .3, .22, fill="#FFFFFF")
        c.text(px + .16, py + .08, .44, .44, d["huruf"], 16, warna, True, True, "c", "m")
        c.text(px + .72, py + .08, pww - .82, .44, d["judul"], 13, themes.best_on(warna), True, True, valign="m", min_size=10)
        it = d.get("items", [])
        if not it: return
        ncol = 1 if len(it) <= 3 and pww < w * .5 else (min(4, len(it)) if pww > w * .5 else 2)
        rows = -(-len(it) // ncol); rh = min(.5, (phh - .78) / rows)
        for i, s in enumerate(it):
            c.text(px + .2 + (i % ncol) * (pww - .3) / ncol, py + .72 + (i // ncol) * rh, (pww - .3) / ncol - .05, rh, s, 11, t["ink"], valign="m", min_size=9)
    def link(x1, y1, x2, y2, warna):
        c.line(x1, y1, x2, y2, warna, 3); c.oval(x1, y1, .075, fill=warna)
        dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1); q = .11
        c.poly([(x2 + dx * .02, y2 + dy * .02), (x2 - dx * q * 1.5 - dy * q, y2 - dy * q * 1.5 - dx * q),
                (x2 - dx * q * 1.5 + dy * q, y2 - dy * q * 1.5 + dx * q)], fill=warna)
    main = t["accent"]; hot = t.get("alert", "#C0462F")
    for side, px, a, z in (("kiri", x, x + pw, cx - r), ("kanan", x + w - pw, x + w - pw, cx + r)):
        d = b.get(side)
        if d:
            k_ = hot if d.get("sorot") else main; panel(d, px, y, pw, th, k_); link(a, cy, z, cy, k_)
    if bh:
        d = b["bawah"]; k_ = hot if d.get("sorot") else main; py = y + h - bh
        panel(d, x + w * .1, py, w * .8, bh, k_); link(cx, py, cx, cy + r, k_)
    c.oval(cx, cy, r + .18, line=mix(t["bg"], main, .35), lw=1)
    core = c.oval(cx, cy, r, fill=main); fx.grad(core, [mix(main, "#000000", .55), main], 45); fx.shadow(core, "#12233B", .25, 16, 5)
    a, big, z = b.get("inti", ["", "P", ""])
    c.text(cx - r, cy - r * .62, 2 * r, .24, a, 10, "#FFFFFF", align="c")
    c.text(cx - r, cy - .28, 2 * r, .56, big, 32, "#FFFFFF", True, True, "c", "m")
    c.text(cx - r, cy + r * .32, 2 * r, .26, z, 10, "#FFFFFF", align="c")
REGISTRY["input_inti"] = input_inti
