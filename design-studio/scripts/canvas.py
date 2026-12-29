"""Primitif gambar di atas python-pptx: semua hasil berupa bentuk native yang bisa diedit."""
import io, json, math, subprocess, random
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageFont, ImageOps
from lxml import etree
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ICONS = json.loads((Path(__file__).resolve().parent.parent / "assets" / "icons.json").read_text(encoding="utf-8"))
EMU = 914400
SIZES = {"16:9": (13.333, 7.5, 1.0), "A4": (8.27, 11.69, .95), "A4L": (11.69, 8.27, .9),
         "A3": (11.69, 16.54, 1.0), "A3L": (16.54, 11.69, 1.0), "A2": (16.54, 23.39, 1.35), "A1": (23.39, 33.11, 1.85), "4:5": (10, 12.5, 1.05)}

def rgb(h): return RGBColor.from_string(h.lstrip("#").upper())
def mix(a, b, t):
    """t=0 -> a, t=1 -> b"""
    x, y = [[int(c.lstrip("#")[i:i+2], 16) for i in (0, 2, 4)] for c in (a, b)]
    return "#%02X%02X%02X" % tuple(round(p + (q - p) * t) for p, q in zip(x, y))

@lru_cache(None)
def font_file(family, bold):
    try:
        out = subprocess.run(["fc-match", "-f", "%{family}|%{file}", f"{family}:{'bold' if bold else 'regular'}"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        fam, path = out.split("|")
        if family.lower() in fam.lower(): return path
    except Exception: pass
    key = family.replace(" ", "").lower()
    for d in (Path.home()/"AppData/Local/Microsoft/Windows/Fonts", Path("C:/Windows/Fonts"), Path("/Library/Fonts"), Path.home()/"Library/Fonts", Path.home()/"fonts"):
        if d.exists():
            for f in d.rglob("*.[ot]tf"):
                if f.stem.replace(" ", "").lower().startswith(key): return str(f)
    return None

@lru_cache(None)
def _font(family, size, bold):
    p = font_file(family, bold)
    if not p: return None
    f = ImageFont.truetype(p, size * 10)
    if bold:
        try: f.set_variation_by_name("Bold")
        except Exception: pass
    return f

def measure(s, family, size, bold):
    """lebar teks dalam inci (perkiraan bila font tak ada)"""
    f = _font(family, int(round(size)), bold)
    if f is None: return len(s) * size * (.58 if bold else .53) / 72
    return f.getlength(s) / 10 * (size / int(round(size))) / 72

def wrap(text, family, size, bold, width):
    lines = []
    for para in str(text).split("\n"):
        cur = ""
        for word in para.split():
            t = (cur + " " + word).strip()
            if cur and measure(t, family, size, bold) > width: lines.append(cur); cur = word
            else: cur = t
        lines.append(cur)
    return lines

class Canvas:
    def __init__(self, theme, size="16:9", seed=7):
        self.t = theme
        self.W, self.H, self.k = SIZES[size]
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Emu(int(self.W * EMU)), Emu(int(self.H * EMU))
        self.rng = random.Random(seed); self.warn = []; self.page = 0
        self.head, self.gap, self.gname, self.area_x, self.hue = "clean", .12, "modern", 0, 0

    def new_page(self, bg=None):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(bg or self.t["bg"])
        self.slide, self.sh = s, s.shapes; self.page += 1

    def group(self):
        """with c.group(): semua bentuk masuk satu grup (mudah dipindah di PowerPoint)"""
        cv = self
        class G:
            def __enter__(s): s.prev = cv.sh; cv.sh = cv.sh.add_group_shape().shapes
            def __exit__(s, *a): cv.sh = s.prev
        return G()

    # ---------- bentuk ----------
    def _style(self, sp, fill, line, lw, alpha):
        st = sp._element.find(qn("p:style"))
        if st is not None: sp._element.remove(st)
        if fill: 
            sp.fill.solid(); sp.fill.fore_color.rgb = rgb(fill)
            if alpha is not None:
                c = sp.fill._xPr.find(qn("a:solidFill"))[0]
                etree.SubElement(c, qn("a:alpha")).set("val", str(int(alpha * 100000)))
        else: sp.fill.background()
        if line: sp.line.color.rgb = rgb(line); sp.line.width = Pt(lw)
        else: sp.line.fill.background()
        return sp

    def rect(self, x, y, w, h, fill=None, line=None, lw=.75, r=0, alpha=None, shape=None):
        kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE)
        sp = self.sh.add_shape(kind, *(int(v * EMU) for v in (x, y, max(w, .001), max(h, .001))))
        if r and not shape: sp.adjustments[0] = min(.5, r / max(min(w, h), .001))
        return self._style(sp, fill, line, lw, alpha)

    def oval(self, cx, cy, rx, fill=None, line=None, lw=.75, alpha=None, ry=None):
        ry = ry or rx
        return self.rect(cx - rx, cy - ry, 2 * rx, 2 * ry, fill, line, lw, alpha=alpha, shape=MSO_SHAPE.OVAL)

    def poly(self, pts, fill=None, line=None, lw=.75, closed=True, alpha=None):
        e = [(int(x * EMU), int(y * EMU)) for x, y in pts]
        b = self.sh.build_freeform(e[0][0], e[0][1], scale=1.0)
        b.add_line_segments(e[1:], close=closed)
        return self._style(b.convert_to_shape(), fill, line, lw, alpha)

    def line(self, x1, y1, x2, y2, color, lw=.75, dash=False):
        sp = self.poly([(x1, y1), (x2, y2)], line=color, lw=lw, closed=False)
        if dash:
            from pptx.enum.dml import MSO_LINE
            sp.line.dash_style = MSO_LINE.DASH
        return sp

    def sector(self, cx, cy, r0, r1, a0, a1, fill, alpha=None):
        """derajat, 0 = kanan, searah jarum jam"""
        n = max(3, int(abs(a1 - a0) / 4))
        angs = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        pts = [(cx + r1 * math.cos(a), cy + r1 * math.sin(a)) for a in angs]
        pts += [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)) for a in reversed(angs)] if r0 else [(cx, cy)]
        return self.poly(pts, fill=fill, alpha=alpha)

    def gradient(self, x, y, w, h, c1, c2, angle=90, a1=1.0, a2=1.0):
        sp = self.rect(x, y, w, h, fill=c1)
        sp.fill.gradient(); sp.fill.gradient_angle = angle
        for stop, c, a, p in zip(sp.fill.gradient_stops, (c1, c2), (a1, a2), (0, 1)):
            stop.position = p; stop.color.rgb = rgb(c)
            el = stop._gs[0]
            for old in el.findall(qn("a:alpha")): el.remove(old)
            etree.SubElement(el, qn("a:alpha")).set("val", str(int(a * 100000)))
        return sp

    def icon(self, name, x, y, s, color, lw=None):
        polys = ICONS.get(name)
        if not polys:
            self.warn.append(f"icon '{name}' not found (page {self.page})"); polys = ICONS["circle-check"]
        lw = lw or max(.75, s * 72 / 14)
        with self.group():
            for p in polys:
                self.poly([(x + px / 24 * s, y + py / 24 * s) for px, py in p], line=color, lw=lw, closed=False)

    def badge(self, name, x, y, d, bg, fg, square=False):
        if square: self.rect(x, y, d, d, fill=bg, r=d * .22)
        else: self.oval(x + d / 2, y + d / 2, d / 2, fill=bg)
        self.icon(name, x + d * .22, y + d * .22, d * .56, fg)

    # ---------- teks ----------
    def text(self, x, y, w, h, s, size=12, color=None, bold=False, head=False, align="l", valign="t",
             min_size=None, spacing=1.05, track=0, fit=True):
        """ukuran dalam pt basis 16:9; diskalakan k lalu dikecilkan sampai muat"""
        s = str(s); fam = self.t["head" if head else "body"]
        size *= self.k; lo = (min_size or (8.5 if size / self.k < 14 else size / self.k * .6)) * self.k
        lo = max(lo, 9.0); size = max(size, lo)
        while fit:
            lines = wrap(s, fam, size, bold, w * .97 - .02)
            widest = max(measure(l, fam, size, bold) + track * len(l) / 72 for l in lines)
            if len(lines) * size * spacing * 1.2 / 72 <= h + .03 and widest <= w: break
            if size <= lo:
                self.warn.append(f"text does not fit (page {self.page}): {s[:50]!r}"); break
            size = max(lo, size - .5)
        tb = self.sh.add_textbox(*(int(v * EMU) for v in (x, y, w, h)))
        tf = tb.text_frame; tf.word_wrap = True; tf.auto_size = None
        for a in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, a, 0)
        tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[valign]
        for i, para in enumerate(s.split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
            p.line_spacing = spacing
            r = p.add_run(); r.text = para; f = r.font
            f.name, f.size, f.bold = fam, Pt(round(size * 2) / 2), bold
            f.color.rgb = rgb(color or self.t["ink"])
            if track: r._r.get_or_add_rPr().set("spc", str(int(track * 100)))
        return size / self.k

    def image(self, src, x, y, w, h, tone=None, mask=None):
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        im = ImageOps.fit(im, (int(w * 180), int(h * 180)))
        if tone:  # duotone: gelap = warna tema, terang = putih
            im = ImageOps.colorize(ImageOps.autocontrast(im.convert("L")), black=tone, white="#FFFFFF")
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=88); buf.seek(0)
        pic = self.sh.add_picture(buf, *(int(v * EMU) for v in (x, y, w, h)))
        if mask:
            geom = pic._element.spPr.find(qn("a:prstGeom")); geom.set("prst", mask)
        return pic

    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True); self.prs.save(path)
