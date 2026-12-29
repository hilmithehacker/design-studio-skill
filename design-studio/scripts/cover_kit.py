"""Composable covers with photos: scrims, type, shadows, frames. Not a template:
start from a layout, then change the photo, crop, colours, sizes or add parts.

    from cover_kit import *
    c = Cover(Palette("#1F3A5F", "#1F6F6B", "#5C6570", "#D9A441"), "16:9")
    c.photo("photo.jpg", focus=(.5, .4)); c.scrim("left")
    c.kicker(96, 200, "Annual report"); c.title(96, 240, 760, "Streets that stay dry")
    save_covers([c], "out/")

Sizes: "16:9" (1600x900), "a4" (1240x1754), "4:5" (1080x1350), "1:1", "9:16", or (w, h).
See references/29_visual_kit.md.
"""
import base64, io, pathlib
from PIL import Image, ImageOps
from consult_kit import Palette, FONT, INK, WHITE, MUTE
from viz import mix, box, text, svg, path, icon
from web_render import render, halaman

SIZES = {"16:9": (1600, 900), "a4": (1240, 1754), "4:5": (1080, 1350), "1:1": (1080, 1080), "9:16": (1080, 1920)}

def rgba(c, a): return f"rgba({int(c[1:3], 16)},{int(c[3:5], 16)},{int(c[5:], 16)},{a})"

def data_uri(file, duotone=None, max_side=2000):
    im = ImageOps.exif_transpose(Image.open(file)).convert("RGB"); im.thumbnail((max_side, max_side))
    if duotone: im = ImageOps.colorize(ImageOps.autocontrast(im.convert("L"), 1), black=duotone[0], white=duotone[1])
    b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

class Cover:
    def __init__(s, pal, size="16:9", bg="#ffffff"):
        s.p = pal; s.w, s.h = SIZES[size] if isinstance(size, str) else size; s.bg, s.parts = bg, []
        s.u = s.w if s.w > s.h else s.w * 1.7  # small text grows on portrait formats
    def add(s, h): s.parts.append(h)

    # ---------- image ----------
    def photo(s, file, x=0, y=0, w=None, h=None, focus=(.5, .5), duotone=None, clip="", radius=0, shadow=False, border=0):
        """clip = CSS polygon() points, e.g. '18% 0,100% 0,100% 100%,0 100%'"""
        w, h = w or s.w - x, h or s.h - y
        st = f"border-radius:{radius}px;overflow:hidden;"
        if shadow: st += "box-shadow:0 26px 60px rgba(15,20,30,.28),0 6px 16px rgba(15,20,30,.16);"
        if border: st += f"border:{border}px solid #fff;box-sizing:border-box;"
        if clip: st += f"clip-path:polygon({clip});"
        img = f"<img src='{data_uri(file, duotone)}' style='width:100%;height:100%;object-fit:cover;object-position:{focus[0]*100:.0f}% {focus[1]*100:.0f}%;display:block'>"
        s.add(box(x, y, w, h, st, img))
    def scrim(s, side="bottom", color=None, strength=.92, reach=.72, x=0, y=0, w=None, h=None):
        """smooth multi-stop fade so type stays readable; side = where the text sits"""
        c = color or mix(s.p.a, "#000000", .45); d = {"bottom": "to top", "top": "to bottom", "left": "to right", "right": "to left"}[side]
        stops = ",".join(f"{rgba(c, strength * a)} {reach * t * 100:.0f}%" for t, a in ((0, 1), (.3, .88), (.55, .6), (.78, .26), (1, 0)))
        s.add(box(x, y, w or s.w, h or s.h, f"background:linear-gradient({d},{stops})"))
    def tone(s, color=None, opacity=.28, blend="multiply"):
        s.add(box(0, 0, s.w, s.h, f"background:{color or s.p.a};opacity:{opacity};mix-blend-mode:{blend}"))

    # ---------- surfaces ----------
    def block(s, x, y, w, h, color=None, radius=0, opacity=1, shadow=False, clip=""):
        c = color or s.p.a
        st = f"background:linear-gradient(140deg,{mix(c, '#000000', .1)},{mix(c, WHITE, .12)});border-radius:{radius}px;opacity:{opacity};"
        if shadow: st += "box-shadow:0 22px 48px rgba(15,20,30,.22);"
        if clip: st += f"clip-path:polygon({clip});"
        s.add(box(x, y, w, h, st))
    def glass(s, x, y, w, h, light=True, radius=6, alpha=.82):
        c = "#ffffff" if light else "#101418"
        s.add(box(x, y, w, h, f"background:{rgba(c, alpha if light else alpha * .7)};backdrop-filter:blur(18px) saturate(1.2);border-radius:{radius}px;box-shadow:0 24px 56px rgba(10,15,25,.24)"))
    def frame(s, x, y, w, h, color="#ffffff", sw=2, opacity=.8):
        s.add(box(x, y, w, h, f"border:{sw}px solid {color};opacity:{opacity};box-sizing:border-box"))
    def pattern(s, x, y, w, h, kind="squares", color="#ffffff", opacity=.14, step=36):
        """quiet texture: squares, lines or rings; fades towards one side"""
        body = ""
        if kind == "squares":
            for i in range(int(w // step)):
                for j in range(int(h // step)):
                    if (i * 7 + j * 3) % 5 < 2: body += f"<rect x='{x+i*step}' y='{y+j*step}' width='{step*.66}' height='{step*.66}' fill='{color}' opacity='{opacity * (i + 1) / (w // step):.3f}'/>"
        elif kind == "lines":
            for i in range(int((w + h) // step)):
                body += f"<line x1='{x+i*step}' y1='{y}' x2='{x+i*step-h}' y2='{y+h}' stroke='{color}' stroke-width='1.4' opacity='{opacity}'/>"
        else:
            for i in range(1, 9): body += f"<circle cx='{x+w}' cy='{y}' r='{i*step*1.6}' fill='none' stroke='{color}' stroke-width='1.4' opacity='{opacity}'/>"
        clip = f"cp{int(x)}{int(y)}{int(w)}"
        s.add(svg(f"<clipPath id='{clip}'><rect x='{x}' y='{y}' width='{w}' height='{h}'/></clipPath><g clip-path='url(#{clip})'>{body}</g>", s.w, s.h))

    # ---------- type (one sans family, hierarchy by size and weight) ----------
    def fit(s, t, w, lines=3, top=104, low=40):
        longest = max(len(word) for word in t.split())
        for size in range(top, low - 1, -2):
            per = w / (size * .51); used, cur = 1, 0
            for word in t.split():
                if cur and cur + 1 + len(word) > per: used, cur = used + 1, len(word)
                else: cur += len(word) + bool(cur)
            if used <= lines and longest <= per: return size, used
        return low, lines
    def step(s):
        """distance from the kicker to the title"""
        return int(s.u * .026) + 6
    def height(s, t, w, size=None):
        """approximate height of a sub() paragraph, to place what follows it"""
        size = size or int(s.u * .012) + 8
        return int((int(len(t) * size * .52 / w) + 1) * size * 1.45)
    def title(s, x, y, w, t, color=WHITE, lines=3, size=None, highlight="", mark=None, align="left", upper=False, shadow=False):
        """highlight = words to set on a soft marker band. Returns the y below the title."""
        sz, n = s.fit(t.upper() if upper else t, w, lines, size or int(s.w * (.07 if s.w > s.h else .095)))
        body = t
        if highlight and highlight in t:
            body = t.replace(highlight, f"<span style='white-space:nowrap;background:linear-gradient(transparent 60%,{rgba(mark or s.p.x, .75)} 60%,{rgba(mark or s.p.x, .75)} 92%,transparent 92%)'>{highlight}</span>")
        ex = f"letter-spacing:{-sz*.022:.1f}px;" + ("text-transform:uppercase;" if upper else "") + ("text-shadow:0 3px 24px rgba(0,0,0,.35);" if shadow else "")
        s.add(text(x, y, w, body, sz, color, 800, align, ex, 1.08))
        return y + n * sz * 1.08
    def kicker(s, x, y, t, color=None, size=None):
        size = size or int(s.u * .013) + 3
        s.add(text(x, y, 0, t.upper(), size, color or s.p.x, 800, extra=f"letter-spacing:{size*.14:.1f}px;"))
    def sub(s, x, y, w, t, color=WHITE, size=None, align="left", weight=500):
        s.add(text(x, y, w, t, size or int(s.u * .012) + 8, color, weight, align, lh=1.45))
    def pill(s, x, y, t, fill=None, fg=WHITE, size=17, ic=None):
        pad = 38 if ic else 18
        g = svg(icon(ic, 14, (size * 2.3 - 18) / 2, 18, fg, 2.2), 40, size * 2.3) if ic else ""
        s.add(f"<div class='a' style='left:{x}px;top:{y}px;height:{size*2.3}px;display:flex;align-items:center;padding:0 18px 0 {pad}px;background:{fill or s.p.a};border-radius:{size*1.2}px;box-shadow:0 8px 20px rgba(10,15,25,.2)'>{g}<span class='t' style='font-size:{size}px;font-weight:700;color:{fg};white-space:nowrap'>{t}</span></div>")
    def credit(s, t, color=WHITE, x=None, y=None):
        s.add(text(x if x is not None else s.w - 640, y if y is not None else s.h - 30, 600, t, int(s.u * .004) + 5, color, 500, "right", "opacity:.75;"))

    def html(s): return box(0, 0, s.w, s.h, f"background:{s.bg}") + "".join(s.parts)

def save_covers(covers, folder, pptx=None, scale=1.25, name="cover"):
    """covers of one size per call when writing pptx"""
    return render([halaman(c.html(), c.w, c.h, css=FONT) for c in covers], folder, scale=scale, pptx=pptx, nama=name)

# ---------- starting layouts: copy one, then change it ----------
def _foot(c, x, by, color): c.sub(x, c.h - by, c.w - 2 * x, color=color, t=c.meta, size=int(c.u * .008) + 8, weight=600)

def full_bleed(pal, img, kicker, title, subtitle, meta, size="16:9", side="left", focus=(.5, .5), highlight="", credit=""):
    """photo fills the page; type sits in the calm side under a smooth scrim"""
    c = Cover(pal, size); c.meta = meta; m = int(c.w * .06); c.photo(img, focus=focus); c.scrim(side, reach=.85)
    tall = c.h >= c.w
    y = int(c.h * (.58 if side == "bottom" else .24)); tw = int(c.w * (.85 if side == "bottom" else .72 if tall else .5))
    c.kicker(m, y, kicker); y = c.title(m, y + c.step(), tw, title, highlight=highlight, lines=3) + 24
    c.sub(m, y, tw, subtitle); _foot(c, m, 76, WHITE); c.credit(credit); return c

def diagonal(pal, img, kicker, title, subtitle, meta, size="16:9", focus=(.5, .5), credit=""):
    """colour field and photo meet on a slanted edge"""
    c = Cover(pal, size, bg=mix(pal.a, "#000000", .1)); c.meta = meta; m = int(c.w * .06)
    c.block(0, 0, c.w, c.h, pal.a)
    if c.h >= c.w:
        c.photo(img, 0, 0, c.w, int(c.h * .56), focus=focus, clip="0 0,100% 0,100% 82%,0 100%")
        c.pattern(int(c.w * .6), int(c.h * .72), int(c.w * .4), int(c.h * .28), "lines", opacity=.1, step=22)
        y = int(c.h * .58); c.kicker(m, y, kicker); y = c.title(m, y + c.step(), c.w - 2 * m, title, lines=3, size=int(c.w * .075)) + 22
        c.sub(m, y, c.w - 2 * m, subtitle); _foot(c, m, 76, WHITE); c.credit(credit, y=16); return c
    c.photo(img, int(c.w * .4), 0, focus=focus, clip="22% 0,100% 0,100% 100%,0 100%")
    c.pattern(0, int(c.h * .62), int(c.w * .34), int(c.h * .38), "lines", opacity=.1, step=22)
    c.kicker(m, int(c.h * .2), kicker); y = c.title(m, int(c.h * .2) + c.step(), int(c.w * .42), title, lines=4, size=int(c.w * .048)) + 26
    c.sub(m, y, int(c.w * .34), subtitle); _foot(c, m, 76, WHITE); c.credit(credit); return c

def window(pal, img, kicker, title, subtitle, meta, size="16:9", focus=(.5, .5), highlight="", tags=(), credit=""):
    """light editorial page with a framed, lifted photo"""
    c = Cover(pal, size, bg=mix("#ffffff", pal.g, .06)); c.meta = meta; m = int(c.w * .06); wide = c.w > c.h
    if wide:
        c.block(int(c.w * .66), 0, int(c.w * .34), c.h, pal.a)
        c.photo(img, int(c.w * .52), int(c.h * .12), int(c.w * .42), int(c.h * .76), focus=focus, shadow=True, radius=4)
        tw, ty = int(c.w * .41), int(c.h * .24)
    else:
        tw, ty = c.w - 2 * m, int(c.h * .07)
    c.kicker(m, ty, kicker, pal.a); y = c.title(m, ty + c.step(), tw, title, INK, highlight=highlight, lines=3, size=int(c.w * (.046 if wide else .08))) + 24
    c.sub(m, y, tw, subtitle, MUTE); x = m; y += c.height(subtitle, tw) + 18
    size = int(c.u * .008) + 3
    for t in tags:
        c.pill(x, y, t, size=size); x += int(len(t) * size * .6) + 52
    if not wide:  # the photo starts below the type, whatever its length
        top = y + (int(size * 2.3) + 30 if tags else 14); base = int(c.h * .74)
        c.block(0, base, c.w, c.h - base, pal.a)
        c.photo(img, m, top, c.w - 2 * m, c.h - 130 - top, focus=focus, shadow=True, radius=4)
    _foot(c, m, 72, INK if wide else WHITE); c.credit(credit, WHITE, y=c.h - 26); return c

def card(pal, img, kicker, title, subtitle, meta, size="16:9", focus=(.5, .5), light=True, credit=""):
    """frosted card floating over the photo"""
    c = Cover(pal, size); c.meta = meta; m = int(c.w * .055); wide = c.w > c.h
    c.photo(img, focus=focus); c.tone(opacity=.18)
    cw, ch = (int(c.w * .48), int(c.h * .66)) if wide else (c.w - 2 * m, int(c.h * .42))
    pad = 52 if c.h > 1100 or wide else 40; fg = INK if light else WHITE; sz = int(c.w * (.04 if wide else .075)); n = c.fit(title, cw - 2 * pad, 3, sz)
    body = c.height(subtitle, cw - 2 * pad); foot = int(c.u * .008) + 8
    ch = int(pad * 2 + c.step() + n[1] * n[0] * 1.08 + 20 + body + foot * 3); cy = c.h - ch - m; c.glass(m, cy, cw, ch, light)
    c.kicker(m + pad, cy + pad, kicker, pal.a if light else pal.x)
    y = c.title(m + pad, cy + pad + c.step(), cw - 2 * pad, title, fg, lines=3, size=sz) + 20
    c.sub(m + pad, y, cw - 2 * pad, subtitle, MUTE if light else WHITE)
    c.sub(m + pad, cy + ch - pad - foot, cw - 2 * pad, meta, fg, foot, weight=700); c.credit(credit); return c

def band(pal, img, kicker, title, subtitle, meta, size="a4", focus=(.5, .5), number="", credit=""):
    """report cover: photo above, solid type block below, optional large year"""
    c = Cover(pal, size); c.meta = meta; m = int(c.w * .07); cut = int(c.h * (.56 if c.h > c.w * 1.2 else .46))
    c.photo(img, 0, 0, c.w, cut + 40, focus=focus); c.block(0, cut, c.w, c.h - cut, pal.a, clip="0 9%,100% 0,100% 100%,0 100%")
    c.pattern(int(c.w * .55), cut + 80, int(c.w * .45), c.h - cut - 80, "squares", opacity=.16)
    c.kicker(m, cut + int(c.h * .09), kicker)
    y = c.title(m, cut + int(c.h * .09) + c.step(), int(c.w * .78), title, lines=3, size=int(c.w * .075)) + 22
    c.sub(m, y, int(c.w * .7), subtitle); _foot(c, m, 80, WHITE)
    if number: c.add(text(m, m, 0, number, int(c.w * .085), WHITE, 800, extra="text-shadow:0 4px 30px rgba(0,0,0,.4);"))
    c.credit(credit); return c

def collage(pal, imgs, kicker, title, subtitle, meta, size="16:9", credit=""):
    """three photos in an offset grid beside the type"""
    c = Cover(pal, size, bg="#ffffff"); c.meta = meta; m = int(c.w * .06); x0 = int(c.w * .5); g = 14
    if c.h >= c.w:
        top = int(c.h * .56); h1 = int(top * .62); w1 = (c.w - g) // 2
        c.photo(imgs[0], 0, 0, c.w, h1); c.photo(imgs[1], 0, h1 + g, w1, top - h1 - g); c.photo(imgs[2], w1 + g, h1 + g, c.w - w1 - g, top - h1 - g)
        y = top + int(c.h * .05); c.kicker(m, y, kicker, pal.a); y = c.title(m, y + c.step(), c.w - 2 * m, title, INK, lines=3, size=int(c.w * .072)) + 22
        c.sub(m, y, c.w - 2 * m, subtitle, MUTE); _foot(c, m, 72, INK); c.credit(credit, MUTE); return c
    w1 = int((c.w - x0) * .56); w2 = c.w - x0 - w1 - g
    c.photo(imgs[0], x0, 0, w1, c.h - 90); c.photo(imgs[1], x0 + w1 + g, 0, w2, int(c.h * .46))
    c.photo(imgs[2], x0 + w1 + g, int(c.h * .46) + g, w2, c.h - int(c.h * .46) - g)
    c.kicker(m, int(c.h * .22), kicker, pal.a); y = c.title(m, int(c.h * .22) + c.step(), x0 - m - 100, title, INK, lines=4, size=int(c.w * .045)) + 24
    c.sub(m, y, x0 - m - 100, subtitle, MUTE); _foot(c, m, 72, INK); c.credit(credit); return c

def big_word(pal, img, word, kicker, subtitle, meta, size="16:9", focus=(.5, .5), credit=""):
    """one short word filled with the photo (not editable text in PPTX)"""
    c = Cover(pal, size, bg=mix("#ffffff", pal.g, .05)); c.meta = meta; m = int(c.w * .06)
    fs = min(int((c.w - 2 * m) / (len(word) * .72)), int(c.h * .42))
    c.kicker(m, int(c.h * .15), kicker, pal.a)
    c.add(f"<div class='a' style='left:{m}px;top:{int(c.h*.23)}px;font-size:{fs}px;font-weight:800;line-height:1;letter-spacing:{-fs*.035:.0f}px;white-space:nowrap;background:url({data_uri(img, (mix(pal.a, '#000000', .35), mix(pal.b, '#ffffff', .55)))}) {focus[0]*100:.0f}% {focus[1]*100:.0f}%/cover;-webkit-background-clip:text;background-clip:text;color:transparent'>{word.upper()}</div>")
    y = int(c.h * .23) + fs + 36; c.sub(m, y, int(c.w * (.5 if c.w > c.h else .86)), subtitle, INK, int(c.u * .016) + 4, weight=600)
    c.block(0, c.h - 14, c.w, 14, pal.a); _foot(c, m, 76, MUTE); c.credit(credit, MUTE, y=c.h - 42); return c
