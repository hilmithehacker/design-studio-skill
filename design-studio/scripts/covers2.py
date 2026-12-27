"""Cover dengan komposisi tipografi beragam. align: left|center|right."""
from canvas import mix, measure
import themes, fx, ornaments as orn, scenes, blocks

def _al(p, d="left"): return {"left": "l", "center": "c", "right": "r"}[p.get("align", d)]
def _g(t): return t.get("grad") or [t["dark"], t["accent"]]

def center(c, p, doc, logo):
    """tipografi di tengah, cincin & titik mengapit, ilustrasi tipis di bawah"""
    t, W, H, k = c.t, c.W, c.H, c.k
    scenes.draw(c, 0, H * .68, W, H * .32, p.get("scene", "city"), p.get("seed", 5))
    for sx in (0, W):
        orn.rings(c, sx, 0, 2.2 * k, mix(t["bg"], t["accent"], .35), 5)
    org = doc.get("org", "")
    fx.chip(c, W / 2 - (measure(org.upper(), t["body"], 9.5 * k, True) + .28 * k) / 2, .5 * k, org.upper(), t["accent"], themes.best_on(t["accent"]))
    c.text(W * .09, H * .15, W * .82, H * .34, p["title"], 58, t["ink"], True, True, "c", "b", min_size=24, spacing=.94)
    c.rect(W / 2 - .5 * k, H * .515, k, .07 * k, fill=t["highlight"])
    c.text(W * .17, H * .55, W * .66, H * .08, p.get("subtitle", ""), 16, t["muted"], align="c", min_size=10)
    c.rect(0, H - .42 * k, W, .42 * k, fill=t["dark"]); c.text(0, H - .42 * k, W, .42 * k, p.get("meta", ""), 11, themes.best_on(t["dark"]), True, False, "c", "m")

def right(c, p, doc, logo):
    """judul rata kanan, ilustrasi/foto di kiri"""
    t, W, H, k = c.t, c.W, c.H, c.k; iw = W * .44; m = .65 * k
    if p.get("photo"): blocks.photo(c, 0, 0, iw, H, {"src": p["photo"]})
    else: scenes.draw(c, 0, 0, iw, H, p.get("scene", "coast"), p.get("seed", 3))
    for i, col_ in enumerate((t["accent"], t["accent2"], t["highlight"])): c.rect(iw + i * .09 * k, 0, .09 * k, H * (1 - i * .18), fill=col_)
    tx = iw + .7 * k; tw = W - tx - m
    logo(c, W - m - 2.6 * k, m, t["accent"], doc.get("org", ""))
    c.text(tx, H * .19, tw, H * .42, p["title"], 50, t["ink"], True, True, "r", "b", min_size=22, spacing=.95)
    c.rect(W - m - 1.4 * k, H * .64, 1.4 * k, .08 * k, fill=t["accent"])
    c.text(tx, H * .68, tw, H * .14, p.get("subtitle", ""), 15, t["muted"], align="r", min_size=10)
    c.text(tx, H - m - .25 * k, tw, .3 * k, p.get("meta", ""), 11, t["accent"], True, align="r")

def masthead(c, p, doc, logo):
    """gaya majalah: nama terbitan besar di tengah, kolom teaser"""
    t, W, H, k = c.t, c.W, c.H, c.k; m = .5 * k
    c.line(m, .3 * k, W - m, .3 * k, t["ink"], 3)
    c.text(m, .38 * k, W - 2 * m, 1.05 * k, p.get("masthead", doc.get("org", "KAJIAN")).upper(), 62, t["accent"], False, True, "c", "m", min_size=24, track=4)
    c.line(m, 1.5 * k, W - m, 1.5 * k, t["ink"], .75); c.text(m, 1.54 * k, W - 2 * m, .24 * k, p.get("meta", ""), 10, t["muted"], True, False, "c", track=2)
    c.line(m, 1.84 * k, W - m, 1.84 * k, t["ink"], .75)
    top = 2.02 * k; fw = (W - 2 * m) * .64
    if H > W:   # tegak: ilustrasi di atas, judul dan daftar di bawah
        ih = H * .44; fw = W - 2 * m
        if p.get("photo"): blocks.photo(c, m, top, fw, ih, {"src": p["photo"]})
        else: scenes.draw(c, m, top, fw, ih, p.get("scene", "hills"), p.get("seed", 8))
        y = top + ih + .15 * k
        c.text(m, y, fw, H * .14, p["title"], 52, t["ink"], True, True, min_size=22, spacing=.93); y += H * .15
        c.text(m, y, fw, H * .06, p.get("subtitle", ""), 19, t["muted"], min_size=11); y += H * .08
        ts = p.get("teasers", [])[:3]; cw = fw / max(len(ts), 1)
        for i, s in enumerate(ts):
            x = m + i * cw; c.line(x, y, x + cw - .15 * k, y, t["ink"], 1)
            c.text(x, y + .08 * k, cw - .15 * k, .4 * k, f"{i+1:02d}", 20, t["accent"], True, True)
            c.text(x, y + .55 * k, cw - .15 * k, .7 * k, s, 14, t["ink"], min_size=10)
        return
    if p.get("photo"): blocks.photo(c, m, top, fw, H - top - m, {"src": p["photo"]})
    else: scenes.draw(c, m, top, fw, H - top - m, p.get("scene", "hills"), p.get("seed", 8))
    tx = m + fw + .28 * k; tw = W - m - tx
    c.text(tx, top, tw, 2.25 * k, p["title"], 46, t["ink"], True, True, valign="b", min_size=20, spacing=.93)
    c.text(tx, top + 2.4 * k, tw, .8 * k, p.get("subtitle", ""), 17, t["muted"], min_size=9)
    y = top + 3.3 * k
    for i, s in enumerate(p.get("teasers", [])[:3]):
        if y > H - m - .5 * k: break
        c.line(tx, y, tx + tw, y, mix(t["bg"], t["ink"], .3), .75)
        c.text(tx, y + .07 * k, .4 * k, .35 * k, f"{i+1}", 18, t["accent"], True, True); c.text(tx + .42 * k, y + .1 * k, tw - .42 * k, .42 * k, s, 10.5, t["ink"], min_size=8.5)
        y += .56 * k

def typo(c, p, doc, logo):
    """tipografi raksasa di tengah di atas blok warna"""
    t, W, H, k = c.t, c.W, c.H, c.k; g = _g(t)
    bg = c.rect(0, 0, W, H, fill=t["dark"]); fx.grad(bg, [g[0], t["dark"], mix(g[-1], t["dark"], .25)], 35)
    big = p.get("word", p["title"].split()[0]).upper()
    c.text(W * .04, 0, W * .92, H * .34, big, 170 if W > H else 130, "#FFFFFF", True, True, "c", "m", min_size=60)
    fx.outline_text(c.sh[len(c.sh) - 1], mix(t["dark"], "#FFFFFF", .42), 1.25)
    on = "#FFFFFF"
    c.text(W * .1, H * .36, W * .8, H * .31, p["title"], 50, on, True, True, "c", "m", min_size=22, spacing=.95)
    c.rect(W / 2 - .06 * k, H * .69, .12 * k, .12 * k, fill=t["highlight"])
    c.text(W * .18, H * .74, W * .64, H * .09, p.get("subtitle", ""), 15, on, align="c", min_size=10)
    c.text(.5 * k, H - .55 * k, W / 2, .3 * k, doc.get("org", ""), 11, on, True); c.text(W / 2, H - .55 * k, W / 2 - .5 * k, .3 * k, p.get("meta", ""), 11, on, align="r")
    for x_ in (.5 * k, W - 1.5 * k): orn.dots(c, x_, .4 * k, k, .8 * k, mix(t["dark"], "#FFFFFF", .5), .16 * k, .022 * k)

def band(c, p, doc, logo):
    """ilustrasi penuh, judul di pita bawah (align bebas)"""
    t, W, H, k = c.t, c.W, c.H, c.k; m = .6 * k; al = _al(p, "center"); bh = H * .38
    if p.get("photo"): blocks.photo(c, 0, 0, W, H - bh + .3, {"src": p["photo"]})
    else: scenes.draw(c, 0, 0, W, H - bh + .3, p.get("scene", "coast"), p.get("seed", 4))
    card = c.rect(m, H - bh - .2 * k, W - 2 * m, bh - .1 * k, fill=t["surface"], r=.14 * k); fx.shadow(card, alpha=.22, blur=24, dist=8)
    c.rect(m + .4 * k if al == "l" else W - m - 1.6 * k if al == "r" else W / 2 - .6 * k, H - bh - .2 * k, 1.2 * k, .08 * k, fill=t["accent"])
    c.text(m + .4 * k, H - bh, W - 2 * m - .8 * k, bh * .46, p["title"], 40, t["ink"], True, True, al, "m", min_size=20)
    c.text(m + .4 * k, H - bh * .5, W - 2 * m - .8 * k, bh * .2, p.get("subtitle", ""), 14, t["muted"], align=al, min_size=10)
    c.text(m + .4 * k, H - .72 * k, W - 2 * m - .8 * k, .3 * k, "  ·  ".join(s for s in (doc.get("org"), p.get("meta")) if s), 11, t["accent"], True, align=al)

def mapart(c, p, doc, logo):
    """kontur/denah sebagai latar, judul di kartu tengah atau kanan"""
    t, W, H, k = c.t, c.W, c.H, c.k
    scenes.draw(c, 0, 0, W, H, p.get("scene", "topo"), p.get("seed", 11))
    al = _al(p, "center"); cw, ch = W * .62, H * .6; cx = {"l": .5 * k, "c": (W - cw) / 2, "r": W - cw - .5 * k}[al]; cy = (H - ch) / 2
    card = c.rect(cx, cy, cw, ch, fill=t["surface"], r=.1 * k); fx.shadow(card, alpha=.2, blur=26, dist=8)
    c.rect(cx + .14 * k, cy + .14 * k, cw - .28 * k, ch - .28 * k, fill=None, line=mix(t["surface"], t["accent"], .5), lw=1)
    c.text(cx + .4 * k, cy + .36 * k, cw - .8 * k, .3 * k, doc.get("org", "").upper(), 11, t["accent"], True, False, al, track=2)
    c.text(cx + .4 * k, cy + .8 * k, cw - .8 * k, ch * .46, p["title"], 42, t["ink"], True, True, al, "m", min_size=20, spacing=.95)
    c.text(cx + .4 * k, cy + ch * .7, cw - .8 * k, ch * .14, p.get("subtitle", ""), 14, t["muted"], align=al, min_size=10)
    c.text(cx + .4 * k, cy + ch - .55 * k, cw - .8 * k, .3 * k, p.get("meta", ""), 11, t["ink"], True, align=al)

STYLES = {"center": center, "right": right, "masthead": masthead, "typo": typo, "band": band, "mapart": mapart}
