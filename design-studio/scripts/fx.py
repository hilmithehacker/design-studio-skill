"""Efek pemanis: bayangan, gradien, kaca, mesh, teks gradien, takik. Semua aman dibuka di PowerPoint."""
import io, math, random
from lxml import etree
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from pptx.oxml.ns import qn
from canvas import mix, EMU

def _el(parent, tag, **kw):
    e = etree.SubElement(parent, qn(tag))
    for k, v in kw.items(): e.set(k, str(v))
    return e

def shadow(shape, color="#0B1F3A", alpha=.16, blur=14, dist=5, angle=90):
    """drop shadow lembut (blur/dist dalam pt)"""
    sp = shape._element.spPr
    for old in sp.findall(qn("a:effectLst")): sp.remove(old)
    fx = etree.Element(qn("a:effectLst"))
    ln = sp.find(qn("a:ln"))
    if ln is None: sp.append(fx)
    else: ln.addnext(fx)
    s = _el(fx, "a:outerShdw", blurRad=int(blur * 12700), dist=int(dist * 12700), dir=int(angle * 60000), algn="ctr", rotWithShape=0)
    _el(_el(s, "a:srgbClr", val=color[1:]), "a:alpha", val=int(alpha * 100000))
    return shape

def _gradfill(colors, angle, alphas):
    g = etree.Element(qn("a:gradFill")); g.set("rotWithShape", "1")
    gs = _el(g, "a:gsLst"); n = len(colors)
    for i, col in enumerate(colors):
        st = _el(gs, "a:gs", pos=int(i / max(n - 1, 1) * 100000))
        c = _el(st, "a:srgbClr", val=col[1:])
        a = (alphas or [1] * n)[i]
        if a < 1: _el(c, "a:alpha", val=int(a * 100000))
    _el(g, "a:lin", ang=int(angle * 60000), scaled=0)
    return g

def grad(shape, colors, angle=45, alphas=None):
    shape.fill.solid()                      # posisikan elemen fill dengan urutan benar
    old = shape.fill._xPr.find(qn("a:solidFill"))
    old.addprevious(_gradfill(colors, angle, alphas)); old.getparent().remove(old)
    return shape

def grad_text(textbox, colors, angle=0):
    for p in textbox.text_frame.paragraphs:
        for r in p.runs:
            rpr = r._r.get_or_add_rPr(); old = rpr.find(qn("a:solidFill"))
            if old is not None: old.addprevious(_gradfill(colors, angle, None)); rpr.remove(old)

def outline_text(textbox, color, pt=1.0):
    """huruf berongga (angka tahun raksasa)"""
    for p in textbox.text_frame.paragraphs:
        for r in p.runs:
            rpr = r._r.get_or_add_rPr()
            for tag in ("a:ln", "a:solidFill", "a:noFill"):
                for o in rpr.findall(qn(tag)): rpr.remove(o)
            ln = etree.Element(qn("a:ln")); ln.set("w", str(int(pt * 12700)))
            _el(_el(ln, "a:solidFill"), "a:srgbClr", val=color[1:])
            rpr.insert(0, ln); ln.addnext(etree.Element(qn("a:noFill")))

def mesh(c, x, y, w, h, colors, seed=2, grain=True):
    """latar gradien mesh (gambar): gumpalan warna diburamkan"""
    rng = random.Random(seed); W, H = int(w * 40), int(h * 40)
    im = Image.new("RGB", (W, H), colors[0]); d = ImageDraw.Draw(im)
    for i in range(9):
        r = rng.uniform(.22, .48) * max(W, H); cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=colors[1 + i % (len(colors) - 1)])
    im = im.filter(ImageFilter.GaussianBlur(max(W, H) * .13)).resize((W * 3, H * 3), Image.BICUBIC)
    if grain: im = Image.blend(im, Image.effect_noise(im.size, 18).convert("RGB"), .035)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88); buf.seek(0)
    return c.sh.add_picture(buf, *(int(v * EMU) for v in (x, y, w, h)))

def glass(c, x, y, w, h, tint="#FFFFFF", alpha=.22, r=.16):
    """kartu kaca: isi tembus, tepi terang tipis, bayangan halus"""
    sp = c.rect(x, y, w, h, fill=tint, r=r)
    grad(sp, [tint, tint], 60, [alpha + .12, alpha * .5])
    sp.line.color.rgb = __import__("canvas").rgb(mix(tint, "#FFFFFF", .5)); sp.line.width = 12700
    return shadow(sp, alpha=.18, blur=22, dist=8)

def notched(c, x, y, w, h, fill, nw, nh, corner="tl", r=.18):
    """persegi bulat dengan takik melengkung di satu sudut (tempat judul/logo)"""
    def arc(cx, cy, a0, a1, rr): return [(cx + rr * math.cos(math.radians(a0 + (a1 - a0) * i / 8)), cy + rr * math.sin(math.radians(a0 + (a1 - a0) * i / 8))) for i in range(9)]
    # bentuk dasar takik kiri-atas, lalu dicerminkan
    p = arc(nw + r, r, 180, 270, r) + arc(w - r, r, 270, 360, r) + arc(w - r, h - r, 0, 90, r) + arc(r, h - r, 90, 180, r)
    p += arc(r, nh + r, 180, 270, r) + arc(nw - r, nh - r, 90, 0, r)
    fx, fy = corner[1] == "r", corner[0] == "b"
    return c.poly([(x + (w - px if fx else px), y + (h - py if fy else py)) for px, py in p], fill=fill)

def disc(c, cx, cy, rx, thick, color):
    """cakram 3D (silinder pipih) berkilau"""
    ry = rx * .38
    base = c.oval(cx, cy + thick, rx, fill=mix(color, "#000000", .22), ry=ry); shadow(base, color, .35, 20, 8)
    side = c.rect(cx - rx, cy, 2 * rx, thick, fill=color)
    grad(side, [mix(color, "#000000", .25), mix(color, "#FFFFFF", .25), mix(color, "#000000", .2)], 0)
    top = c.oval(cx, cy, rx, fill=color, ry=ry); grad(top, [mix(color, "#FFFFFF", .55), color], 60)

def orb(c, cx, cy, r, color):
    """bola 3D lembut"""
    s = c.oval(cx, cy, r, fill=color); grad(s, [mix(color, "#FFFFFF", .7), color, mix(color, "#000000", .3)], 55)
    shadow(s, color, .4, 16, 6)
    c.oval(cx - r * .32, cy - r * .38, r * .2, fill="#FFFFFF", alpha=.55, ry=r * .13)

def chip(c, x, y, label, fill, fg, h=.28, icon=None, outline=False, size=9.5):
    """pil kecil ber-label (hiasan antarmuka)"""
    from canvas import measure
    k = c.k; h *= k
    w = measure(label, c.t["body"], size * k, True) + (.28 + (.24 if icon else 0)) * k
    c.rect(x, y, w, h, fill=None if outline else fill, line=fill if outline else None, lw=1, r=h / 2)
    tx = x
    if icon: c.icon(icon, x + .1 * k, y + h * .2, h * .6, fg); tx += .2 * k
    c.text(tx, y, w - (tx - x), h, label, size, fg, True, align="c", valign="m", min_size=8)
    return w

def arrow_button(c, x, y, d, bg, fg):
    c.oval(x + d / 2, y + d / 2, d / 2, fill=bg)
    c.icon("arrow-up-right", x + d * .2, y + d * .2, d * .6, fg, lw=1.6)

def window_dots(c, x, y, color, k):
    """tiga titik + garis tipis, hiasan kepala kartu"""
    for i in range(3): c.oval(x + i * .11 * k, y, .033 * k, line=color, lw=1)
