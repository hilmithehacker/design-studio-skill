"""Deck 16:9 PPTX yang TETAP BISA DIEDIT (teks & chart native) dari spec YAML/JSON.
  python build_deck.py spec.yaml -o deck.pptx [--theme atlas-planner] [--seed 7]
Butuh: pip install python-pptx pyyaml pillow. Skema spec: references/12_spec_builder.md
"""
import argparse, json, math, os, random, re, subprocess, shutil
from functools import lru_cache
from pathlib import Path
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
import themes

W, H, M = 960, 540, 44          # pt
CW = W - 2 * M

def rgb(h): return RGBColor.from_string(h.lstrip("#").upper())

def mix(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join(f"{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02X}" for i in (0,2,4))

def flat(sh):
    """Buang gaya bawaan Office (bayangan/efek tema) agar bentuk benar-benar datar."""
    sh.shadow.inherit = False
    st = sh._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}style")
    if st is not None: sh._element.remove(st)

def balance(s, family, size, bold, width):
    """Sempitkan kotak judul agar baris rata (tanpa satu kata menggantung)."""
    n = lines_needed(s, family, size, bold, width)
    if n < 2: return width
    w = width
    while w > width * .55 and lines_needed(s, family, size, bold, w - 12) == n: w -= 12
    return w

FONT_DIRS = [Path(os.environ.get("LOCALAPPDATA", "~")).expanduser() / "Microsoft/Windows/Fonts",
             Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
             Path("~/Library/Fonts").expanduser(), Path("/Library/Fonts")]
CAN_DETECT = bool(shutil.which("fc-match")) or any(d.is_dir() for d in FONT_DIRS)

@lru_cache(maxsize=None)
def font_file(family, bold=False):
    if shutil.which("fc-match"):
        out = subprocess.run(["fc-match", "-f", "%{family}|%{file}", f"{family}:bold" if bold else family],
                             capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.split("|")
        return out[1] if len(out) == 2 and family.lower() in out[0].lower() else None
    key = re.sub(r"[^a-z0-9]", "", family.lower())          # Windows/macOS: cocokkan nama berkas
    hits = [f for d in FONT_DIRS if d.is_dir() for f in d.glob("*.[to]tf")
            if re.sub(r"[^a-z0-9]", "", f.stem.lower()).startswith(key) and "italic" not in f.stem.lower()]
    hits.sort(key=lambda f: (bold != ("bold" in f.stem.lower()), len(f.stem)))
    return str(hits[0]) if hits else None

def text_width(s, family, size, bold):
    f = font_file(family, bold)
    if f:
        from PIL import ImageFont
        return ImageFont.truetype(f, 200).getlength(s) * size / 200 * (1.04 if bold else 1)
    return len(s) * size * (0.56 if bold else 0.52)

def lines_needed(s, family, size, bold, width):
    n = 0
    for para in str(s).split("\n"):
        cur = ""
        n += 1
        for word in para.split():
            test = (cur + " " + word).strip()
            if cur and text_width(test, family, size, bold) > width * 0.96:
                n += 1; cur = word
            else: cur = test
    return n

def fit(s, family, size, bold, w, h, lead=1.15, floor=10):
    while size > floor and lines_needed(s, family, size, bold, w) * size * lead > h:
        size -= 1
    return size

class Deck:
    def __init__(self, t, meta, seed):
        self.t, self.meta, self.rng = t, meta, random.Random(seed)
        self.p = Presentation(); self.p.slide_width, self.p.slide_height = Pt(W), Pt(H)
        self.no = 0

    # ---- primitif ----
    def new(self, bg=None):
        s = self.p.slides.add_slide(self.p.slide_layouts[6]); self.no += 1
        fill = s.background.fill; fill.solid(); fill.fore_color.rgb = rgb(bg or self.t["bg"])
        return s

    def box(self, s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, radius=None, lw=1):
        sh = s.shapes.add_shape(shape, Pt(x), Pt(y), Pt(w), Pt(h))
        if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
            sh.adjustments[0] = min(0.5, radius / max(1, min(w, h)))
        if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
        else: sh.fill.background()
        if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
        else: sh.line.fill.background()
        flat(sh)
        return sh

    def line(self, s, x1, y1, x2, y2, color, width=1):
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
        c.line.color.rgb = rgb(color); c.line.width = Pt(width); flat(c)

    def text(self, s, x, y, w, h, content, size=14, color=None, head=False, bold=False, italic=False,
             align="left", anchor="top", lead=1.15, autofit=True, floor=9, spacing=None, title=False):
        fam = self.t["head"] if head else self.t["body"]
        content = str(content)
        if autofit: size = fit(content, fam, size, bold, w, h, lead, floor)
        if title and align == "left": w = balance(content, fam, size, bold, w)
        tb = s.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
        if title: tb.name = "Judul"
        tf = tb.text_frame; tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}[anchor]
        for i, para in enumerate(content.split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
            p.line_spacing = lead / 1.15
            r = p.add_run(); r.text = para
            f = r.font; f.name = fam; f.size = Pt(size); f.bold = bold; f.italic = italic
            f.color.rgb = rgb(color or self.t["ink"])
            if spacing is not None: r._r.get_or_add_rPr().set("spc", str(int(spacing * 100)))
        return tb

    # ---- motif: memberi karakter; bentuk berubah sesuai seed ----
    def motif(self, s, x, y, w, h, color, back):
        kind = self.t["motif"]; rng = self.rng
        faint = mix(back, color, 0.30)
        if kind == "contour":
            cx, cy = x + w * .62, y + h * .45
            ph = [rng.uniform(0, 6.28) for _ in range(3)]
            for k in range(1, 10):
                r0 = k * min(w, h) / 17
                pts = []
                for i in range(73):
                    a = i / 72 * 2 * math.pi
                    r = r0 * (1 + .16*math.sin(2*a+ph[0]+k*.21) + .09*math.sin(3*a+ph[1]-k*.17) + .05*math.sin(5*a+ph[2]))
                    pts.append((cx + r*math.cos(a)*1.15, cy + r*math.sin(a)*.85))
                pts = [(min(max(px, x), x+w), min(max(py, y), y+h)) for px, py in pts]
                b = s.shapes.build_freeform(Pt(pts[0][0]), Pt(pts[0][1]), scale=1.0)
                b.add_line_segments([(Pt(px), Pt(py)) for px, py in pts[1:]], close=True)
                sh = b.convert_to_shape(); sh.fill.background(); flat(sh)
                sh.line.color.rgb = rgb(faint); sh.line.width = Pt(1)
        elif kind == "arc":
            d = min(w, h) * .95
            self.box(s, x+w-d, y, d, d, fill=mix(back, color, .22), shape=MSO_SHAPE.OVAL)
            self.box(s, x+w-d*.74, y+d*.26, d*.74, d*.74, fill=mix(back, color, .45), shape=MSO_SHAPE.OVAL)
            self.box(s, x+w-d*1.02+rng.uniform(-10,10), y+h-d*.34, d*.3, d*.3, fill=self.t["highlight"], shape=MSO_SHAPE.OVAL)
        elif kind == "blocks":
            n, m = 4, 4; cw, ch = w/n, h/m
            shapes = [MSO_SHAPE.RECTANGLE, MSO_SHAPE.OVAL, MSO_SHAPE.RIGHT_TRIANGLE]
            cols = [color, self.t["highlight"], self.t["accent2"], mix(back, color, .25)]
            for i in range(n):
                for j in range(m):
                    if rng.random() < .62:
                        self.box(s, x+i*cw, y+j*ch, cw, ch, fill=rng.choice(cols), shape=rng.choice(shapes))
        elif kind == "stripes":
            yy = y
            for i in range(14):
                th = 2 + i * 2.2
                if yy + th > y + h: break
                self.box(s, x + w*.18*rng.random(), yy, w*.82, th, fill=self.t["highlight"] if i == 4 else faint)
                yy += th + 12
        elif kind == "dots":
            for i in range(int(w//18)):
                for j in range(int(h//18)):
                    d = 1.5 + 5 * max(0, 1 - math.hypot(i*18-w*.7, j*18-h*.4)/(w*.7))
                    self.box(s, x+i*18, y+j*18, d, d, fill=faint, shape=MSO_SHAPE.OVAL)
        elif kind == "bar":
            self.box(s, x+w*.08, y+h*.1, w*.84, h*.8, line=color, lw=3)
            self.box(s, x+w*.08-12, y+h*.55, 24, h*.2, fill=self.t["highlight"])
        else:  # rule
            self.line(s, x, y+h*.12, x+w, y+h*.12, color, 2); self.line(s, x, y+h*.88, x+w, y+h*.88, color, .75)

    def header(self, s, d):
        t = self.t
        if d.get("kicker"):
            self.text(s, M, 24, CW, 14, d["kicker"].upper(), 9.5, t["accent"], bold=True, spacing=1.2)
        self.text(s, M, 42, CW, 58, d.get("title", ""), 25, head=True, bold=True, lead=1.08, floor=18, title=True)

    def footer(self, s, d, color=None):
        c = color or self.t["muted"]
        if d.get("source"):
            self.text(s, M, H-30, CW-200, 18, "Source: " + d["source"], 8.5, c, floor=7.5)
        right = "  ·  ".join(x for x in (self.meta.get("footer"), str(self.no)) if x)
        self.text(s, W-M-190, H-30, 190, 18, right, 8.5, c, align="right")

    def takeaway(self, s, x, y, w, h, body, label="Implication"):
        t = self.t
        self.box(s, x, y, w, h, fill=t["surface"])
        self.box(s, x, y, 4, h, fill=t["accent"])
        self.text(s, x+18, y+18, w-34, 16, label.upper(), 9, t["accent"], bold=True, spacing=1)
        self.text(s, x+18, y+42, w-34, h-58, body, 14, head=False, lead=1.25, floor=10)

    # ---- layout ----
    def cover(self, d):
        t = self.t; v = d.get("variant") or self.rng.choice(["split", "bleed", "type"])
        if d.get("image"): v = "photo"
        if v == "split":
            s = self.new(); self.box(s, W*.60, 0, W*.40, H, fill=t["dark"])
            self.motif(s, W*.60, 0, W*.40, H, t["highlight"] if t["motif"] != "arc" else t["accent"], t["dark"])
            tw, ink, sub = W*.60 - M - 40, t["ink"], t["muted"]
        elif v == "bleed":
            s = self.new(t["dark"]); self.motif(s, W*.55, 0, W*.45, H*.72, t["highlight"], t["dark"])
            tw, ink, sub = W*.62, t["on_dark"], mix(t["on_dark"], t["dark"], .25)
        elif v == "photo":
            s = self.new(t["dark"]); self.picture(s, d["image"], W*.52, 0, W*.48, H)
            tw, ink, sub = W*.52 - M - 36, t["on_dark"], mix(t["on_dark"], t["dark"], .25)
        else:
            s = self.new(t["surface"]); self.box(s, M, 40, 64, 7, fill=t["accent"])
            tw, ink, sub = CW*.86, t["ink"], t["muted"]
        if d.get("kicker"):
            self.text(s, M, 64, tw, 16, d["kicker"].upper(), 10, t["highlight"] if v in ("bleed","photo") else t["accent"], bold=True, spacing=1.6)
        size = 64 if v == "type" else 48
        self.text(s, M, 108, tw, 250, d["title"], size, ink, head=True, bold=True, lead=1.04, anchor="bottom", floor=28, title=True)
        if d.get("subtitle"): self.text(s, M, 378, tw*.92, 60, d["subtitle"], 15, sub, lead=1.3)
        if d.get("meta"): self.text(s, M, H-48, tw, 20, d["meta"], 10, sub)

    def picture(self, s, path, x, y, w, h):
        from PIL import Image
        if not Path(path).is_file(): raise SystemExit(f"Gambar tidak ditemukan: {path}")
        iw, ih = Image.open(path).size
        pic = s.shapes.add_picture(path, Pt(x), Pt(y), Pt(w), Pt(h))
        ir, br = iw/ih, w/h
        if ir > br: pic.crop_left = pic.crop_right = (1 - br/ir)/2
        else: pic.crop_top = pic.crop_bottom = (1 - ir/br)/2

    def agenda(self, d):
        s = self.new(); self.header(s, d); items = d["items"]
        step = min(62, 370/len(items))
        for i, it in enumerate(items):
            y = 122 + i*step; on = d.get("active") == i+1
            if on: self.box(s, M, y, CW, step-6, fill=self.t["surface"])
            self.text(s, M+14, y+6, 60, step-12, f"{i+1:02d}", 24, self.t["accent"], head=True, bold=True, anchor="middle")
            self.text(s, M+92, y+6, CW-110, step-12, it, 17, anchor="middle")
        self.footer(s, d)

    def section(self, d):
        t = self.t; s = self.new(t["dark"]); self.motif(s, W*.58, 40, W*.38, H-80, t["highlight"], t["dark"])
        self.text(s, M, 90, 260, 90, d.get("number", ""), 80, t["highlight"], head=True, bold=True)
        self.text(s, M, 190, W*.5, 190, d["title"], 42, t["on_dark"], head=True, bold=True, lead=1.05, floor=24, title=True)
        if d.get("subtitle"): self.text(s, M, 400, W*.45, 60, d["subtitle"], 14, mix(t["on_dark"], t["dark"], .25))

    def statement(self, d):
        t = self.t; s = self.new(t["surface"])
        self.text(s, M, 30, 90, 110, "“", 110, t["accent"], head=True, autofit=False)
        self.text(s, M+60, 120, CW-140, 250, d["quote"], 36, head=True, lead=1.15, anchor="middle", floor=20, title=True)
        if d.get("by"): self.text(s, M+60, 396, CW-140, 22, "— " + d["by"], 13, t["muted"])
        self.footer(s, d)

    def kpi(self, d):
        t = self.t; s = self.new(); self.header(s, d); ks = d["kpis"]
        hero = d.get("hero", 0); gap = 14
        weights = [1.6 if i == hero else 1 for i in range(len(ks))]
        unit = (CW - gap*(len(ks)-1)) / sum(weights); x = M
        for i, k in enumerate(ks):
            w = unit*weights[i]; on = i == hero
            bg = t["accent"] if on else t["surface"]; fg = t["on_accent"] if on else t["ink"]
            sub = t["on_accent"] if on else t["muted"]
            self.box(s, x, 128, w, 230, fill=bg)
            self.text(s, x+18, 150, w-32, 100, k["value"], 64 if on else 44, fg, head=True, bold=True, anchor="bottom", floor=24)
            self.text(s, x+18, 268, w-32, 70, k["label"], 13, sub, lead=1.25)
            x += w + gap
        if d.get("takeaway"):
            self.box(s, M, 390, 4, 70, fill=t["accent"])
            self.text(s, M+18, 394, CW-40, 62, d["takeaway"], 17, head=True, lead=1.25, anchor="middle")
        self.footer(s, d)

    def chart(self, d):
        t = self.t; s = self.new(); self.header(s, d)
        kind = d.get("type", "bar"); cats = d["categories"]; series = d["series"]
        cw = CW - 250 if d.get("takeaway") else CW
        data = CategoryChartData()
        horizontal = kind == "bar"
        data.categories = cats[::-1] if horizontal else cats
        for se in series:
            data.add_series(se["name"], se["values"][::-1] if horizontal else se["values"])
        ct = {"bar": XL_CHART_TYPE.BAR_CLUSTERED, "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
              "line": XL_CHART_TYPE.LINE_MARKERS, "stacked": XL_CHART_TYPE.COLUMN_STACKED_100 if d.get("percent") else XL_CHART_TYPE.COLUMN_STACKED,
              "donut": XL_CHART_TYPE.DOUGHNUT}[kind]
        if d.get("unit"): self.text(s, M, 112, cw, 14, d["unit"], 10, t["muted"])
        g = s.shapes.add_chart(ct, Pt(M), Pt(130), Pt(cw), Pt(352), data); c = g.chart
        c.has_title = False
        c.font.name = t["body"]; c.font.size = Pt(11); c.font.color.rgb = rgb(t["muted"])
        fmt = d.get("format", "#,##0.##;-#,##0.##")
        if fmt == "#,##0.##;-#,##0.##" and all(float(v).is_integer() for se in series for v in se["values"]): fmt = "#,##0"
        elif fmt == "#,##0.##;-#,##0.##": fmt = "#,##0.0"
        palette = [t["accent"], t["accent2"], mix(t["accent2"], t["bg"], .5), t["highlight"], mix(t["accent"], t["bg"], .55)]
        hl = d.get("highlight")
        plot = c.plots[0]
        if kind == "donut":
            plot.has_data_labels = True; dl = plot.data_labels; dl.show_value = True; dl.number_format = fmt; dl.number_format_is_linked = False
            dl.font.color.rgb = rgb("#FFFFFF"); dl.font.bold = True
            for i, _ in enumerate(cats):
                pt = plot.series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(palette[i % len(palette)])
            hole = plot._element.find("{http://schemas.openxmlformats.org/drawingml/2006/chart}holeSize")
            if hole is not None: hole.set("val", "62")
            c.has_legend = True; c.legend.position = XL_LEGEND_POSITION.RIGHT; c.legend.include_in_layout = False
        else:
            va = c.value_axis; va.has_major_gridlines = False; va.visible = kind == "line"
            if kind != "line": va.minimum_scale = min(0, min(v for se in series for v in se["values"]))
            ca = c.category_axis; ca.format.line.color.rgb = rgb(mix(t["muted"], t["bg"], .6))
            ca.tick_labels.font.color.rgb = rgb(t["ink"])
            if kind in ("bar", "column"): plot.gap_width = 55; plot.overlap = -5 if len(series) > 1 else 0
            for i, se in enumerate(plot.series):
                col = palette[i % len(palette)]
                if kind == "line":
                    se.smooth = False; se.format.line.color.rgb = rgb(col); se.format.line.width = Pt(3 if i == 0 else 1.75)
                    se.marker.format.fill.solid(); se.marker.format.fill.fore_color.rgb = rgb(col)
                    se.marker.format.line.color.rgb = rgb(col)
                else:
                    se.format.fill.solid(); se.format.fill.fore_color.rgb = rgb(col); se.invert_if_negative = False
            if hl is not None and len(series) == 1 and kind in ("bar", "column"):
                ordered = cats[::-1] if horizontal else cats
                for i, name in enumerate(ordered):
                    pt = plot.series[0].points[i]; pt.format.fill.solid()
                    pt.format.fill.fore_color.rgb = rgb(t["accent"] if name == hl else mix(t["accent2"], t["bg"], .55))
            if kind != "line" or len(series) == 1:
                plot.has_data_labels = True; dl = plot.data_labels
                dl.number_format = fmt; dl.number_format_is_linked = False; dl.font.size = Pt(11); dl.font.bold = True
                dl.font.color.rgb = rgb("#FFFFFF" if kind == "stacked" else t["ink"])
                if kind in ("bar", "column"): dl.position = XL_LABEL_POSITION.OUTSIDE_END
                elif kind == "line": dl.position = XL_LABEL_POSITION.ABOVE
            c.has_legend = len(series) > 1
            if c.has_legend: c.legend.position = XL_LEGEND_POSITION.TOP; c.legend.include_in_layout = False
        if d.get("takeaway"): self.takeaway(s, W-M-230, 128, 230, 350, d["takeaway"], d.get("takeaway_label", "Implication"))
        self.footer(s, d)

    def waterfall(self, d):
        t = self.t; s = self.new(); self.header(s, d); steps = d["steps"]
        run, bars = 0, []
        for st in steps:
            if st.get("total"):
                run = st.get("value", run); bars.append((0, run, st, "total"))
            else:
                a = run; run += st["value"]; bars.append((a, run, st, "up" if st["value"] >= 0 else "down"))
        top = max(max(a, b) for a, b, *_ in bars); low = min(0, min(min(a, b) for a, b, *_ in bars))
        y0, y1 = 150, 440; sc = (y1 - y0) / (top - low or 1); yy = lambda v: y1 - (v - low)*sc
        cw = CW - 250 if d.get("takeaway") else CW; step = cw / len(bars); bw = step*.66
        if d.get("unit"): self.text(s, M, 112, cw, 14, d["unit"], 10, t["muted"])
        good_up = d.get("good", "up") == "up"
        for i, (a, b, st, kind) in enumerate(bars):
            x = M + i*step + (step-bw)/2
            col = t["dark"] if kind == "total" else ("#047857" if (kind == "up") == good_up else "#B91C1C")
            self.box(s, x, yy(max(a, b)), bw, max(1.5, abs(b-a)*sc), fill=col)
            v = b if kind == "total" else st["value"]
            lab = st.get("display") or (f"{v:,.1f}".rstrip("0").rstrip(".").translate(str.maketrans(",.", ".,")))
            if kind != "total" and v > 0 and not st.get("display"): lab = "+" + lab
            self.text(s, x-8, yy(max(a, b))-18, bw+16, 15, lab, 11, bold=True, align="center")
            self.text(s, M+i*step+3, y1+8, step-6, 34, st["label"], 10, t["muted"], align="center")
            if i < len(bars)-1: self.line(s, x+bw, yy(b), x+step, yy(b), mix(t["muted"], t["bg"], .4), .75)
        if d.get("takeaway"): self.takeaway(s, W-M-230, 128, 230, 350, d["takeaway"])
        self.footer(s, d)

    def table(self, d):
        if any(len(r) != len(d["columns"]) for r in d["rows"]):
            raise SystemExit("Tabel: jumlah sel tiap baris harus sama dengan kolom (kutip teks yang memuat koma)")
        t = self.t; s = self.new(); self.header(s, d); rows = [d["columns"]] + d["rows"]
        nc = len(d["columns"]); widths = d.get("widths") or [1.8] + [1]*(nc-1)
        rh = min(44, 330/len(rows)); g = s.shapes.add_table(len(rows), nc, Pt(M), Pt(124), Pt(CW), Pt(rh*len(rows)))
        tb = g.table; tb.first_row = False; tb.horz_banding = False
        sid = g._element.graphic.graphicData.tbl.find("{http://schemas.openxmlformats.org/drawingml/2006/main}tblPr/{http://schemas.openxmlformats.org/drawingml/2006/main}tableStyleId")
        if sid is not None: sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"   # tanpa garis
        for j, wt in enumerate(widths): tb.columns[j].width = Pt(CW*wt/sum(widths))
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                cell = tb.cell(i, j); cell.fill.solid()
                hi = d.get("highlight_row") == i
                cell.fill.fore_color.rgb = rgb(t["dark"] if i == 0 else mix(t["bg"], t["accent"], .14) if hi else t["surface"] if i % 2 == 0 else t["bg"])
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.margin_left = cell.margin_right = Pt(8); cell.margin_top = cell.margin_bottom = Pt(2)
                tf = cell.text_frame; tf.word_wrap = True; p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
                r = p.add_run(); r.text = str(val); f = r.font
                f.name = t["body"]; f.size = Pt(d.get("size", 12)); f.bold = i == 0 or hi
                f.color.rgb = rgb(t["on_dark"] if i == 0 else t["ink"])
        if d.get("takeaway"):
            y = 124 + rh*len(rows) + 12
            if y < 470: self.text(s, M, y, CW, 490-y, d["takeaway"], 14, t["accent"], head=True, bold=True)
        self.footer(s, d)

    def matrix(self, d):
        t = self.t; s = self.new(); self.header(s, d)
        x, y, w, h = M+34, 122, 560, 340
        fills = [t["surface"], mix(t["bg"], t["accent"], .12), t["surface"], t["surface"]]
        for i, q in enumerate(d["quadrants"]):   # urutan: kiri-atas, kanan-atas, kiri-bawah, kanan-bawah
            qx, qy = x + (i % 2)*w/2, y + (i//2)*h/2
            self.box(s, qx+2, qy+2, w/2-4, h/2-4, fill=fills[i])
            self.text(s, qx+14, qy+12, w/2-28, 34, q, 12, t["muted"], bold=True)
        self.text(s, x, y+h+8, w, 16, d.get("x_axis", "") + "  →", 10, t["muted"], align="center")
        yl = self.text(s, x-34-h/2+10, y+h/2-8, h, 16, d.get("y_axis", "") + "  →", 10, t["muted"], align="center", autofit=False)
        yl.rotation = 270
        for i, p in enumerate(d.get("points", [])):   # x,y dalam 0..1
            px, py = x + p["x"]*w, y + (1-p["y"])*h
            self.box(s, px-11, py-11, 22, 22, fill=t["accent"], shape=MSO_SHAPE.OVAL)
            self.text(s, px-11, py-7, 22, 14, str(i+1), 10, t["on_accent"], bold=True, align="center")
        lx = x + w + 24; step = min(48, 330/max(1, len(d.get("points", []))))
        for i, p in enumerate(d.get("points", [])):
            self.text(s, lx, y+i*step+4, 22, 18, f"{i+1}.", 12, t["accent"], bold=True)
            self.text(s, lx+24, y+i*step+4, W-M-lx-24, step-6, p["label"], 12)
        self.footer(s, d)

    def columns(self, d):
        t = self.t; s = self.new(); self.header(s, d); cols = d["columns"]; gap = 20
        w = (CW - gap*(len(cols)-1))/len(cols)
        for i, c in enumerate(cols):
            x = M + i*(w+gap)
            self.box(s, x, 124, w, 4, fill=t["accent"] if i == d.get("highlight", 0) else mix(t["accent2"], t["bg"], .5))
            self.text(s, x, 142, w, 40, f"{i+1:02d}", 28, t["accent"], head=True, bold=True)
            self.text(s, x, 190, w, 52, c["heading"], 16, head=True, bold=True, lead=1.1)
            body = "\n".join(c["body"]) if isinstance(c["body"], list) else c["body"]
            self.text(s, x, 250, w, 130, body, 12, t["muted"], lead=1.35)
            if c.get("metric"):
                self.box(s, x, 392, w, 78, fill=t["surface"])
                self.text(s, x+12, 398, w-24, 40, c["metric"], 26, head=True, bold=True, floor=16)
                self.text(s, x+12, 440, w-24, 26, c.get("metric_label", ""), 10, t["muted"])
        self.footer(s, d)

    def process(self, d):
        t = self.t; s = self.new(); self.header(s, d); steps = d["steps"]; n = len(steps); w = CW/n
        for i, st in enumerate(steps):
            x = M + i*w
            fill = mix(t["bg"], t["accent"], .25 + .75*(i+1)/n)
            self.box(s, x, 140, w-4, 62, fill=fill, shape=MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON)
            self.text(s, x+22, 150, w-44, 42, st["name"], 13, themes.best_on(fill), bold=True, align="center", anchor="middle")
            self.text(s, x+6, 222, w-18, 190, st.get("detail", ""), 12, t["ink"], lead=1.35)
            if st.get("output"):
                self.text(s, x+6, 424, w-18, 14, "OUTPUT", 9, t["accent"], bold=True, spacing=1)
                self.text(s, x+6, 442, w-18, 36, st["output"], 11, t["muted"])
        self.footer(s, d)

    def timeline(self, d):
        t = self.t; s = self.new(); self.header(s, d); periods = d["periods"]; tracks = d["tracks"]
        lw = 190; pw = (CW-lw)/len(periods); rh = min(62, 310/len(tracks))
        for j, p in enumerate(periods):
            self.box(s, M+lw+j*pw+2, 122, pw-4, 26, fill=t["dark"])
            self.text(s, M+lw+j*pw+2, 128, pw-4, 16, p, 11, t["on_dark"], bold=True, align="center")
        for i, tr in enumerate(tracks):
            y = 156 + i*rh
            if i % 2 == 0: self.box(s, M, y, CW, rh-4, fill=t["surface"])
            self.text(s, M+10, y+4, lw-18, rh-12, tr["name"], 12, bold=True, anchor="middle")
            for b in tr["bars"]:   # start/end: indeks periode mulai 1, inklusif
                bx = M+lw+(b["start"]-1)*pw+4; bw = (b["end"]-b["start"]+1)*pw-8
                fill = t["accent"] if b.get("key") else mix(t["accent2"], t["bg"], .6)
                self.box(s, bx, y+8, bw, rh-20, fill=fill)
                self.text(s, bx+8, y+9, bw-14, rh-22, b["label"], 10.5, themes.best_on(fill), anchor="middle", floor=8)
        self.footer(s, d)

    def image(self, d):
        t = self.t; s = self.new(); side = d.get("side", "right")
        ix, tx = (W*.48, M) if side == "right" else (0, W*.52+28)
        self.picture(s, d["image"], ix, 0, W*.52, H)
        tw = W*.48 - M - 28
        if d.get("kicker"): self.text(s, tx, 56, tw, 16, d["kicker"].upper(), 9.5, t["accent"], bold=True, spacing=1.2)
        self.text(s, tx, 86, tw, 140, d["title"], 28, head=True, bold=True, lead=1.08, floor=18, title=True)
        self.text(s, tx, 244, tw, 220, d.get("body", ""), 14, t["muted"], lead=1.4)
        if d.get("source"): self.text(s, tx, H-30, tw, 16, "Source: " + d["source"], 8.5, t["muted"])

    def closing(self, d):
        t = self.t; s = self.new(t["dark"]); self.motif(s, W*.62, 0, W*.38, H, t["highlight"], t["dark"])
        self.text(s, M, 70, W*.55, 130, d["title"], 40, t["on_dark"], head=True, bold=True, lead=1.05, floor=24, title=True)
        for i, a in enumerate(d.get("actions", [])[:4]):
            y = 224 + i*58
            self.text(s, M, y, 40, 30, f"{i+1}", 24, t["highlight"], head=True, bold=True)
            self.text(s, M+44, y+4, W*.52, 46, a, 15, t["on_dark"], lead=1.2)
        if d.get("meta"): self.text(s, M, H-48, W*.55, 20, d["meta"], 10, mix(t["on_dark"], t["dark"], .25))

LAYOUTS = ["cover", "agenda", "section", "statement", "kpi", "chart", "waterfall", "table",
           "matrix", "columns", "process", "timeline", "image", "closing"]

def load_spec(path):
    raw = Path(path).read_text(encoding="utf-8")
    if str(path).endswith(".json"): return json.loads(raw)
    import yaml
    return yaml.safe_load(raw)

def build(spec, out, theme=None, seed=None):
    t = themes.load(theme or spec.get("theme", "cobalt-civic"), spec.get("theme_overrides"))
    meta = spec.get("meta", {})
    deck = Deck(t, meta, seed if seed is not None else meta.get("seed", meta.get("footer", "1")))
    for i, d in enumerate(spec["slides"], 1):
        if d.get("layout") not in LAYOUTS:
            raise SystemExit(f"Slide {i}: layout '{d.get('layout')}' tidak dikenal. Pilihan: {', '.join(LAYOUTS)}")
        try: getattr(deck, d["layout"])(d)
        except KeyError as e: raise SystemExit(f"Slide {i} ({d['layout']}): field wajib {e} belum diisi")
        if d.get("notes"):
            deck.p.slides[i-1].notes_slide.notes_text_frame.text = d["notes"]
    deck.p.save(out)
    missing = [f for f in {t["head"], t["body"]} if CAN_DETECT and not font_file(f)]
    print(f"OK {out}: {deck.no} slide, tema {t['id']}")
    if missing: print(f"WARNING fonts not installed (get them from fonts.google.com): {', '.join(missing)}")

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("spec"); a.add_argument("-o", "--out", default="deck.pptx")
    a.add_argument("--theme"); a.add_argument("--seed"); x = a.parse_args()
    build(load_spec(x.spec), x.out, x.theme, x.seed)
