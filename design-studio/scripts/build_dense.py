"""Deck / poster / laporan padat.  python build_dense.py spec.yaml -o out.pptx [--theme x] [--seed n]
Halaman: cover | divider | toc | closing | bento (default) | poster"""
import argparse, json, sys
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).resolve().parent))
import themes, blocks, ornaments as orn
import fx, covers
import visuals, maps  # mendaftarkan blok tambahan
import templates, gaya, klasik
import diagrams, diagram_metode, storymap, scenes  # blok tambahan
import covers2, akademik
from canvas import Canvas, mix, measure

def logo(c, x, y, color, name):
    k = c.k
    orn.burst(c, x + .17 * k, y + .17 * k, .15 * k, color, 16, .2)
    c.text(x + .42 * k, y, min(4 * k, c.W - x - .45 * k), .34 * k, name, 12, color, True, valign="m")

def visual(c, x, y, w, h, p, seed=4):
    blocks.photo(c, x, y, w, h, {"src": p.get("photo"), "seed": p.get("seed", seed)})

def cover(c, p, doc):
    if p.get("style") in covers2.STYLES: return covers2.STYLES[p["style"]](c, p, doc, logo)
    if p.get("style") in covers.STYLES: return covers.STYLES[p["style"]](c, p, doc, logo)
    t, W, H, k = c.t, c.W, c.H, c.k
    st = p.get("style", "burst"); dark = t["dark"]; on = themes.best_on(dark)
    org = doc.get("org", ""); m = .55 * k; tall = H > W
    title, sub, meta = p["title"], p.get("subtitle", ""), p.get("meta", "")
    pale = mix(dark, t["highlight"], .6)
    z = 1.35 if tall else 1.0  # tipografi cover potret diperbesar
    if st == "burst":  # blok warna + pijar + foto
        sw, sh = (W, H * .62) if tall else (W * .56, H)
        visual(c, 0 if tall else sw, sh if tall else 0, W if tall else W - sw, H - sh if tall else H, p)
        c.gradient(0, 0, sw, sh, mix(dark, t["accent"], .5), dark, 135)
        r = min(sw, sh) * .25
        orn.burst(c, sw - r * 1.15, r * 1.15, r, pale, 40)
        logo(c, m, m, on, org)
        ty = sh * (.44 if tall else .34)
        c.text(m, ty, sw - 2 * m, sh * .33, title, 46 * z, on, True, True, spacing=.95, valign="b", min_size=24)
        c.text(m, ty + sh * .35, sw - 2 * m, sh * .14, sub, 18 * min(z, 1.2), mix(on, dark, .12), min_size=11)
        c.text(m, sh - m - .2 * k, sw - 2 * m, .4 * k, meta, 11, t["highlight"], True)
    elif st == "orbit":  # lingkaran besar menutupi foto
        visual(c, 0, 0, W, H * .86, p)
        c.oval(W * .93, H * .12, min(W, H) * .52, fill=t["accent"])
        c.oval(-W * .08, H * .86, min(W, H) * .42, fill=dark, alpha=.94)
        c.rect(0, H * .86, W, H * .14, fill=t["bg"]); c.rect(0, H - .09 * k, W, .09 * k, fill=t["accent"])
        onA = themes.best_on(t["accent"])
        bw = W * (.62 if tall else .42); bx = W - bw - m
        c.rect(bx - .2 * k, m * 1.5, bw + .2 * k, H * .36, fill=t["accent"], alpha=.93, r=.12 * k)
        c.text(bx, m * 1.7, bw - .2, H * .23, title, 44 * z, onA, True, True, "r", "b", spacing=.95, min_size=22)
        c.text(bx, m * 1.7 + H * .25, bw - .2, H * .08, sub, 14 * min(z, 1.2), onA, align="r", min_size=10)
        logo(c, m, H * .9, dark if themes.ratio(dark, t["bg"]) > 3 else t["ink"], org)
        c.text(W * .5, H * .9, W * .5 - m, .4 * k, meta, 11, t["muted"], True, align="r", valign="m")
    elif st == "cut":  # foto duoton + panel potong + angka tahun
        split = H * .56
        visual(c, 0, 0, W, split, p)
        orn.cut_panel(c, 0, split - .5 * k, W, H - split + .5 * k, dark, .9 * k, "tr")
        c.rect(m, 0, .62 * k, 1.9 * k, fill=t["accent"])
        orn.plus_grid(c, m + .12 * k, .4 * k, themes.best_on(t["accent"]), 3, 7, .19 * k, .04 * k)
        yr = str(p.get("year", ""))
        tw = W - 2 * m - (2.0 * k if yr else 0)
        c.text(m, split - .1 * k, tw, H * .22, title, 46 * z, on, True, True, valign="b", spacing=.95, min_size=22)
        if yr:
            c.line(W - m - 1.7 * k, split + .25 * k, W - m - 2.0 * k, split - .1 * k + H * .21, pale, 1.5)
            c.text(W - m - 1.6 * k, split - .1 * k, 1.6 * k, H * .22, yr[:2] + "\n" + yr[2:], 46 * z, on, True, True, "r", "b", spacing=.95, fit=False)
        c.text(m, split + H * .235, W * .7, .5 * k, sub, 15 * min(z, 1.2), mix(on, dark, .15), track=1.5, min_size=10)
        c.text(m, H - m - .3 * k, W - 2 * m, .34 * k, meta, 10.5, t["highlight"], True)
        orn.plus_grid(c, W - m - .9 * k, H - m - .45 * k, pale)
    elif st == "port":  # foto penuh + kotak judul + pita putih
        band = H * .16
        visual(c, 0, 0, W, H - band, p)
        bw = W * (.82 if tall else .46); bh = H * (.37 if tall else .56)
        c.rect(m, m * 1.3, bw, bh, fill=dark, alpha=.92)
        c.text(m + .3 * k, m * 1.3 + .25 * k, bw - .6 * k, .4 * k, org, 16, on, True)
        c.line(m + .3 * k, m * 1.3 + .8 * k, m + bw - .3 * k, m * 1.3 + .8 * k, pale, 1.25)
        c.text(m + .3 * k, m * 1.3 + .95 * k, bw - .6 * k, bh - 1.65 * k, title, 40 * z, on, True, True, spacing=1, min_size=22)
        c.text(m + .3 * k, m * 1.3 + bh - .6 * k, bw - .6 * k, .5 * k, sub, 14 * min(z, 1.2), mix(on, dark, .15), min_size=10)
        c.rect(0, H - band, W, .07 * k, fill=t["highlight"]); c.rect(0, H - band + .07 * k, W, band, fill=t["bg"])
        logo(c, m, H - band / 2 - .15 * k, t["accent"], org)
        c.text(W * .45, H - band / 2 - .15 * k, W * .55 - m, .36 * k, meta, 11, t["muted"], True, align="r", valign="m")
    else:  # iso: ilustrasi kota + tipografi besar
        c.rect(0, 0, W, H, fill=t["bg"])
        ix, iy, iw, ih = (0, H * .46, W, H * .5) if tall else (W * .46, .3 * k, W * .53, H - .6 * k)
        c.oval(ix + iw / 2, iy + ih * .55, min(iw, ih) * .52, fill=mix(t["bg"], t["accent"], .1))
        orn.rings(c, ix + iw / 2, iy + ih * .55, min(iw, ih) * .53, mix(t["bg"], t["accent"], .25), 2)
        orn.iso_city(c, ix, iy, iw, ih, t["series"][:4], mix(t["bg"], t["accent"], .2), p.get("seed", 8), 6, water="#59A9D6")
        logo(c, m, m, t["accent"], org)
        cw = W - 2 * m if tall else W * .42
        c.text(m, H * .16, cw, H * .27 if tall else H * .42, title, 48 * z, t["ink"], True, True, valign="b", spacing=.95, min_size=24)
        y2 = H * (.445 if tall else .61)
        c.rect(m, y2, 1.0 * k, .09 * k, fill=t["accent"])
        c.text(m, y2 + .22 * k, cw, .8 * k, sub, 16 * min(z, 1.2), t["muted"], min_size=11)
        c.text(m, H - m - .25 * k, cw, .34 * k, meta, 11, t["accent"], True)

def divider(c, p, doc):
    t, W, H, k = c.t, c.W, c.H, c.k
    on = themes.best_on(t["dark"])
    c.gradient(0, 0, W, H, t["dark"], mix(t["dark"], t["accent"], .6), 30)
    orn.arcs(c, W, H, H * .85, [mix(t["dark"], t["accent2"], .75), mix(t["dark"], t["highlight"], .85), mix(t["dark"], on, .16)], 180, 270, .14)
    orn.dots(c, W * .56, .5 * k, W * .36, H * .22, mix(t["dark"], t["highlight"], .7), .2 * k, .035 * k)
    c.text(.7 * k, H * .14, W * .5, H * .3, p.get("number", ""), 150, t["highlight"], True, True, valign="b", min_size=40)
    c.text(.7 * k, H * .48, W * .68, H * .22, p["title"], 44, on, True, True, spacing=.95, min_size=22)
    c.text(.7 * k, H * .73, W * .56, H * .14, p.get("subtitle", ""), 15, mix(on, t["dark"], .15), min_size=10)

def toc(c, p, doc):
    t, W, H, k = c.t, c.W, c.H, c.k
    sw = W * .42; on = themes.best_on(t["dark"])
    visual(c, 0, 0, sw, H * .66, p, 11)
    c.rect(0, H * .66, sw, H * .34, fill=t["dark"])
    orn.burst(c, sw - .9 * k, H - .9 * k, .7 * k, mix(t["dark"], on, .25), 32)
    c.text(.45 * k, H * .71, sw - 2.0 * k, H * .24, p.get("lead", ""), 17, on, True, True, min_size=10)
    x = sw + .5 * k; w = W - x - .55 * k
    c.text(x, .5 * k, w, .8 * k, p.get("title", "Daftar Isi"), 34, t["ink"], True, True)
    it = p["items"]; rh = (H - 1.9 * k) / len(it)
    for i, (name, page, *desc) in enumerate(it):
        y = 1.5 * k + i * rh
        c.line(x, y, x + w, y, mix(t["bg"], t["ink"], .18))
        c.text(x, y + .06, .7 * k, rh - .1, f"{i + 1:02d}", 22, t["accent"], True, True, valign="m", min_size=11)
        c.text(x + .8 * k, y + .06, w - 1.5 * k, (rh - .1) * (.55 if desc else 1), name, 14, t["ink"], True, valign="b" if desc else "m", min_size=9)
        if desc: c.text(x + .8 * k, y + rh * .6, w - 1.5 * k, rh * .38, desc[0], 10, t["muted"], min_size=8)
        c.text(x + w - .6 * k, y + .06, .6 * k, rh - .1, str(page), 14, t["muted"], True, align="r", valign="m", min_size=9)

def closing(c, p, doc):
    t, W, H, k = c.t, c.W, c.H, c.k
    on = themes.best_on(t["dark"]); m = .7 * k
    c.gradient(0, 0, W, H, mix(t["dark"], t["accent"], .55), t["dark"], 120)
    r = min(W, H) * .3
    orn.burst(c, W - r * .9, H * .42, r, mix(t["dark"], t["highlight"], .55), 44)
    orn.waves(c, 0, H * .84, W, H * .1, mix(t["dark"], on, .22), 6, .25)
    logo(c, m, m, on, doc.get("org", ""))
    c.text(m, H * .2, W * .6, H * .3, p["title"], 54, on, True, True, valign="b", spacing=.95, min_size=24)
    c.text(m, H * .53, W * .55, H * .14, p.get("subtitle", ""), 16, mix(on, t["dark"], .12), min_size=10)
    for i, (icn, s) in enumerate(p.get("contacts", [])):
        y = H * .68 + i * .34 * k
        c.icon(icn, m, y + .04 * k, .22 * k, t["highlight"]); c.text(m + .36 * k, y, W * .5, .3 * k, s, 11, on, valign="m")

def place(c, p, area):
    x0, y0, w0, h0 = area; k = c.k
    p = templates.apply(p, c.H > c.W, c.page)
    cols, rows = p.get("grid", [12, 8]); g = p.get("gap", getattr(c, "gap", .12)) * k
    cw, rh = (w0 - g * (cols - 1)) / cols, (h0 - g * (rows - 1)) / rows
    used = {}
    for n, b in enumerate(p["blocks"]):
        cx, cy, bw, bh = b["at"]
        mir = str(p.get("mirror", ""))
        if "x" in mir: cx = cols - cx - bw
        if "y" in mir: cy = rows - cy - bh
        if cx < 0 or cy < 0 or cx + bw > cols or cy + bh > rows: raise SystemExit(f"hal {c.page}: blok {n} ({b['type']}) keluar grid")
        for i in range(cx, cx + bw):
            for j in range(cy, cy + bh):
                if (i, j) in used: raise SystemExit(f"hal {c.page}: blok {n} ({b['type']}) menabrak blok {used[i, j]}")
                used[i, j] = n
        if b["type"] not in blocks.REGISTRY: raise SystemExit(f"tipe blok tidak dikenal: {b['type']}")
        blocks.REGISTRY[b["type"]](c, x0 + cx * (cw + g), y0 + cy * (rh + g), bw * cw + (bw - 1) * g, bh * rh + (bh - 1) * g, b)
    fill = len(used) / (cols * rows)
    if fill < .8: c.warn.append(f"halaman {c.page} baru terisi {fill:.0%} grid")

def bento(c, p, doc):
    t, W, H, k = c.t, c.W, c.H, c.k
    if t.get("look") in ("soft", "glass"):
        sp = c.rect(0, 0, W, H, fill=t["bg"])
        fx.grad(sp, [mix(t["bg"], t["accent"], .05), mix(t["bg"], t.get("grad", [t["accent2"]])[-1], .11)], 35)
    m = .34 * k; head = p.get("head") or c.head
    head = p.get("head") or doc.get("head") or head
    area = akademik.kepala(c, p, doc, m) if head == "akademik" else gaya.header(c, p, doc, head, m)
    if area is None:
        if head == "band":
            hh = 1.18 * k; on = themes.best_on(t["dark"])
            c.gradient(0, 0, W, hh, t["dark"], mix(t["dark"], t["accent"], .7), 0)
            orn.burst(c, W - .75 * k, hh * .5, .48 * k, mix(t["dark"], t["highlight"], .65), 28)
            tx, ink, mut, ty = m, on, mix(on, t["dark"], .15), .14 * k
        else:
            hh = 1.12 * k; ink, mut, ty, tx = t["ink"], t["muted"], .2 * k, m + .16 * k
            c.rect(m, .24 * k, .07 * k, .72 * k, fill=t["accent"])
            orn.chevrons(c, W - m - .55 * k, .3 * k, .2 * k, t["accent"])
        tw = W - tx - m - 1.3 * k
        if p.get("kicker"): c.text(tx, ty, tw, .2 * k, p["kicker"].upper(), 9.5, t["highlight"] if head == "band" else t["accent"], True, track=1.2)
        c.text(tx, ty + .2 * k, tw * .93, .44 * k, p["title"], 24 if W > H else 20, ink, True, True, valign="m", min_size=14)
        if p.get("subtitle"): c.text(tx, ty + .66 * k, tw, .26 * k, p["subtitle"], 11.5, mut, min_size=9)
        area = (m, hh + .08 * k, W - 2 * m, H - hh - .08 * k - .4 * k)
    area = gaya.takeaway(c, p, c.gname, area)
    c.area_x = area[0]; c.hue = c.page
    place(c, p, area)
    m = area[0] if head == "side" else m
    fy = H - .3 * k
    c.text(m, fy, W * .5, .2 * k, p.get("source", ""), 9.5, t["muted"], min_size=9)
    if head != "side-right": c.text(W - m - 3.2 * k, fy, 2.7 * k, .2 * k, doc.get("org", ""), 9.5, t["muted"], True, align="r")
    if head in ("side-right", "akademik"): return  # akademik: nomor sudah di atas
    c.rect(W - m - .36 * k, fy - .03 * k, .36 * k, .24 * k, fill=t["accent"])
    c.text(W - m - .36 * k, fy - .03 * k, .36 * k, .24 * k, str(c.page), 9, themes.best_on(t["accent"]), True, align="c", valign="m")

def poster(c, p, doc):
    t, W, H, k = c.t, c.W, c.H, c.k
    m = .34 * k; hh = 1.75 * k; on = themes.best_on(t["dark"])
    orn.waves(c, -.2, H * .42, W + .4, H * .18, mix(t["bg"], t["accent"], .14), 9, .2, 1)
    c.gradient(0, 0, W, hh, t["dark"], mix(t["dark"], t["accent"], .8), 0)
    orn.burst(c, W - 1.2 * k, hh * .5, .72 * k, mix(t["dark"], t["highlight"], .75), 40)
    orn.dots(c, W * .6, .15 * k, W * .18, .4 * k, mix(t["dark"], on, .4), .14 * k, .025 * k)
    logo(c, m, .2 * k, on, doc.get("org", ""))
    c.text(m, .62 * k, W * .68, .7 * k, p["title"], 38, on, True, True, valign="m", min_size=20)
    c.text(m, 1.34 * k, W * .68, .3 * k, p.get("subtitle", ""), 12.5, t["highlight"], True, min_size=9)
    c.text(W * .7, .6 * k, W * .3 - 2.15 * k, .9 * k, p.get("team", ""), 10, on, align="r", valign="m", min_size=8)
    place(c, p, (m, hh + .18 * k, W - 2 * m, H - hh - .18 * k - .5 * k))
    c.rect(0, H - .36 * k, W, .36 * k, fill=t["dark"])
    c.text(m, H - .36 * k, W - 2 * m, .36 * k, p.get("source", ""), 9, on, valign="m", min_size=7.5)

PAGES = {"cover": cover, "divider": divider, "toc": toc, "closing": closing, "bento": bento, "poster": poster}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("-o", "--out", default="deck.pptx")
    ap.add_argument("--theme"); ap.add_argument("--look", choices=["flat", "soft", "outline", "glass"]); ap.add_argument("--gaya"); ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    raw = Path(a.spec).read_text(encoding="utf-8")
    doc = json.loads(raw) if a.spec.endswith(".json") else yaml.safe_load(raw)
    t = themes.load(a.theme or doc.get("theme", "consult-ink"), doc.get("theme_overrides"))
    if a.gaya: doc["gaya"] = a.gaya
    t["look"] = a.look or doc.get("look") or t.get("look", "flat")
    c = Canvas(t, doc.get("size", "16:9"), a.seed)
    base = Path(a.spec).resolve().parent
    base_theme = dict(t)
    if doc.get("logo") and not Path(doc["logo"]).is_absolute(): doc["logo"] = str(base / doc["logo"])
    for p in doc["pages"]:  # path relatif terhadap berkas spec
        for d in [p, *p.get("blocks", []), *[l for b_ in p.get("blocks", []) for l in b_.get("layers", []) if isinstance(l, dict)]]:
            for key in ("photo", "src", "geojson", "data"):
                if isinstance(d.get(key), str) and not Path(d[key]).is_absolute(): d[key] = str(base / d[key])
        lay = p.get("layout", "bento")
        c.t = dict(themes.load(p["theme"]), look=base_theme["look"]) if p.get("theme") else dict(base_theme)
        if lay == "klasik": klasik.render(c, p, doc); continue
        c.new_page()
        if lay != "cover":
            c.gname, g_ = gaya.pick(doc, p, c.page)
            lk = a.look or p.get("look") or doc.get("look") or (base_theme["look"] if c.gname == "modern" else g_["look"])
            c.t.update(box=g_["box"], look=lk)
            if g_.get("font") and not doc.get("font_tema"): c.t.update(head=g_["font"][0], body=g_["font"][1])
            c.head, c.gap = g_["head"], g_["gap"]
        PAGES[lay](c, p, doc)
        if p.get("notes"): c.slide.notes_slide.notes_text_frame.text = p["notes"]
    c.save(a.out)
    print(f"{a.out}: {c.page} halaman, tema {t['id']}")
    for w in c.warn: print("  CEK:", w)

if __name__ == "__main__": main()
