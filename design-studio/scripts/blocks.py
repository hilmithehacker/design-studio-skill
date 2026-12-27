"""Komponen padat. Setiap fungsi: f(c, x, y, w, h, b) -> menggambar di dalam kotak."""
import json, math
from pathlib import Path
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.util import Pt, Emu
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from canvas import rgb, mix, EMU, measure
import ornaments as orn
import fx

def col(c, i): s = c.t["series"]; return s[i % len(s)]
def on(c, bg):
    from themes import best_on
    return best_on(bg)

def panel(c, x, y, w, h, b):
    """latar panel + kepala; kembalikan area isi, warna teks, warna redup"""
    k = c.k; st = b.get("style", "card")
    fills = {"card": c.t["surface"], "dark": c.t["dark"], "accent": c.t["accent"], "tint": mix(c.t["bg"], c.t["accent"], .1),
             "outline": c.t["bg"], "plain": None}
    fill = fills[st]; r = .09 * k if c.t.get("radius", True) else 0
    look = c.t.get("look", "flat")
    mode = c.t.get("box", "card")
    if mode != "card" and st in ("card", "tint", "outline") and b.get("box") is not True or b.get("box") is False:
        return open_panel(c, x, y, w, h, b, mode)
    if look == "soft" and st == "card": fill = c.t["bg"]; r = .16 * k
    if fill:
        line = mix(c.t["bg"], c.t["ink"], .14) if st == "outline" else None
        if look == "outline" and st == "card": fill, line = c.t["bg"], mix(c.t["bg"], c.t["accent"], .35)
        sp = c.rect(x, y, w, h, fill=fill, r=r, line=line)
        if st in ("accent", "dark") and c.t.get("grad") and look != "flat": fx.grad(sp, [fill, mix(fill, c.t["grad"][-1], .55)], 50)
        if look == "soft": fx.shadow(sp, c.t["dark"] if fx else "#000000", .10, 18, 5)
        if look == "glass" and st == "card": fx.grad(sp, [mix(fill, "#FFFFFF", .75), fill], 60); sp.line.color.rgb = rgb("#FFFFFF"); fx.shadow(sp, c.t["accent"], .16, 20, 6)
    ink = on(c, fill) if st in ("dark", "accent") else c.t["ink"]
    mut = mix(ink, fill, .22) if st in ("dark", "accent") else c.t["muted"]
    if b.get("arrow"): fx.arrow_button(c, x + w - .4 * k, y + .1 * k, .3 * k, ink if st in ("dark", "accent") else c.t["accent"], fill if st in ("dark", "accent") else "#FFFFFF")
    if b.get("dots"): fx.window_dots(c, x + w - .5 * k, y + .18 * k, mut, k)
    if b.get("deco"): deco(c, x, y, w, h, b["deco"], mix(fill or c.t["bg"], ink, .16))
    pad = .14 * k if st != "plain" else 0
    x, y, w, h = x + pad, y + pad, w - 2 * pad, h - 2 * pad
    if b.get("title"):
        tx = x
        if b.get("icon") and b["type"] != "kpi":
            c.badge(b["icon"], x, y, .34 * k, c.t["accent"] if st not in ("accent", "dark") else ink,
                    "#FFFFFF" if st not in ("accent", "dark") else fill, square=True); tx += .44 * k
        c.text(tx, y + .02 * k, w - (tx - x), .34 * k, b["title"], 13, ink, True, True, valign="m", min_size=9.5)
        y += .44 * k; h -= .44 * k
    return x, y, w, h, ink, mut

def open_panel(c, x, y, w, h, b, mode):
    """panel tanpa kartu: garis, batang, kolom, blok warna"""
    k = c.k; ink, mut, acc = c.t["ink"], c.t["muted"], c.t["accent"]; pad = 0; r = 0
    if mode == "blok":
        i = c.hue; c.hue += 1
        c.rect(x, y, w, h, fill=mix(c.t["bg"], col(c, i), .11)); pad = .14 * k
    elif mode == "tint": c.rect(x, y, w, h, fill=mix(c.t["bg"], acc, .07)); pad = .14 * k
    elif mode == "line": c.rect(x, y, w, h, fill=None, line=mix(c.t["bg"], ink, .45), lw=.75); pad = .13 * k
    elif mode == "column" and x > c.area_x + .2: c.line(x - .17 * k, y + .02, x - .17 * k, y + h - .02, mix(c.t["bg"], ink, .25), .75)
    x, y, w, h = x + pad, y + pad, w - 2 * pad, h - 2 * pad
    if b.get("title"):
        if mode == "none": c.line(x, y, x + w, y, mix(c.t["bg"], ink, .55), 1); y += .09 * k; h -= .09 * k
        if mode == "bar": c.line(x, y, x + w, y, mix(c.t["bg"], ink, .55), 1); y += .09 * k; h -= .09 * k
        c.text(x, y, w, .3 * k, b["title"], 14 if mode == "column" else 12.5, acc if mode == "column" else ink, mode != "column", True, valign="m", min_size=9.5)
        y += .4 * k; h -= .4 * k
    return x, y, w, h, ink, mut

def deco(c, x, y, w, h, kind, color):
    s = min(w, h)
    if kind == "burst": orn.burst(c, x + w - s * .24, y + s * .24, s * .2, color, 24)
    elif kind == "rings": orn.rings(c, x + w - s * .22, y + s * .22, s * .19, color, 4)
    elif kind == "dots": orn.dots(c, x + w - s * .55, y + .12, s * .45, s * .3, color, .1 * c.k, .022 * c.k)
    elif kind == "waves": orn.waves(c, x + .05, y + h * .72, w - .1, h * .18, color, 4)
    elif kind == "stripes": orn.stripes(c, x + w - s * .65, y + .08, s * .55, .12 * c.k, color)
    elif kind == "arc": c.sector(x + w, y + h, s * .28, s * .46, 180, 270, color)

# ---------- angka ----------
def spark(c, x, y, w, h, v, color):
    lo, hi = min(v), max(v); rng = (hi - lo) or 1
    pts = [(x + w * i / (len(v) - 1), y + h - h * (n - lo) / rng) for i, n in enumerate(v)]
    c.poly(pts + [(x + w, y + h + .04), (x, y + h + .04)], fill=color, alpha=.16)
    c.poly(pts, line=color, lw=1.6, closed=False); c.oval(*pts[-1], .04 * c.k, fill=color)

def kpi(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, {**b, "title": None}); k = c.k
    acc = ink if b.get("style") in ("dark", "accent") else c.t["accent"]
    lw = w
    if b.get("icon"):
        d = min(.42 * k, h * .34); c.badge(b["icon"], x + w - d, y, d, acc, on(c, acc)); lw = w - d - .08
    c.text(x, y, lw, min(.4 * k, h * .3), b.get("label", b.get("title", "")), 11, mut, True, min_size=8.5)
    vh = h * (.44 if (b.get("spark") or b.get("delta")) else .62)
    c.text(x, y + h * .28, w * .9, vh, b["value"], min(40, vh / k * 56), acc if b.get("style") != "card2" else ink, True, True, valign="m", min_size=18)
    if b.get("delta"):
        d = str(b["delta"]); ch = min(.27 * k, h * .22); cw = min(w * (.55 if b.get("spark") else 1), measure(d, c.t["body"], 9.5 * k, True) + .22 * k)
        good = b.get("good", True); chip = "#1E7F4F" if good else "#B42318"
        c.rect(x, y + h - ch, cw, ch, fill=chip, r=ch / 2)
        c.text(x, y + h - ch, cw, ch, d, 9.5, "#FFFFFF", True, align="c", valign="m", min_size=8)
    if b.get("spark"): spark(c, x + w * .6, y + h * .74, w * .38, h * .22, b["spark"], acc)

def stats(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b)
    it = b["items"]; vert = b.get("vertical", h > w or w / len(it) < 1.6 * c.k)
    for i, (v, lab, *ic) in enumerate(it):
        cw, ch = (w, h / len(it)) if vert else (w / len(it), h)
        cx, cy = x + (0 if vert else i * cw), y + (i * ch if vert else 0)
        if i: c.line(*((cx, cy, cx + cw, cy) if vert else (cx, cy + .05, cx, cy + ch - .05)), mix(mut, ink if b.get("style") in ("dark", "accent") else c.t["bg"], .6))
        off = 0
        if ic:
            d = min(.36 * c.k, ch * .5, cw * .25); c.icon(ic[0], cx + .1, cy + (ch - d) / 2, d, ink if b.get("style") in ("dark", "accent") else c.t["accent"]); off = d + .12
        c.text(cx + .08 + off, cy, cw - .12 - off, ch * .58, v, min(24, ch / c.k * 34), ink, True, True, valign="b", min_size=12)
        c.text(cx + .08 + off, cy + ch * .6, cw - .12 - off, ch * .4, lab, 9.5, mut, min_size=8)

# ---------- chart ----------
def chart(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    kind = b.get("kind", "bar"); cats = b["categories"]
    series = b.get("series") or [{"name": b.get("name", "Nilai"), "values": b["values"]}]
    foot = b.get("insight")
    if foot: h -= .42 * k; c.text(x, y + h + .04, w, .38 * k, foot, 10, ink, True, min_size=8.5)
    data = CategoryChartData(); data.categories = cats
    for s in series: data.add_series(s["name"], s["values"])
    T = {"bar": XL_CHART_TYPE.COLUMN_CLUSTERED, "barh": XL_CHART_TYPE.BAR_CLUSTERED, "stacked": XL_CHART_TYPE.COLUMN_STACKED,
         "stacked100": XL_CHART_TYPE.BAR_STACKED_100, "line": XL_CHART_TYPE.LINE_MARKERS, "area": XL_CHART_TYPE.AREA_STACKED, "donut": XL_CHART_TYPE.DOUGHNUT}[kind]
    cw = w * .52 if kind == "donut" else w
    ch = c.sh.add_chart(T, *(int(v * EMU) for v in (x, y, cw, h)), data).chart
    dark = b.get("style") in ("dark", "accent")
    pal = [ink, mix(ink, c.t["accent"], .35), mix(ink, c.t["accent"], .6)] if dark else c.t["series"]
    ch.font.size = Pt(9 * k); ch.font.name = c.t["body"]; ch.font.color.rgb = rgb(mut)
    ch.has_title = False
    plot = ch.plots[0]
    if kind == "donut":
        ch.has_legend = False
        hole = plot._element.find("{http://schemas.openxmlformats.org/drawingml/2006/chart}holeSize")
        if hole is None:
            from lxml import etree
            hole = etree.SubElement(plot._element, "{http://schemas.openxmlformats.org/drawingml/2006/chart}holeSize")
        hole.set("val", "66")
        vals = series[0]["values"]; tot = sum(vals)
        for i, p in enumerate(plot.series[0].points):
            p.format.fill.solid(); p.format.fill.fore_color.rgb = rgb(pal[i % len(pal)])
        if b.get("center"): hw = min(cw, h) * .5; c.text(x + (cw - hw) / 2, y + h * .34, hw, h * .32, b["center"], 16, ink, True, True, "c", "m", min_size=7.5)
        lh = min(.34 * k, h / len(cats))
        for i, (cat, v) in enumerate(zip(cats, vals)):
            ly = y + (h - lh * len(cats)) / 2 + i * lh
            c.rect(x + cw + .06, ly + lh * .3, .13 * k, .13 * k, fill=pal[i % len(pal)], r=.03)
            c.text(x + cw + .27 * k, ly, w - cw - .85 * k, lh, cat, 9.5, ink, valign="m", min_size=8)
            c.text(x + w - .55 * k, ly, .55 * k, lh, f"{v / tot * 100:.0f}%", 10, ink, True, align="r", valign="m", min_size=8)
        return
    multi = len(series) > 1
    ch.has_legend = multi
    if multi: ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False
    for i, s in enumerate(plot.series):
        color = pal[i % len(pal)]
        if kind == "line":
            s.format.line.color.rgb = rgb(color); s.format.line.width = Pt(2.25 * k); s.smooth = False
            s.marker.format.fill.solid(); s.marker.format.fill.fore_color.rgb = rgb(color); s.marker.format.line.color.rgb = rgb(color)
        else:
            s.format.fill.solid(); s.format.fill.fore_color.rgb = rgb(color)
            if not multi and b.get("highlight") is not None:
                for j, v in enumerate(series[0]["values"]):
                    p = s.points[j]; p.format.fill.solid()
                    p.format.fill.fore_color.rgb = rgb(color if j == b["highlight"] % len(cats) else mix(mut, c.t["bg"] if not dark else c.t["dark"], .55))
    if kind in ("bar", "barh"): plot.gap_width = 45
    if kind in ("stacked", "stacked100"): plot.gap_width = 45; plot.overlap = 100
    va, ca = ch.value_axis, ch.category_axis
    va.has_major_gridlines = False; va.visible = False
    if kind in ("bar", "barh", "stacked"): va.minimum_scale = min(0, min(min(s["values"]) for s in series))
    ca.format.line.color.rgb = rgb(mix(mut, c.t["surface"], .5)); ca.tick_labels.font.size = Pt(9 * k)
    if kind in ("barh", "stacked100"): ca.reverse_order = True
    if kind == "line" and multi:
        for i, (s, src) in enumerate(zip(plot.series, series)):
            dl = s.points[len(cats) - 1].data_label
            dl.has_text_frame = True; dl.text_frame.text = str(src["values"][-1])
            dl.position = XL_LABEL_POSITION.ABOVE if src["values"][-1] == max(q["values"][-1] for q in series) else XL_LABEL_POSITION.BELOW
            f = dl.text_frame.paragraphs[0].runs[0].font; f.size, f.bold = Pt(10 * k), True; f.color.rgb = rgb(pal[i % len(pal)])
    elif b.get("labels", True) and len(cats) * len(series) <= 24:
        plot.has_data_labels = True; dl = plot.data_labels
        dl.number_format = b.get("fmt", "General"); dl.number_format_is_linked = False
        dl.font.size = Pt(9 * k); dl.font.bold = True
        inside = kind.startswith("stacked")
        dl.font.color.rgb = rgb("#FFFFFF" if inside else ink)
        dl.position = XL_LABEL_POSITION.CENTER if inside else XL_LABEL_POSITION.ABOVE if kind == "line" else XL_LABEL_POSITION.OUTSIDE_END

def gauge(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    items = b.get("items") or [[b["value"], b.get("label", "")]]
    cw = w / len(items)
    for i, (v, lab) in enumerate(items):
        r = min(cw * .44, (h - .34 * k) * .92)
        cx, cy = x + cw * i + cw / 2, y + r + max(0, (h - r - .34 * k) / 2)
        c.sector(cx, cy, r * .68, r, 180, 360, mix(c.t["surface"], ink, .13))
        c.sector(cx, cy, r * .68, r, 180, 180 + 180 * min(v, 100) / 100, col(c, i) if b.get("style") not in ("dark", "accent") else ink)
        c.text(cx - r * .62, cy - r * .42, r * 1.24, r * .42, f"{v}%".replace(".", ","), r / k * 24, ink, True, True, "c", "b", min_size=10)
        c.text(cx - cw / 2 + .04, cy + .04, cw - .08, .3 * k, lab, 9.5, mut, align="c", min_size=8)

def progress(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    it = b["items"]; rh = h / len(it); mx = b.get("max", 100)
    for i, (lab, v, *ic) in enumerate(it):
        ry = y + i * rh; off = 0
        if ic: d = min(.32 * k, rh * .7); c.badge(ic[0], x, ry + (rh - d) / 2, d, col(c, i), "#FFFFFF", True); off = d + .1
        bw = w - off
        c.text(x + off, ry + rh * .08, bw - .7 * k, rh * .5, lab, 10, ink, True, valign="b", min_size=8)
        c.text(x + w - .7 * k, ry + rh * .08, .7 * k, rh * .5, b.get("fmt", "{}%").format(v).replace(".", ","), 11, ink, True, True, "r", "b", min_size=8)
        th = min(.1 * k, rh * .18)
        c.rect(x + off, ry + rh * .66, bw, th, fill=mix(c.t["surface"], ink, .12), r=th / 2)
        c.rect(x + off, ry + rh * .66, bw * min(v / mx, 1), th, fill=col(c, i) if b.get("multi", True) else c.t["accent"], r=th / 2)

# ---------- teks terstruktur ----------
def items(c, x, y, w, h, b):
    """daftar bernomor / berikon; kolom otomatis. item = [judul, isi, ikon?]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    it = b["items"]; nc = b.get("cols", 1); nr = math.ceil(len(it) / nc); g = .1 * k
    cw, rh = (w - g * (nc - 1)) / nc, (h - g * (nr - 1)) / nr
    boxed = b.get("boxed", False)
    for i, (head, body, *ic) in enumerate(it):
        cx, cy = x + (i % nc) * (cw + g), y + (i // nc) * (rh + g)
        pad = 0; tcol, bcol = ink, mut
        if boxed:
            fill = col(c, i) if boxed == "color" else mix(c.t["bg"], c.t["accent"], .09)
            orn.cut_panel(c, cx, cy, cw, rh, fill, .18 * k) ; pad = .1 * k
            if boxed == "color": tcol = bcol = on(c, fill)
        d = min(.36 * k, rh - 2 * pad)
        if boxed and ic and rh > 1.15 * k:
            W_ = min(rh * .55, cw * .4); fillbg = col(c, i) if boxed == "color" else mix(c.t["bg"], c.t["accent"], .09)
            c.icon(ic[0], cx + cw - W_ - .1, cy + rh - W_ - .1, W_, mix(fillbg, "#FFFFFF" if boxed == "color" else col(c, i), .28), lw=3 * k)
        mark = col(c, i) if boxed != "color" else tcol
        if ic: c.badge(ic[0], cx + pad, cy + pad, d, mark, on(c, mark), square=True)
        else:
            c.rect(cx + pad, cy + pad, d, d, fill=mark, r=d * .22)
            c.text(cx + pad, cy + pad, d, d, f"{i + 1:02d}", 10, on(c, mark), True, align="c", valign="m", min_size=8)
        tx = cx + pad + d + .1 * k; tw = cw - (tx - cx) - pad
        hh = min(.42 * k, rh * .45) if body else rh - 2 * pad
        c.text(tx, cy + pad, tw, hh, head, 11.5, tcol, True, valign="t" if body else "m", min_size=8.5)
        if body:
            hl = len(__import__("canvas").wrap(head, c.t["body"], 11.5 * k, True, tw * .97))
            used = min(hh, hl * .2 * k)
            c.text(tx, cy + pad + used + .02, tw, rh - used - 2 * pad - .02, body, 9.5, bcol, min_size=8)

def text(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b)
    if b.get("lead"):
        lh = h * b.get("lead_ratio", .4)
        c.text(x, y, w, lh, b["lead"], 19, ink if b.get("style") in ("dark", "accent") else c.t["accent"], True, True, min_size=12); y += lh + .06; h -= lh + .06
    if b.get("body"): c.text(x, y, w, h, b["body"], b.get("size", 10.5), mut, spacing=1.15, min_size=8.5)

def quote(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    acc = ink if b.get("style") in ("dark", "accent") else c.t["accent"]
    c.text(x, y - .1 * k, .7 * k, .7 * k, "“", 60, acc, True, True, fit=False)
    c.text(x + .6 * k, y, w - .6 * k, h - .3 * k, b["text"], 17, ink, False, True, valign="m", min_size=10)
    c.text(x + .6 * k, y + h - .26 * k, w - .6 * k, .26 * k, b.get("by", ""), 9.5, mut, True, min_size=8)

def people(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b)
    n = len(b["items"]); cw = w / n
    for i, p in enumerate(b["items"]):
        name, role, *src = p; d = min(cw * .72, h * .56); px = x + i * cw + (cw - d) / 2
        c.oval(px + d / 2, y + d / 2, d / 2 + .04, line=col(c, i), lw=2)
        if src and Path(src[0]).exists(): c.image(src[0], px, y, d, d, mask="ellipse")
        else:
            c.oval(px + d / 2, y + d / 2, d / 2, fill=mix(c.t["bg"], col(c, i), .25))
            c.icon("user", px + d * .24, y + d * .2, d * .52, col(c, i))
        c.text(x + i * cw, y + d + .08, cw, (h - d - .08) * .5, name, 10, ink, True, align="c", min_size=8)
        c.text(x + i * cw, y + d + .08 + (h - d - .08) * .5, cw, (h - d - .08) * .5, role, 9, mut, align="c", min_size=8.5)

def tags(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    cx, cy, th = x, y, .3 * k
    for i, t in enumerate(b["items"]):
        tw = min(w, measure(t, c.t["body"], 10 * k, True) + .26 * k)
        if cx + tw > x + w: cx, cy = x, cy + th + .08 * k
        if cy + th > y + h: c.warn.append(f"tag terpotong (hal {c.page})"); break
        c.rect(cx, cy, tw, th, fill=col(c, i), r=th / 2); c.text(cx, cy, tw, th, t, 10, on(c, col(c, i)), True, align="c", valign="m", min_size=8)
        cx += tw + .08 * k

# ---------- tabel & matriks ----------
def table(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    rows = b["rows"]; nr, nc = len(rows), len(rows[0])
    if any(len(r) != nc for r in rows): raise SystemExit("tabel: jumlah kolom tiap baris harus sama")
    widths = b.get("widths", [1.8] + [1] * (nc - 1)); tot = sum(widths); rh = h / nr
    size = min(10.5, max(8, rh / k * 26))
    for i, row in enumerate(rows):
        cx = x; ry = y + i * rh
        if i == 0: c.rect(x, ry, w, rh, fill=c.t["dark"], r=.05 * k)
        elif i % 2 == 0: c.rect(x, ry, w, rh, fill=mix(c.t["surface"], c.t["ink"], .04))
        for j, cell in enumerate(row):
            cw = w * widths[j] / tot; s = str(cell)
            al = "l" if j == 0 else "c"
            fg = on(c, c.t["dark"]) if i == 0 else ink
            if i and s.startswith("ball:"):
                v = int(s[5:]); d = min(rh, cw) * .6; mx, my = cx + cw / 2, ry + rh / 2
                c.oval(mx, my, d / 2, line=c.t["accent"], lw=1.25)
                if v: c.sector(mx, my, 0, d / 2 * .82, -90, -90 + 90 * v, c.t["accent"]) if v < 4 else c.oval(mx, my, d / 2 * .82, fill=c.t["accent"])
            elif i and s.split(":")[0] in ("tinggi", "sedang", "rendah"):
                lv, _, lab = s.partition(":"); fill = {"tinggi": "#B42318", "sedang": "#E8A317", "rendah": "#2E7D4F"}[lv]
                ph = min(rh * .72, .3 * k); pw = cw * .84
                c.rect(cx + (cw - pw) / 2, ry + (rh - ph) / 2, pw, ph, fill=fill, r=ph / 2)
                c.text(cx + (cw - pw) / 2, ry + (rh - ph) / 2, pw, ph, lab or lv.title(), 9, "#1A1200" if lv == "sedang" else "#FFFFFF", True, align="c", valign="m", min_size=7.5)
            else:
                c.text(cx + .07, ry, cw - .12, rh, s, size, fg, i == 0 or j == 0, align=al, valign="m", min_size=7.5)
            cx += cw

def heat(c, x, y, w, h, b):
    """matriks risiko n×n; points=[[kemungkinan, dampak, label]] 1..n"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    n = b.get("n", 4); gx = x + .26 * k; gw, gh = w - .26 * k, h - .26 * k
    cw, ch = gw / n, gh / n
    for i in range(n):
        for j in range(n):
            s = (i + j) / (2 * n - 2)
            fill = "#8CC48E" if s < .34 else "#F4D35E" if s < .6 else "#EF8E8E" if s < .8 else "#D64550"
            c.rect(gx + i * cw + .015, y + (n - 1 - j) * ch + .015, cw - .03, ch - .03, fill=fill, r=.04)
    seen = {}
    for idx, (p, d, *lab) in enumerate(b["points"]):
        o = seen.get((p, d), 0); seen[(p, d)] = o + 1
        dd = min(cw, ch) * .46; px = gx + (d - 1) * cw + cw / 2 - dd / 2 + o * dd * .7; py = y + (n - p) * ch + ch / 2 - dd / 2
        c.rect(px, py, dd, dd, fill=c.t["dark"], r=dd * .2)
        c.text(px, py, dd, dd, str(idx + 1), 10, on(c, c.t["dark"]), True, align="c", valign="m", min_size=7.5)
    c.text(gx, y + gh + .05, gw, .2 * k, b.get("x", "Dampak →"), 9, mut, True, align="c")
    tb_w = gh
    c.text(x, y, .2 * k, gh, "↑", 11, mut, True, align="c", valign="m")

def matrix(c, x, y, w, h, b):
    """2×2; quads=[TL,TR,BL,BR] label, points=[[x0..1,y0..1,nama]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    gw, gh = w, h - .24 * k; hi = b.get("focus", 1)
    for i, lab in enumerate(b["quads"]):
        qx, qy = x + (i % 2) * gw / 2, y + (i // 2) * gh / 2
        fill = mix(c.t["bg"], c.t["accent"], .2 if i == hi else .06)
        c.rect(qx + .02, qy + .02, gw / 2 - .04, gh / 2 - .04, fill=fill, r=.06)
        c.text(qx + .08, qy + .06, gw / 2 - .16, .24 * k, lab, 9.5, c.t["ink"], True, align="l" if i % 2 == 0 else "r", min_size=8)
    for i, (px, py, name) in enumerate(b.get("points", [])):
        mx, my = x + px * gw, y + (1 - py) * gh
        c.oval(mx, my, .09 * k, fill=col(c, i), line="#FFFFFF", lw=1.25)
        c.text(mx + .12 * k, my - .1 * k, min(1.5 * k, x + gw - mx - .12 * k), .22 * k, name, 9, c.t["ink"], True, valign="m", min_size=7.5)
    c.text(x, y + gh + .04, w, .2 * k, f"{b.get('x', 'Kemudahan')} →   ·   ↑ {b.get('y', 'Dampak')}", 9, mut, align="c")

# ---------- alur ----------
def chevron_flow(c, x, y, w, h, b):
    """fase: [judul, waktu, [butir]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    ph = b["phases"]; n = len(ph); cw = w / n; hh = min(.55 * k, h * .35); tip = .18 * k
    for i, (name, when, bullets) in enumerate(ph):
        px = x + i * cw; fill = mix(c.t["accent"], c.t["dark"], i / max(n - 1, 1))
        pts = [(px, y), (px + cw - tip, y), (px + cw, y + hh / 2), (px + cw - tip, y + hh), (px, y + hh)]
        if i: pts.append((px + tip, y + hh / 2))
        c.poly(pts, fill=fill)
        c.text(px + tip, y, cw - 2 * tip, hh, name, 11, on(c, fill), True, align="c", valign="m", min_size=8)
        c.text(px + .04, y + hh + .08, cw - .12, .24 * k, when, 10, c.t["accent"] if b.get("style") not in ("dark", "accent") else ink, True, min_size=8)
        if h - hh - .4 * k > .25:
            c.text(px + .04, y + hh + .38 * k, cw - .14, h - hh - .4 * k, "\n".join("• " + s for s in bullets), 11, ink, spacing=1.1, min_size=7.5)

def timeline(c, x, y, w, h, b):
    """tonggak [tahun, judul, isi] di atas kurva tumbuh"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    it = b["items"]; n = len(it); cw = w / n
    pts = [(x + cw * (i + .15), y + h - .15 * k - (h * .42) * ((i / max(n - 1, 1)) ** 1.6)) for i in range(n)]
    curve = [(x, pts[0][1] + .05)] + pts + [(x + w, pts[-1][1] - .12)]
    c.poly(curve + [(x + w, y + h), (x, y + h)], fill=c.t["accent"], alpha=.1)
    c.poly(curve, line=c.t["accent"], lw=2.5, closed=False)
    for i, ((px, py), (yr, title, *body)) in enumerate(zip(pts, it)):
        top = y
        c.line(px, top + .05, px, py, mix(c.t["accent"], c.t["bg"], .45), 1, True)
        c.oval(px, py, .085 * k, fill=c.t["bg"], line=c.t["accent"], lw=2.5)
        avail = py - top - .12
        c.text(px + .08, top, cw - .16, .3 * k, yr, 16, c.t["accent"], True, True, min_size=10)
        c.text(px + .08, top + .32 * k, cw - .16, min(.42 * k, avail - .3 * k), title, 10, ink, True, min_size=8)
        if body and avail > .95 * k: c.text(px + .08, top + .76 * k, cw - .16, avail - .76 * k, body[0], 11, mut, min_size=8.5)

def gantt(c, x, y, w, h, b):
    """rows=[nama, mulai, selesai, status?]; periods = label kolom"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    per = b["periods"]; rows = b["rows"]; lw = w * .28; pw = (w - lw) / len(per); hh = .28 * k; rh = (h - hh) / len(rows)
    for i, p in enumerate(per):
        c.text(x + lw + i * pw, y, pw, hh, p, 9, mut, True, align="c", valign="m", min_size=7.5)
        c.line(x + lw + i * pw, y + hh, x + lw + i * pw, y + h, mix(c.t["surface"], ink, .12))
    for i, (name, a, z, *st) in enumerate(rows):
        ry = y + hh + i * rh
        c.line(x, ry, x + w, ry, mix(c.t["surface"], ink, .12))
        c.text(x, ry, lw - .08, rh, name, 9.5, ink, True, valign="m", min_size=7.5)
        bh = min(rh * .46, .18 * k)
        c.rect(x + lw + (a - 1) * pw + .03, ry + (rh - bh) / 2, (z - a + 1) * pw - .06, bh, fill=col(c, i), r=bh / 2)
    if b.get("now"):
        nx = x + lw + (b["now"] - 1) * pw + pw / 2
        c.line(nx, y + hh, nx, y + h, "#D92D20", 1.75, True)

def cycle(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    it = b["items"]; n = len(it); cx, cy = x + w / 2, y + h / 2; R = min(w * .3, h * .38)
    for i in range(n):
        a0 = -90 + i * 360 / n
        c.sector(cx, cy, R * .66, R, a0 + 3, a0 + 360 / n - 3, col(c, i))
        am = math.radians(a0 + 180 / n)
        d = min(.34 * k, R * .3); mx, my = cx + R * .83 * math.cos(am), cy + R * .83 * math.sin(am)
        ic = it[i][1] if len(it[i]) > 1 else None
        if ic: c.icon(ic, mx - d / 2, my - d / 2, d, on(c, col(c, i)))
        right = math.cos(am) >= 0; lw_ = max(.6, w / 2 - R - .12)
        lx = cx + R + .1 if right else cx - R - .1 - lw_
        c.text(lx, cy + R * .95 * math.sin(am) - .24 * k, lw_, .48 * k, it[i][0], 10, ink, True, align="l" if right else "r", valign="m", min_size=7.5)
    c.text(cx - R * .55, cy - R * .4, R * 1.1, R * .8, b.get("center", ""), 14, ink, True, True, "c", "m", min_size=8)

def funnel(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    it = b["items"]; n = len(it); rh = h / n; fw = w * .55
    for i, (lab, val) in enumerate(it):
        a, z = fw * (1 - i * .6 / n), fw * (1 - (i + 1) * .6 / n); ry = y + i * rh; cx = x + fw / 2
        c.poly([(cx - a / 2, ry + .02), (cx + a / 2, ry + .02), (cx + z / 2, ry + rh - .02), (cx - z / 2, ry + rh - .02)], fill=col(c, i))
        c.text(cx - z / 2, ry, z, rh, val, 13, on(c, col(c, i)), True, True, "c", "m", min_size=8)
        c.line(cx + z / 2, ry + rh / 2, x + fw + .08, ry + rh / 2, mix(mut, c.t["surface"], .5), .75, True)
        c.text(x + fw + .14, ry, w - fw - .14, rh, lab, 10, ink, True, valign="m", min_size=8)

def house(c, x, y, w, h, b):
    """rumah visi: vision, mission, pillars=[judul, isi, ikon], base"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    rh = h * .2
    roof = c.t["dark"] if __import__("themes").ratio(c.t["dark"], c.t["surface"]) > 2 else mix(c.t["dark"], c.t["accent"], .55)
    c.poly([(x, y + rh), (x + w / 2, y), (x + w, y + rh)], fill=roof)
    c.text(x + w * .25, y + rh * .34, w * .5, rh * .64, b["vision"], 13, on(c, roof), True, True, "c", "m", min_size=8.5)
    mh = h * .12; c.rect(x, y + rh + .04, w, mh, fill=c.t["accent"])
    c.text(x + .1, y + rh + .04, w - .2, mh, b["mission"], 11, on(c, c.t["accent"]), True, align="c", valign="m", min_size=8)
    bh = h * .13; py = y + rh + mh + .1; ph = h - rh - mh - bh - .18
    n = len(b["pillars"]); g = .07 * k; pw = (w - g * (n - 1)) / n
    for i, (t, body, *ic) in enumerate(b["pillars"]):
        px = x + i * (pw + g)
        c.rect(px, py, pw, ph, fill=mix(c.t["bg"], col(c, i), .13))
        d = min(.38 * k, ph * .3)
        if ic: c.icon(ic[0], px + .08, py + .14 * k, d, col(c, i))
        c.text(px + .08, py + .18 * k + d, pw - .14, .4 * k, t, 10.5, c.t["ink"], True, min_size=8)
        c.text(px + .08, py + .62 * k + d, pw - .14, min(.8 * k, ph - .66 * k - d), body, 10, c.t["muted"], min_size=7.5)
        big = min(pw * .7, ph - 1.55 * k - d)
        if ic and big > .4 * k: c.icon(ic[0], px + (pw - big) / 2, py + ph - big - .1, big, mix(c.t["bg"], col(c, i), .34), lw=3.5 * k)
    c.rect(x, y + h - bh, w, bh, fill=mix(c.t["bg"], c.t["ink"], .1))
    c.text(x + .1, y + h - bh, w - .2, bh, b["base"], 10, c.t["ink"], True, align="c", valign="m", min_size=8)

def tree(c, x, y, w, h, b):
    """pohon pendorong: root, branches=[[nama,[daun...]]]"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    br = b["branches"]; leaves = sum(len(l) for _, l in br); lh = h / leaves
    c1, c2, c3 = w * .2, w * .25, w * .4; gap = (w - c1 - c2 - c3) / 2
    def box(bx, by, bw, bh, s, fill, fg): c.rect(bx, by, bw, bh, fill=fill, r=.05); c.text(bx + .06, by, bw - .12, bh, s, 9.5, fg, True, align="c", valign="m", min_size=7.5)
    ry = y; mids = []
    for i, (name, lv) in enumerate(br):
        hh = lh * len(lv); mid = ry + hh / 2; mids.append(mid)
        for j, leaf in enumerate(lv):
            ly = ry + j * lh + lh / 2; bx = x + c1 + c2 + 2 * gap
            c.poly([(bx - gap, mid), (bx - gap / 2, mid), (bx - gap / 2, ly), (bx, ly)], line=mix(mut, c.t["surface"], .4), closed=False)
            box(bx, ly - lh * .42, w - (bx - x), lh * .84, leaf, mix(c.t["bg"], col(c, i), .14), c.t["ink"])
        box(x + c1 + gap, mid - min(.5 * k, hh * .7) / 2, c2, min(.5 * k, hh * .7), name, col(c, i), on(c, col(c, i)))
        ry += hh
    ym = y + h / 2
    for m in mids: c.poly([(x + c1, ym), (x + c1 + gap / 2, ym), (x + c1 + gap / 2, m), (x + c1 + gap, m)], line=mix(mut, c.t["surface"], .4), lw=1.25, closed=False)
    box(x, ym - .4 * k, c1, .8 * k, b["root"], c.t["dark"], on(c, c.t["dark"]))

# ---------- visual ----------
def iso(c, x, y, w, h, b):
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b)
    water = "#59A9D6" if b.get("water") else None
    orn.iso_city(c, x, y, w, h, b.get("colors") or c.t["series"][:4], mix(c.t["bg"], c.t["accent"], .16), b.get("seed", 3), b.get("n", 5), water=water)

def photo(c, x, y, w, h, b):
    src = b.get("src")
    if src and Path(src).exists():
        c.image(src, x, y, w, h, tone=c.t["dark"] if b.get("tone") else None)
    elif b.get("scene"):
        import scenes; scenes.draw(c, x, y, w, h, b["scene"], b.get("seed", 3))
    else:
        c.warn.append(f"foto belum diisi, dipakai ilustrasi (hal {c.page})")
        c.gradient(x, y, w, h, mix(c.t["bg"], c.t["accent"], .12), mix(c.t["bg"], c.t["accent"], .45))
        orn.iso_city(c, x, y, w, h, c.t["series"][:4], mix(c.t["bg"], c.t["accent"], .2), b.get("seed", 5), 5)
    if b.get("caption"):
        k = c.k; c.rect(x, y + h - .46 * k, w, .46 * k, fill=c.t["dark"], alpha=.86)
        c.text(x + .12, y + h - .46 * k, w - .24, .46 * k, b["caption"], 10, on(c, c.t["dark"]), True, valign="m", min_size=8)

# ---------- peta ----------
def choropleth(c, x, y, w, h, b):
    """GeoJSON (Polygon/MultiPolygon) + kolom nilai; legenda, skala, utara, callout"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b); k = c.k
    gj = b.get("data") or json.loads(Path(b["geojson"]).read_text(encoding="utf-8"))
    field, name = b.get("value", "value"), b.get("name", "name")
    feats = []
    for f in gj["features"]:
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        feats.append((f["properties"], [p[0] for p in polys]))
    pts = [p for _, ps in feats for r in ps for p in r]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    geo = max(map(abs, xs)) <= 180 and max(map(abs, ys)) <= 90
    fx = math.cos(math.radians(sum(ys) / len(ys))) if geo else 1
    vals = [float(p[field]) for p, _ in feats]; lo, hi = min(vals), max(vals)
    ncls = b.get("classes", 5); step = (hi - lo) / ncls or 1
    base = b.get("color", c.t["accent"])
    ramp = [mix(mix("#FFFFFF", base, .16), mix(base, "#000000", .3), i / max(ncls - 1, 1)) for i in range(ncls)]
    call = b.get("callouts", []); side = w * .2 if call else 0
    leg = 1.25 * k
    side = max(side, 1.15 * k) if call else 0
    ax, aw = x + side, w - side - max(side, leg)
    s = min(aw / ((max(xs) - min(xs)) * fx), h * .96 / (max(ys) - min(ys)))
    ox = ax + (aw - (max(xs) - min(xs)) * fx * s) / 2; oy = y + (h - (max(ys) - min(ys)) * s) / 2
    P = lambda p: (ox + (p[0] - min(xs)) * fx * s, oy + (max(ys) - p[1]) * s)
    cent = {}
    with c.group():
        for prop, rings in feats:
            cls = min(int((float(prop[field]) - lo) / step), ncls - 1)
            for r in rings:
                step_ = max(1, len(r) // 160)
                c.poly([P(p) for p in r[::step_]], fill=ramp[cls], line="#FFFFFF", lw=1)
            big = max(rings, key=len); cent[prop[name]] = (sum(P(p)[0] for p in big) / len(big), sum(P(p)[1] for p in big) / len(big))
    val = {p[name]: p[field] for p, _ in feats}
    fmt = lambda v: f"{v:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if b.get("labels", True):
        for nm, (mx, my) in cent.items():
            if nm not in [q[0] for q in call]:
                cl = min(int((float(val[nm]) - lo) / step), ncls - 1)
                c.text(mx - .45 * k, my - .1 * k, .9 * k, .2 * k, nm, 9.5, "#FFFFFF" if cl >= ncls / 2 else "#10161F", True, align="c", valign="m", fit=False)
    # callout
    byx = sorted(call, key=lambda q: cent[q[0]][0]); half = (len(byx) + 1) // 2
    L, R = byx[:half], byx[half:]
    for group, left in ((L, True), (R, False)):
        group.sort(key=lambda q: cent[q[0]][1])
        bh = min(.78 * k, h * .72 / max(len(group), 1) - .08); bw = max(side - .12, 1.0)
        for i, (nm, note) in enumerate(group):
            bx = x if left else x + w - bw; by = y + i * (bh + .1)
            mx, my = cent[nm]; ex = bx + bw if left else bx
            c.poly([(ex, by + bh / 2), (ex + (.12 if left else -.12), by + bh / 2), (mx, my)], line=c.t["dark"], lw=.9, closed=False)
            c.oval(mx, my, .05 * k, fill=c.t["dark"], line="#FFFFFF", lw=1)
            c.rect(bx, by, bw, bh, fill=c.t["bg"], line=base, lw=1, r=.07)
            c.text(bx + .07, by + .03, bw - .12, bh * .32, nm, 9, c.t["ink"], True, min_size=7.5)
            c.text(bx + .07, by + bh * .34, bw - .12, bh * .36, fmt(float(val[nm])) + " " + b.get("unit", ""), 13, base, True, True, min_size=8)
            c.text(bx + .07, by + bh * .7, bw - .12, bh * .28, note, 9, c.t["muted"], min_size=8.5)
    # legenda
    lx = x + w - leg + .1; ly = y + h - (ncls * .2 + .3) * k
    c.text(lx, ly - .12 * k, leg - .1, .36 * k, b.get("legend", field), 9.5, ink, True, valign="b", min_size=9)
    for i in range(ncls):
        yy = ly + (.28 + i * .2) * k
        c.rect(lx, yy, .24 * k, .15 * k, fill=ramp[i])
        c.text(lx + .32 * k, yy - .02, leg - .4 * k, .18 * k, f"{fmt(lo + i * step)} – {fmt(lo + (i + 1) * step)}", 8, ink, min_size=7)
    nx, ny = x + side + .1, y + h - .55 * k
    c.poly([(nx + .09 * k, ny), (nx + .18 * k, ny + .28 * k), (nx + .09 * k, ny + .2 * k), (nx, ny + .28 * k)], fill=ink)
    c.text(nx - .05, ny + .3 * k, .28 * k, .2 * k, "U", 9, ink, True, align="c", fit=False)
    if geo:
        km_in = 111.32 / s; nice = [1, 2, 5, 10, 20, 25, 50, 100, 200]
        L_km = max([n for n in nice if n / km_in <= aw * .28] or [1]); ln = L_km / km_in
        sx, sy = nx + .42 * k, y + h - .12 * k
        c.rect(sx, sy, ln / 2, .05 * k, fill=ink); c.rect(sx + ln / 2, sy, ln / 2, .05 * k, fill=c.t["bg"], line=ink)
        c.text(sx, sy - .2 * k, ln + .3, .18 * k, f"0 – {L_km} km", 9, ink, fit=False)

REGISTRY = {"kpi": kpi, "stats": stats, "chart": chart, "gauge": gauge, "progress": progress, "items": items, "text": text,
            "quote": quote, "people": people, "tags": tags, "table": table, "heat": heat, "matrix": matrix, "chevrons": chevron_flow,
            "timeline": timeline, "gantt": gantt, "cycle": cycle, "funnel": funnel, "house": house, "tree": tree, "iso": iso,
            "photo": photo, "map": choropleth}
