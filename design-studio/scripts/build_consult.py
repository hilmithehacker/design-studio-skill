"""Consulting-style pages: long action titles, narrative text, exhibits, real maps and photos.
Usage: python build_consult.py -o out/ [--theme cobalt-civic] [--pptx deck.pptx] [--only 1,3]
Data: assets/examples/consult/ (layers + stats.json made by geodata.py). Page text is written for Semarang; rewrite it for other data."""
import argparse, json, pathlib, tempfile
from PIL import Image
from web_render import render, halaman, ASET
from web_fx import uri
import viz as V
from viz import box, text, svg, path, circle, rect, poly, mix, icon
import build_studio as S

W, H, M = 1600, 900, 56
Y0 = 180                      # content starts here; footer rule sits at H-64
EX = ASET.parent / "examples"; D = EX / "consult"
TMP = pathlib.Path(tempfile.mkdtemp())          # generated images go here: the skill folder may be read-only
ST = json.loads((D / "stats.json").read_text(encoding="utf-8")); META = json.loads((D / "meta.json").read_text(encoding="utf-8"))
C = S.C
SECTIONS = ["Context", "Land", "Exposure", "Region", "Action"]
SRC_MAP = "Sentinel-2 (Copernicus, 2026); ESA WorldCover 2021, CC BY 4.0; Copernicus DEM GLO-30 © DLR, Airbus DS, via EU/ESA; boundaries geoBoundaries/BPS"
RATIO = ST and 2874 / 2293

# ---------- primitives ----------
SOFT = "box-shadow:0 12px 28px rgba(10,25,49,.14),0 2px 7px rgba(10,25,49,.08);"
def lift(style):
    """every picture gets the same soft depth and corner unless the page sets its own"""
    if "box-shadow" not in style: style = SOFT + style
    if "border-radius" not in style: style = "border-radius:10px;" + style
    return style + ";overflow:hidden"
def img(name, x, y, w, h, focus=(.5, .5), style="", folder=D):
    return S.photo(str(folder / name), x, y, w, h, lift(style), focus)
def grad_css(c, angle=135, k=.28): return f"linear-gradient({angle}deg,{mix(c, '#ffffff', k)},{mix(c, '#000000', .12)})"
def chip(name, x, y, d=30, color=None):
    """rounded gradient icon badge"""
    c = color or C["a"]
    return box(x, y, d, d, f"background:{grad_css(c)};border-radius:{d * .3:.0f}px;box-shadow:0 5px 12px {c}45",
               f"<svg width='{d}' height='{d}'>{icon(name, d * .2, d * .2, d * .6, '#fff', 2)}</svg>")
def edge(c, k=.6, w=1.6):
    """thin outline in the box's own hue, so light boxes read clearly on white"""
    return f"box-sizing:border-box;border:{w}px solid {mix('#ffffff', c, k)};"
def card(x, y, w, h, r=14, tint=.07, color=None):
    c = color or C["a"]
    return box(x, y, w, h, f"background:linear-gradient(150deg,#fff 20%,{mix('#ffffff', c, tint)});border-radius:{r}px;{edge(c)}"
                           "box-shadow:0 10px 26px rgba(10,25,49,.09),0 2px 6px rgba(10,25,49,.05)")
def mapimg(name, x, y, w, style=""):
    """full map layer, uncropped, so marks can be placed with rel()"""
    h = w / RATIO
    return box(x, y, w, h, lift(style), f"<img style='width:100%;height:100%;display:block' src='{uri(Image.open(D / f'{name}.jpg'))}'>")
def rel(p, x, y, w): return (x + p[0] * w, y + p[1] * w / RATIO)
def stack(x, y, w, items, gap=18, size=15, head=17, color=None, hcolor=None, icons=None, boxed=()):
    """narrative column. icons: one name per item. boxed: item numbers set in a soft text box."""
    o = ""
    for k, (h, body) in enumerate(items):
        wrap = "display:flex;gap:12px;align-items:flex-start;"
        if k in boxed:
            wrap += (f"padding:13px 15px;border-radius:13px;{edge(C['a'])}background:linear-gradient(140deg,{mix('#ffffff', C['a'], .05)},{mix('#ffffff', C['a'], .13)});"
                     "box-shadow:0 10px 24px rgba(10,25,49,.10)")
        o += f"<div style='{wrap}'>"
        if icons:
            c = C["h"] if k in boxed else C["a"]; d = 30
            o += (f"<div style='flex:none;width:{d}px;height:{d}px;border-radius:9px;background:{grad_css(c)};box-shadow:0 5px 12px {c}45'>"
                  f"<svg width='{d}' height='{d}'>{icon(icons[k], 6, 6, 18, '#fff', 2)}</svg></div>")
        o += "<div style='flex:1;display:flex;flex-direction:column;gap:3px'>"
        if h: o += f"<div class='t' style='font-size:{head}px;font-weight:800;line-height:1.3;color:{hcolor or C['ink']}'>{h}</div>"
        o += f"<div class='t' style='font-size:{size}px;font-weight:500;line-height:1.48;color:{color or mix(C['ink'], '#ffffff', .18)}'>{body}</div></div></div>"
    return f"<div class='a' style='left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column;gap:{gap}px'>{o}</div>"
def label(x, y, w, n, s, unit=""):
    """exhibit heading: number, what it shows, unit; hairline under it"""
    o = box(x, y - 3, 86, 24, f"background:{grad_css(C['a'])};border-radius:7px;box-shadow:0 4px 9px {C['a']}40") + text(x, y + 1, 86, f"Exhibit {n}", 12.5, "#fff", 800, "center")
    o += text(x + 98, y - 1, w - 98, s + (f"  <span style='font-weight:500;color:{C['mute']}'>{unit}</span>" if unit else ""), 15, C["ink"], 800)
    return o + svg(path(f"M{x},{y+27} L{x+w},{y+27}", stroke=mix("#ffffff", C["ink"], .18), sw=1))
# titles fill the full measure in two balanced, justified lines: the script picks the largest size that does
FIT = """<script>document.fonts.ready.then(()=>{const e=document.getElementById('ttl');if(!e)return;
const W=e.clientWidth, words=e.textContent.trim().split(/\\s+/), m=document.createElement('span');
m.style.cssText='position:absolute;visibility:hidden;white-space:nowrap';e.appendChild(m);
const wid=(t,s,ls)=>{m.style.fontSize=s+'px';m.style.letterSpacing=ls+'px';m.textContent=t;return m.getBoundingClientRect().width;};
let best=null;for(let k=1;k<words.length;k++){const a=words.slice(0,k).join(' '),b=words.slice(k).join(' '),d=Math.abs(wid(a,32,0)-wid(b,32,0));
if(!best||d<best.d)best={d,a,b};}
const L=[best.a,best.b], at=s=>L.map(t=>(W-wid(t,s,0))/t.length);
let s=37;while(s>29&&(at(s)[0]+at(s)[1])/2<-.55)s-=.25;
const ls=at(s);e.style.fontSize=s+'px';e.style.textAlign=e.style.textAlignLast='left';e.textContent='';
L.forEach((t,i)=>{const d=document.createElement('span');d.style.cssText='display:block;white-space:nowrap;letter-spacing:'+ls[i].toFixed(3)+'px';d.textContent=t;e.appendChild(d);});
e.dataset.fill=Math.max(...ls.map(Math.abs)).toFixed(2);});</script>"""
def page(n, sec, title, body, note="", source=SRC_MAP):
    o = box(0, 0, W, H, f"background:linear-gradient(158deg,#fff 48%,{mix('#ffffff', C['a'], .055)})")
    o += svg(V.contours(1615, -20, C["a"], 7, 30, 20, .11, n))
    for i, s in enumerate(SECTIONS):
        x = M + i * 124; on = i == sec
        o += svg(V.grad(f"nav{i}", mix(C["a"], "#ffffff", .35), C["a"], vert=False) + rect(x, 28, 112, 4, f"url(#nav{i})" if on else mix("#ffffff", C["ink"], .1), 2)
                 + icon(["map-pinned", "layers", "waves", "globe", "flag"][i], x, 40, 16, C["a"] if on else mix("#ffffff", C["ink"], .42), 2))
        o += text(x + 23, 40, 0, s, 12.5, C["a"] if on else C["mute"], 800 if on else 600)
    o += text(W - M - 400, 38, 400, "Semarang coastal exposure review", 13, C["mute"], 600, "right")
    o += (f"<div id='ttl' class='a t' style='left:{M}px;top:76px;width:{W-2*M}px;font-size:32px;font-weight:800;line-height:1.22;letter-spacing:-.6px;"
          f"color:{C['ink']};text-align:justify;text-align-last:justify;text-wrap:balance'>{title}</div>")
    o += body
    o += svg(path(f"M{M},{H-64} L{W-M},{H-64}", stroke=mix("#ffffff", C["ink"], .14), sw=1))
    if note: o += text(M, H - 56, 1400, note, 11.5, C["mute"], 500)
    o += text(M, H - 38 if note else H - 48, 1400, "Source: " + source, 11.5, C["mute"], 500)
    o += box(W - M - 32, H - 54, 32, 32, f"background:{grad_css(C['a'])};border-radius:50%;box-shadow:0 5px 12px {C['a']}45") + text(W - M - 32, H - 47, 32, str(n), 13.5, "#fff", 800, "center")
    return o + FIT
def bars(x, y, w, rows, mx, colors, lw=110, rh=28, fmt="{:,.1f}", size=14):
    o = sh = ""
    for i, (lab, v) in enumerate(rows):
        yy = y + i * rh; bw = (w - lw - 62) * v / mx
        c = colors[i] if isinstance(colors, list) else colors
        sh += V.grad(f"bar{int(x)}{int(y)}{i}", mix(c, "#ffffff", .38), c, vert=False) + rect(x + lw, yy + 3, bw, rh - 9, f"url(#bar{int(x)}{int(y)}{i})", 5)
        o += text(x, yy + 1, lw - 8, lab, size, C["ink"], 600, "right") + text(x + lw + bw + 7, yy + 1, 0, fmt.format(v), size, C["ink"], 800)
    return svg(sh) + o
def table(x, y, cols, rows, widths, rh=30, size=14, bold_first=True, hi=(), left=False):
    o = sh = ""; xs = [x + sum(widths[:i]) for i in range(len(widths))]
    for i, c in enumerate(cols): o += text(xs[i], y, widths[i] - 8, c, 12.5, C["mute"], 800, "left" if (i == 0 or left) else "right")
    sh += rect(x - 8, y - 6, sum(widths) + 16, 26, mix("#ffffff", C["a"], .08), 7) + path(f"M{x},{y+20} L{x+sum(widths)},{y+20}", stroke=C["a"], sw=1.2)
    for j, r in enumerate(rows):
        yy = y + 24 + j * rh
        if j in hi: sh += rect(x - 6, yy - 1, sum(widths) + 12, rh - 1, mix("#ffffff", C["a"], .09), 5)
        sh += path(f"M{x},{yy+rh-2} L{x+sum(widths)},{yy+rh-2}", stroke=mix("#ffffff", C["ink"], .1), sw=1)
        for i, v in enumerate(r):
            o += text(xs[i], yy + 3, widths[i] - 8, str(v), size, C["ink"], 800 if (i == 0 and bold_first) else 500, "left" if (i == 0 or left) else "right")
    return svg(sh) + o
def big(x, y, value, cap, color=None, size=42, w=200):
    return text(x, y, 0, value, size, color or C["a"], 800, extra="letter-spacing:-1.5px", lh=1.05) + text(x, y + size * 1.12, w, cap, 12, C["mute"], 600, lh=1.4)
def keys(x, y, items, step=None, size=13):
    o = sh = ""; xx = x
    for lab, c in items:
        sh += rect(xx, y + 2, 11, 11, c, 3); o += text(xx + 16, y, 0, lab, size, C["ink"], 600)
        xx += step or 28 + len(lab) * size * .55
    return svg(sh) + o
def north_scale(x, y, w, color):
    px_per_km = w / (META["W"] * 10 / 1000)
    sh = rect(x, y, px_per_km * 5, 5, color) + rect(x + px_per_km * 2.5, y, px_per_km * 2.5, 5, "#fff", 0, f"stroke='{color}' stroke-width='1'")
    sh += path(f"M{x+px_per_km*5+26},{y+6} l7,-20 l7,20 l-7,-6 z", color)
    return svg(sh) + text(x, y - 19, 0, "0", 12, color, 700) + text(x + px_per_km * 5 - 12, y - 17, 0, "5 km", 12, color, 700)
def pin(x, y, name, dx=60, dy=-30, color="#fff", bg=None):
    bg = bg or C["dark"]; lx, ly = x + dx, y + dy
    w = len(name) * 8 + 22
    sh = path(f"M{x},{y} L{lx},{ly}", stroke="#fff", sw=2.4) + path(f"M{x},{y} L{lx},{ly}", stroke=bg, sw=1.1) + circle(x, y, 5, "#fff", bg, 2.4)
    bx = lx if dx >= 0 else lx - w
    return svg(sh + rect(bx, ly - 13, w, 26, bg, 13)) + text(bx, ly - 9, w, name, 13, color, 800, "center")
LC = [("Tree cover", "#2e7d5c"), ("Built-up", "#d65446"), ("Grassland", "#bad282"), ("Water", "#3e7ac4"), ("Cropland", "#ecc864"), ("Wetland", "#6ebebe"), ("Mangroves", "#146969"), ("Bare land", "#beaf a0".replace(" ", ""))]
f1 = lambda v: f"{v:,.1f}"
def reg_sorted(): return sorted(ST["reg"].items(), key=lambda kv: -kv[1]["share"])
def facts():
    a = ST["area"]; g5 = ST["ground"]["5"]; d5 = ST["dsm"]["5"]; bu = ST["lc"]["Built-up"]
    return dict(a=a, g5=g5, d5=d5, bu=bu, share=g5["area"] / a * 100, bshare=g5["built"] / bu * 100)

# ---------- diagram helpers ----------
def elbow(pts, color=None, sw=2.6, r=10, halo=True, dash="", arrow=True):
    """right-angle connector with rounded corners through the given points"""
    c = color or C["a"]
    d = f"M{pts[0][0]},{pts[0][1]}"
    for (ax, ay), (bx, by), (cx, cy) in zip(pts, pts[1:], pts[2:]):
        u = ((bx > ax) - (bx < ax), (by > ay) - (by < ay)); v = ((cx > bx) - (cx < bx), (cy > by) - (cy < by))
        k = min(r, (abs(bx - ax) + abs(by - ay)) / 2, (abs(cx - bx) + abs(cy - by)) / 2)
        d += f" L{bx-u[0]*k},{by-u[1]*k} Q{bx},{by} {bx+v[0]*k},{by+v[1]*k}"
    d += f" L{pts[-1][0]},{pts[-1][1]}"
    o = path(d, stroke="#fff", sw=sw + 4) if halo else ""
    o += path(d, stroke=c, sw=sw, extra=f"stroke-dasharray='{dash}'" if dash else "")
    if arrow:
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        ux, uy = (bx > ax) - (bx < ax), (by > ay) - (by < ay)
        o += path(f"M{bx},{by} L{bx-ux*11-uy*6},{by-uy*11+ux*6} L{bx-ux*11+uy*6},{by-uy*11-ux*6} Z", c)
    return o
def node(x, y, w, h, title, sub="", ic=None, kind="soft", color=None):
    """diagram box. kind: soft, solid, dashed (not measured in this review)"""
    c = color or C["a"]
    st = {"soft": f"{edge(c, .66)}background:linear-gradient(150deg,#fff 25%,{mix('#ffffff', c, .1)});box-shadow:0 9px 22px rgba(10,25,49,.11)",
          "solid": f"box-sizing:border-box;border:1.5px solid {mix(c, '#000000', .45)};background:{grad_css(c, 135, .18)};box-shadow:0 10px 22px {c}40",
          "dashed": f"background:#fff;border:2px dashed {mix('#ffffff', c, .75)}"}[kind]
    fg = "#fff" if kind == "solid" else C["ink"]; fg2 = "#ffffff" if kind == "solid" else C["mute"]
    ico = f"<svg width='24' height='24' style='flex:none'>{icon(ic, 0, 0, 24, '#fff' if kind == 'solid' else c, 2)}</svg>" if ic else ""
    s = f"<div class='t' style='font-size:13px;font-weight:{700 if kind == "solid" else 600};line-height:1.35;color:{fg2}'>{sub}</div>" if sub else ""
    return box(x, y, w, h, f"{st};border-radius:13px;display:flex;gap:12px;align-items:center;padding:0 16px",
               f"{ico}<div><div class='t' style='font-size:15.5px;font-weight:800;line-height:1.3;color:{fg}'>{title}</div>{s}</div>")
def cap(x, y, w, s, color=None, weight=600): return text(x, y, w, s, 12.5, color or C["mute"], weight)

# ================= pages =================
def cover_bg():
    """cinematic grade of the satellite image with terrain relief and grain, faded into ink with an eased ramp"""
    import numpy as np
    from PIL import ImageFilter
    w, h, x0 = 2400, 1350, 690                                  # canvas at 1.5x; picture starts at x0
    def crop(name):
        im = Image.open(D / f"{name}.jpg").convert("RGB"); k = max((w - x0) / im.width, h / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        l, t = round((im.width - (w - x0)) * .55), round((im.height - h) * .35)
        return im.crop((l, t, l + w - x0, t + h))
    sat = crop("true").filter(ImageFilter.UnsharpMask(radius=28, percent=55)).filter(ImageFilter.UnsharpMask(radius=2, percent=70))
    lum = np.asarray(sat.convert("L"), np.float32) / 255
    lum = np.clip((lum - .06) * 1.22, 0, 1); lum = lum * lum * (3 - 2 * lum) * .7 + lum * .3          # filmic S curve
    rel_ = crop("elev").convert("L")
    relief = np.asarray(rel_, np.float32) - np.asarray(rel_.filter(ImageFilter.GaussianBlur(9)), np.float32)
    lum = np.clip(lum + relief / 255 * .55, 0, 1)
    def ramp(t, stops, cols):
        return np.stack([np.interp(t, stops, np.array(cols, np.float32)[:, i]) for i in range(3)], -1).astype(np.float32)
    duo = ramp(lum, [0, .25, .5, .72, .88, 1], [(16, 40, 86), (27, 74, 122), (56, 128, 146), (158, 178, 168), (238, 212, 172), (255, 246, 228)])
    pic = duo * .72 + np.asarray(sat, np.float32) * .28 + 10
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    def ease(v): v = np.clip(v, 0, 1); return v * v * v * (v * (v * 6 - 15) + 10)
    wash = ramp(X[:, x0:] / w * .8 + (1 - Y[:, x0:] / h) * .3, [.25, .5, .68, .86, 1.05],          # hue runs blue, teal, amber
                [(40, 62, 150), (24, 104, 150), (38, 140, 142), (198, 150, 112), (236, 164, 108)])
    soft = np.where(wash < 128, pic - (1 - wash / 127.5) * pic * (1 - pic / 255), pic + (wash / 127.5 - 1) * (np.sqrt(np.clip(pic, 0, 255) / 255) * 255 - pic))
    pic = soft * .88 + wash * .12
    field = ramp(X / w * .55 + (1 - Y / h) * .45, [0, .25, .45, .62, 1],                            # left side: ink to royal blue to teal
                 [(10, 20, 58), (18, 38, 96), (24, 66, 126), (22, 92, 128), (30, 110, 134)])
    full = field.copy(); full[:, x0:] = pic
    a = ease((X - x0) / (w * .42))
    a *= 1 - .3 * ease((Y / h - .7) / .3)
    out = field + (full - field) * a[..., None]
    glow = np.exp(-(((X - w * .93) / (w * .26)) ** 2 + ((Y - h * .04) / (h * .42)) ** 2))             # warm evening light
    out += glow[..., None] * np.array((66, 34, 8), np.float32) * (1 - out / 300)
    out += np.random.default_rng(7).normal(0, 2.0, (h, w))[..., None]
    Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8)).save(TMP / "cover_grade.jpg", quality=93)

def p1_cover():
    F = facts(); cover_bg()
    o = img("cover_grade.jpg", 0, 0, W, H, (.5, .5), "border-radius:0;box-shadow:none", folder=TMP)
    for i, (line, weight, color) in enumerate((("One in five hectares", 800, "#fbf8f2"), ("of Semarang lies", 800, "#fbf8f2"), ("below five metres,", 800, "#fbf8f2"),
                                              ("and much of it is", 500, "#ffd6a3"), ("already built", 500, "#ffd6a3"))):
        o += text(92, 140 + i * 79, 0, line, 70, color, weight, extra="letter-spacing:-2.4px", lh=1.1)
    o += text(96, 576, 560, "Evidence from satellite imagery, elevation and land cover data, with what to check next.", 18.5, "#e3ebfa", 500, lh=1.55)
    o += svg(path("M96,686 L676,686", stroke="#ffd6a3", sw=1, extra="opacity='.45'"))
    for i, (v, c) in enumerate(((f"{F['g5']['area']:.0f} km²", "city land below 5 m"), (f"{F['g5']['built']:.0f} km²", "of it built-up"), (f"{F['bshare']:.0f}%", "of all built-up land"))):
        o += text(96 + i * 210, 716, 0, v, 36, "#fbf8f2", 800, extra="letter-spacing:-1px") + text(96 + i * 210, 766, 200, c, 14.5, "#d3def5", 600)
    o += text(96, H - 58, 1000, "Upper estimates. Contains modified Copernicus Sentinel data 2026; Copernicus DEM © DLR, Airbus DS via EU/ESA.", 12, "#b4c2e0", 500)
    return o

def p2_summary():
    F = facts(); rank = [k for k, _ in reg_sorted()].index("Semarang City") + 1
    o = ""
    items = [
        ("The low ground is one continuous northern belt", f"Up to {F['g5']['area']:.0f} km², {F['share']:.0f}% of the city, sits below 5 m, from the western ponds past the airport and port to eastern industry.", "elev", f"{F['share']:.0f}%", "of city area below 5 m"),
        ("Urban use already fills much of that belt", f"Between {F['d5']['built']:.0f} and {F['g5']['built']:.0f} km² of built-up land is below 5 m, so siting rules matter as much as new defences.", "exposure", f"{F['bshare']:.0f}%", "of built-up land, upper estimate"),
        ("Water edges are still moving", f"From 2019 to 2026, {ST['loss']:.1f} km² changed from water to land and {ST['gain']:.1f} km² the other way. A signal to monitor, not yet a trend.", "change", f"{ST['gain']+ST['loss']:.1f}", "km² switched between water and land"),
        ("Three neighbours have a far higher share", f"Semarang ranks {rank} of 35 in Central Java. Tegal City, Pekalongan City and Demak are near or above 60%.", "true_dim", f"{rank}th", "of 35 by share of low land")]
    for i, (h, b, m, v, c) in enumerate(items):
        y = Y0 + i * 162
        o += chip(["map-pinned", "building-2", "waves", "globe"][i], M, y + 4, 34)
        o += mapimg(m, M + 48, y, 172)
        o += stack(M + 242, y + 4, 452, [(h, b)])
        o += big(M + 718, y + 20, v, c, C["a"], 42, 170)
        if i < 3: o += svg(path(f"M{M},{y+150} L{M+896},{y+150}", stroke=mix("#ffffff", C["ink"], .12), sw=1))
    X = 984
    o += card(X, Y0, 560, 640, 18, .09)
    o += box(X, Y0, 560, 68, f"background:linear-gradient(135deg,{C['dark']} 30%,{mix(C['dark'], C['a'], .55)});border-radius:18px 18px 0 0")
    o += text(X + 32, Y0 + 20, 500, "What we suggest for the next 24 months", 21, "#fff", 800)
    recs = [("Survey the belt on the ground", "Get levelled or LiDAR heights and recent subsidence readings before design."),
            ("Set a building rule below 2 m", "Require floor levels, drainage capacity and escape routes on new permits."),
            ("Protect ponds and mangroves", f"{ST['lc']['Mangroves']+ST['lc']['Wetland']+ST['lc']['Water']:.0f} km² can still store water if it is not filled."),
            ("Watch the shoreline each dry season", "Match tide dates so real loss is separated from seasonal change."),
            ("Coordinate with Demak and Kendal", "Share one monitoring layer across the boundary.")]
    o += stack(X + 32, Y0 + 88, 500, recs, gap=18, color=mix(C["ink"], "#ffffff", .08), icons=["ruler", "building-2", "trees", "satellite", "handshake"])
    o += img("oldtown1.jpg", X + 32, Y0 + 494, 496, 122, (.5, .62), folder=EX)
    return page(2, 0, "Semarang’s flood exposure sits mostly on built-up land along the northern coast, so the next two years should go first to better measurement and clear siting rules", o)

def p3_area():
    w = 800
    o = mapimg("true", M, Y0, w)
    for k, nm, dx, dy in (("port", "Tanjung Emas port", 56, -38), ("airport", "Ahmad Yani airport", -20, 96), ("centre", "Simpang Lima", 74, 46), ("east", "Eastern industry", -40, 92), ("ponds", "Western ponds", -30, 52), ("hills", "Southern hills", 70, -20)):
        x, y = rel(ST["px"][k], M, Y0, w); o += pin(x, y, nm, dx, dy)
    o += north_scale(M + 24, Y0 + 614, w, "#ffffff")
    X = 880
    o += stack(X, Y0, 664, [
        ("A coastal plain in the north, steep ground in the south", f"Semarang City covers {ST['area']:.0f} km². Dense fabric fills the narrow plain, then climbs south along the ridges."),
        ("Why the coast matters", "Port, airport and large industry sit on the plain, so disruption there reaches far beyond flooded streets.")], gap=10, icons=["mountain", "anchor"], boxed=(1,))
    o += label(X, 374, 664, 1, "City profile", "computed from the datasets below")
    o += table(X, 414, ["Indicator", "Value"], [["City area", f"{ST['area']:.0f} km²"], ["Built-up land", f"{ST['lc']['Built-up']:.0f} km²"], ["Tree cover", f"{ST['lc']['Tree cover']:.0f} km²"], ["Open water and ponds", f"{ST['lc']['Water']:.0f} km²"], ["Land below 5 m", f"{ST['ground']['5']['area']:.0f} km²"]], [480, 184], 29)
    o += label(X, 618, 664, 2, "Where the city sits in Central Java")
    reg = V.Region(EX / "centraljava_adm2.geojson", X, 656, 390, 162); hi = reg.names.index("Semarang City")
    o += svg("".join(path(reg.d(i), C["h"] if i == hi else mix("#ffffff", C["a"], .2), "#fff", .8) for i in range(len(reg.names))) + circle(*reg.centroids[hi], 15, "none", C["dark"], 2))
    o += img("tugu.jpg", X + 420, 656, 244, 138, folder=EX) + cap(X + 420, 800, 244, "Tugu Muda, central Semarang")
    return page(3, 0, "Semarang’s seaport, airport and large industrial estates all sit on the narrow coastal plain that the sea reaches first, with steeply rising ground directly behind them", o, source="Sentinel-2 L2A, 14 October 2026 (Copernicus); geoBoundaries/BPS; photo Midori, CC BY-SA 3.0")

def p4_landcover():
    lc = ST["lc"]; a = ST["area"]
    o = mapimg("landcover", M, Y0, 660) + keys(M, 718, LC[:4], 150) + keys(M, 742, LC[4:], 150) + north_scale(M + 22, 690, 660, C["ink"])
    o += text(M, 774, 660, "WorldCover classes each 10 m pixel: reliable for broad pattern, weaker in mixed village land where gardens read as trees.", 13.5, C["mute"], 500, lh=1.45)
    X = 746
    o += label(X, Y0, 420, 3, "Land cover", "km², 2021")
    o += bars(X, 218, 420, [(k, lc[k]) for k, _ in LC], lc["Tree cover"], [c for _, c in LC], 106, 28)
    o += label(X, 456, 420, 4, "Land by elevation band", "km²")
    names = ["Below 2 m", "2 to 5 m", "5 to 10 m", "10 to 25 m", "25 to 100 m", "100 to 200 m", "Above 200 m"]
    rows = [[nm, f1(b["area"]), f1(b["built"]), f1(b["tree"]), f1(b["water"])] for nm, b in zip(names, ST["bands"])]
    o += table(X, 494, ["Band", "All", "Built-up", "Trees", "Water"], rows, [136, 68, 80, 66, 70], 30, hi=(0, 1))
    o += img("z_centre.jpg", X, 740, 202, 70) + img("z_hills.jpg", X + 218, 740, 202, 70)
    X2 = 1196
    o += stack(X2, Y0, 348, [
        ("Trees and buildings split the city", f"Tree cover ({lc['Tree cover']:.0f} km²) and built-up land ({lc['Built-up']:.0f} km²) make up {(lc['Tree cover']+lc['Built-up'])/a*100:.0f}% of the area."),
        ("Height decides the use", "Built-up land leads between 2 and 10 m; above 100 m, trees take over."),
        ("Water sits on the lowest ground", f"{ST['bands'][0]['water']:.0f} of {lc['Water']:.0f} km² of water is below 2 m, the city’s remaining room to hold water."),
        ("What this means for planning", "Infill pressure will fall on the flat north unless rules make higher ground a practical choice.")], gap=18, icons=["chart-pie", "trending-up", "droplets", "target"], boxed=(3,))
    o += card(X2, 652, 348, 158, 14, .14, "#146969") + chip("trees", X2 + 294, 668, 36, "#146969")
    o += big(X2 + 22, 668, f"{lc['Mangroves']:.1f} km²", "of mapped mangrove, very little for the length of coast it would need to shelter", C["a"], 42, 300).replace("font-size:12px", "font-size:14px")
    return page(4, 1, "Built-up land fills most of the plain between two and ten metres above sea level, while open water and fish ponds hold the lowest ground at both ends of the coastline", o, "Note: elevation bands use the roof-filtered ground estimate. Land cover is from 2021 and may miss recent construction.")

def p5_elevation():
    o = mapimg("elev", M, Y0, 756)
    stops = [("Below 2 m", "#1c5c96"), ("2 to 5 m", "#4696be"), ("5 to 10 m", "#96c8be"), ("10 to 50 m", "#d6e2b4"), ("50 to 150 m", "#c4be78"), ("Above 150 m", "#8f6341")]
    o += keys(M, 796, stops, 126) + north_scale(M + 24, 756, 756, C["ink"])
    X = 840
    o += label(X, Y0, 704, 5, "City area below each height", "km², ground estimate vs raw surface")
    mx = ST["ground"]["10"]["area"]; sh = ""; base = 398; hh = 150
    for i, t in enumerate(["1", "2", "3", "5", "10"]):
        x = X + 36 + i * 134
        a, b = ST["ground"][t]["area"], ST["dsm"][t]["area"]
        sh += rect(x, base - a / mx * hh, 42, a / mx * hh, C["a"], 5) + rect(x + 46, base - b / mx * hh, 42, b / mx * hh, mix("#ffffff", C["a"], .4), 5)
        o += text(x - 4, base - 22 - a / mx * hh, 50, f"{a:.0f}", 15, C["ink"], 800, "center") + text(x + 42, base - 22 - b / mx * hh, 50, f"{b:.0f}", 15, C["mute"], 700, "center")
        o += text(x, base + 7, 88, f"< {t} m", 14, C["ink"], 700, "center")
    o += svg(sh) + keys(X + 36, 430, [("Ground estimate", C["a"]), ("Raw surface model", mix("#ffffff", C["a"], .4))], 180)
    o += label(X, 468, 704, 6, "How to read the two series")
    o += stack(X, 508, 340, [("Raw model includes roofs", "In dense blocks the radar often reads a roof or crown, so low land is undercounted."),
                             ("Filtered series is an estimate", "Removing narrow features lowers heights and can overcount small mounds.")], icons=["layers", "ruler"])
    o += stack(X + 364, 508, 340, [("Treat the gap as uncertainty", f"At 5 m the methods give {ST['dsm']['5']['area']:.0f} and {ST['ground']['5']['area']:.0f} km². Confirm by levelling before regulating."),
                                   ("Subsidence is not included", "Heights date from 2011 to 2015. Ground that sank since is lower today.")], icons=["triangle-alert", "trending-down"])
    o += img("z_airport.jpg", X, 722, 344, 90) + img("z_port.jpg", X + 360, 722, 344, 90)
    return page(5, 1, "Between 69 and 80 square kilometres of the city lie below five metres, and the gap between those two figures shows how far a global elevation model can be trusted", o)

def p6_transect():
    t = ST["transect"]; el = t["elev"]; gr = t["ground"]; n = len(el); km = t["km"]
    x0, w, y0, h = M + 48, 1002, 428, 196; mx = 50 * int(max(el) // 50 + 1)
    X = lambda i: x0 + i / (n - 1) * w; Y = lambda v: y0 - min(max(v, 0), mx) / mx * h
    o = label(M, Y0, 1052, 7, "Height on a line from the coast into the hills", "metres")
    sh = ""
    for v in range(0, mx + 1, 100):
        sh += path(f"M{x0},{Y(v)} L{x0+w},{Y(v)}", stroke=mix("#ffffff", C["ink"], .1), sw=1); o += text(M, Y(v) - 9, 40, str(v), 12.5, C["mute"], 600, "right")
    pts = [(X(i), Y(v)) for i, v in enumerate(el)]
    low = next((i for i, v in enumerate(gr) if v >= 5), 0); dist = low / (n - 1) * km
    sh += rect(x0, y0 - h, X(low) - x0, h, mix("#ffffff", C["h"], .5), 0, "opacity='.25'") + path(f"M{X(low)},{y0-h} L{X(low)},{y0}", stroke=C["h"], sw=2, extra="stroke-dasharray='6 4'")
    sh += V.grad("tg", C["a"], C["a"], .42, .05) + path(poly(pts) + f" L{x0+w},{y0} L{x0},{y0} Z", "url(#tg)") + path(poly(pts), stroke=C["dark"], sw=2)
    col = {10: "#2e7d5c", 50: "#d65446", 30: "#bad282", 80: "#3e7ac4", 40: "#ecc864", 90: "#6ebebe", 95: "#146969", 60: "#beafa0", 20: "#82aa5a"}
    for i, c in enumerate(t["lc"]): sh += rect(X(i), y0 + 9, w / n + 1, 20, col.get(c, "#ccc"))
    o = svg(sh) + o
    for k in range(0, int(km) + 1, 3): o += text(x0 + k / km * w - 22, y0 + 36, 44, f"{k} km", 12.5, C["mute"], 700, "center")
    o += text(x0 + 10, y0 - h + 8, 280, f"First {dist:.1f} km stay below 5 m", 15, C["ink"], 800)
    o += keys(x0 + 330, y0 - h + 8, [(LC[1][0], LC[1][1]), (LC[0][0], LC[0][1]), (LC[3][0], LC[3][1]), (LC[4][0], LC[4][1])], 110)
    mw = 388; mx0 = 1156
    o += mapimg("elev", mx0, Y0, mw)
    a, b = [rel(p, mx0, Y0, mw) for p in ST["transect_px"]]
    o += svg(path(f"M{a[0]},{a[1]} L{b[0]},{b[1]}", stroke="#fff", sw=6) + path(f"M{a[0]},{a[1]} L{b[0]},{b[1]}", stroke=C["h"], sw=3) + circle(*a, 7, C["h"], "#fff", 2) + circle(*b, 7, C["h"], "#fff", 2))
    o += cap(mx0, Y0 + mw / RATIO + 6, mw, "Line of section, coast (north) to hills")
    cols = [("z_port", "droplets", "Coastal plain: keep water moving", "Drainage relies on pumps and gates, so upkeep is flood protection. Raised roads alone move water to lower plots."),
            ("z_centre", "building-2", "Transition: slow the runoff", "Roofs are dense as ground rises. Infiltration, retention and open channels cut the peak reaching the plain."),
            ("z_hills", "trees", "Upper slopes: keep the sponge", "Trees and farm plots still dominate. New estates add runoff downstream, so require retention.")]
    for i, (z, ic, hh, bb) in enumerate(cols):
        x = M + i * 500
        o += img(z + ".jpg", x, 522, 488, 130)
        o += card(x, 668, 488, 150) + stack(x + 18, 688, 452, [(hh, bb)], icons=[ic])
    return page(6, 1, "Moving south from the port, the city changes from flat tide-bound plain to wooded hills within a few kilometres, so a single drainage rule cannot fit the whole section", o, "Note: the line is a single sample; slopes and land use differ elsewhere. Vertical scale is strongly exaggerated.")

def p7_exposure():
    F = facts()
    o = mapimg("exposure", M, Y0, 756)
    o += keys(M, 798, [("Below 5 m, both surfaces", "#cd2832"), ("Below 5 m, filtered only", "#f59628"), ("Other built-up", "#787e8c"), ("Water", "#3460a0"), ("Other low land", "#9cc0e0")], None, 12)
    X = 840
    o += label(X, Y0, 704, 8, "Built-up land below each height", "km²")
    rows = [[f"Below {t} m", f1(ST["dsm"][t]["built"]), f1(ST["ground"][t]["built"]), f"{ST['ground'][t]['built']/F['bu']*100:.0f}%"] for t in ("1", "2", "3", "5", "10")]
    o += table(X, 218, ["Threshold", "Raw surface", "Ground estimate", "Share of built-up*"], rows, [220, 140, 170, 174], 30, hi=(3,))
    o += label(X, 414, 704, 9, "Why the threshold choice changes the answer")
    o += stack(X, 454, 704, [
        ("The count jumps between 3 m and 5 m", f"Built-up area rises from {ST['ground']['3']['built']:.0f} to {ST['ground']['5']['built']:.0f} km², so small height errors move many buildings across the line."),
        ("Use low thresholds to rank, not to certify", "Below 2 m is the first survey priority. Below 5 m is the zone where land levels should shape permits."),
        ("What the map does not show", "Height alone is not flood risk. Defences, pumps, rain, rivers and subsidence decide which streets flood.")], gap=14, icons=["chart-line", "target", "triangle-alert"], boxed=(2,))
    for i, z in enumerate(("z_east", "z_port", "z_ponds")): o += img(z + ".jpg", X + i * 240, 724, 224, 90)
    return page(7, 2, "Between 26 and 35 square kilometres of built-up land sit below five metres, and most of it forms one connected cluster along the eastern and central parts of the coast", o, "* Ground estimate divided by all built-up land in WorldCover 2021.")

def p8_cells():
    cells = sorted(ST["cells"], key=lambda c: -c[2]); tot = sum(c[2] for c in cells)
    o = mapimg("true_dim", M, Y0, 756, "opacity:.55")
    mx = cells[0][2]; sh = ""
    for i, (x, y, v) in enumerate(cells):
        if v < .02: continue
        cx, cy = rel((x, y), M, Y0, 756); r = 3 + 11.5 * (v / mx) ** .5
        sh += circle(cx, cy, r, C["h"] if i < 20 else C["a"], "#fff", 1.2, "opacity='.9'")
    o += svg(sh)
    for i, (x, y, v) in enumerate(cells[:5]):
        cx, cy = rel((x, y), M, Y0, 756); o += text(cx - 12, cy - 9, 24, str(i + 1), 12.5, C["ink"], 800, "center")
    o += keys(M, 798, [("Top 20 cells", C["h"]), ("Other cells", C["a"])], 150) + text(M + 320, 798, 436, "Circle area = km² exposed per 1 km cell", 13, C["mute"], 600, "right")
    X = 840
    cum, n = [], 0
    for c in cells: n += c[2]; cum.append(n / tot * 100)
    nz = sum(1 for c in cells if c[2] > .02); half = next(i for i, v in enumerate(cum) if v >= 50) + 1
    o += label(X, Y0, 704, 10, "Exposed built-up land captured by top-ranked cells", "%")
    px, py, pw, ph = X + 50, 366, 640, 146; show = max(nz, 10)
    g = ""
    for v in (0, 50, 100):
        g += path(f"M{px},{py-v/100*ph} L{px+pw},{py-v/100*ph}", stroke=mix("#ffffff", C["ink"], .1), sw=1); o += text(X, py - v / 100 * ph - 9, 42, f"{v}%", 12.5, C["mute"], 600, "right")
    pts = [(px, py)] + [(px + (i + 1) / show * pw, py - cum[i] / 100 * ph) for i in range(show)]
    g += V.grad("cg", C["a"], C["a"], .35, .03) + path(poly(pts) + f" L{px+pw},{py} Z", "url(#cg)") + path(poly(pts), stroke=C["a"], sw=3)
    hx = px + half / show * pw
    g += path(f"M{hx},{py} L{hx},{py-ph*.5} L{px},{py-ph*.5}", stroke=C["h"], sw=1.8, extra="stroke-dasharray='5 4'") + circle(hx, py - ph * .5, 7, C["h"], "#fff", 2)
    o += svg(g) + text(hx + 12, py - ph * .5 + 4, 240, f"{half} cells hold half", 15, C["ink"], 800)
    for k in range(0, show + 1, max(1, show // 6)): o += text(px + k / show * pw - 22, py + 6, 44, str(k), 12.5, C["mute"], 600, "center")
    o += text(px, py + 26, pw, "Number of 1 km cells, ranked", 12.5, C["mute"], 700, "center")
    o += label(X, 434, 320, 11, "Five highest cells")
    o += table(X, 474, ["Rank", "km² exposed", "Share"], [[f"Cell {i+1}", f"{c[2]:.2f}", f"{c[2]/tot*100:.1f}%"] for i, c in enumerate(cells[:5])], [130, 110, 80], 29)
    o += stack(X + 352, 434, 352, [("A short list is possible", f"{half} of {nz} exposed cells hold half of the total. Field teams can start there."),
                                   ("But the tail is long", "The other half is spread thinly, so city-wide floor and drainage rules still matter."),
                                   ("Before using the ranking", "Add population, critical services and flood records. A small cell with a clinic may outrank warehouses.")], gap=16, boxed=(2,))
    o += img("z_east.jpg", X, 656, 320, 158)
    return page(8, 2, "Just 22 one-kilometre cells hold half of the exposed built-up land, which gives field teams a short and manageable list of places where detailed survey should begin", o, "Note: exposed means built-up (WorldCover 2021) below 5 m in the ground estimate. Ranking reflects area only.")

def p9_change():
    o = ""
    for i, (m, c) in enumerate((("old", "A.  True colour, 13 July 2019"), ("true", "B.  True colour, 14 October 2026"), ("change", "C.  Water mask difference"))):
        x = M + i * 501
        o += img(m + ".jpg", x, 206, 486, 262, (.5, 0)) + text(x, Y0, 486, c, 15, C["ink"], 800)
    o += keys(M + 1002, 480, [("Both dates", "#3460a0"), ("Land to water", "#d22d3c"), ("Water to land", "#f5aa28")], 164)
    for i, (v, c, col) in enumerate(((f"{ST['water_old']:.1f} km²", "water surface, July 2019", C["a"]), (f"{ST['water_new']:.1f} km²", "water surface, October 2026", C["a"]),
                                     (f"{ST['gain']:.1f} km²", "changed from land to water", "#d22d3c"), (f"{ST['loss']:.1f} km²", "changed from water to land", "#c97d00"))):
        x = M + i * 376
        o += card(x, 512, 360, 88, 13, color=col) + chip(["waves", "droplet", "trending-up", "trending-down"][i], x + 306, 536, 40, col) + big(x + 20, 520, v, c, col, 36, 260).replace("font-size:12px", "font-size:14px")
    cols = [("What the images suggest", "Change clusters at pond edges and the coast; water turning to land may reflect filling."),
            ("What they cannot establish", "Months and tide stages differ, so this is not a measure of shoreline erosion."),
            ("How to make it a real trend", "Build dry-season composites from 2016, filter by tide, and check pixels on site."),
            ("Why it is worth the effort", "Annual layers show which edges move, and where to test defences or setbacks first.")]
    for i, (h, b) in enumerate(cols):
        x = M + i * 376
        o += stack(x, 624, 356, [(h, b)], size=14.5, head=16, icons=[["search", "triangle-alert", "satellite", "lightbulb"][i]])
    for i, z in enumerate(("z_ponds", "z_port", "z_east", "z_airport")): o += img(z + ".jpg", M + i * 376, 724, 360, 92)
    return page(9, 2, "Water edges near the ponds and port changed between 2019 and 2026, a signal worth monitoring every year but not yet proof that the city’s coastline is retreating", o, source="Sentinel-2 L2A, 13 July 2019 and 14 October 2026 (Copernicus); water = NDWI above zero; geoBoundaries/BPS")

def p10_layers():
    items = [("true_dim", "satellite", "Natural colour", "What the eye sees: dense roofs, port basins and darker hill vegetation."),
             ("false", "leaf", "False colour infrared", "Vegetation turns red, separating garden villages from solid roof cover."),
             ("ndvi", "sprout", "Vegetation index", "Green is vigorous growth; the pale north lacks shade and infiltration."),
             ("landcover", "layers", "Land cover class", "Classes used to measure area: built-up, trees, water and crops."),
             ("elev", "mountain", "Elevation and relief", "Blue is below 5 m; shaded valleys carry water toward the plain."),
             ("exposure", "triangle-alert", "Combined exposure", "Built-up land below 5 m, the only layer that joins two sources.")]
    o = ""
    for i, (m, ic, h, b) in enumerate(items):
        x, y = M + (i % 3) * 501, Y0 + (i // 3) * 328
        o += img(m + ".jpg", x, y, 486, 228, (.5, .3))
        o += box(x + 10, y + 10, 34, 34, f"background:{C['dark']};border-radius:50%") + text(x + 10, y + 16, 34, "ABCDEF"[i], 15, "#fff", 800, "center")
        o += stack(x, y + 240, 486, [(h, b)], size=14.5, head=16, icons=[ic])
    return page(10, 2, "Six views of the same ground show why one map layer is not enough, because exposure only becomes visible when ground height is read together with how the land is used", o)

def p11_zoom():
    mw = 560; mx0, my0 = (W - mw) / 2, 196; iw, ih = 392, 236; R = W - M - iw
    o = mapimg("true_dim", mx0, my0, mw)
    info = [("airport", "plane", M, Y0, "Airport on pond land", "Ponds and dense housing border the runway; access roads are as critical."),
            ("port", "anchor", R, Y0, "Port and logistics yards", "Sheds and tank farms crowd the waterline; disruption hits regional supply."),
            ("ponds", "fish", M, 506, "Western ponds and new estate", "Open water lies beside cleared land; filling here is hard to reverse."),
            ("east", "factory", R, 506, "Eastern industrial edge", "Large roofs mix with small houses that share the same drainage.")]
    sh = ""; marks = ""
    for k, ic, x, y, h, b in info:
        px, py = rel(ST["px"][k], mx0, my0, mw)
        o += img(f"z_{k}.jpg", x, y, iw, ih)
        o += stack(x, y + ih + 8, iw, [(h, b)], size=14.5, head=16, icons=[ic])
        edge = x + iw if x < 800 else x
        if k in ("airport", "port"): sh += elbow([(px, py - 16), (px, my0 + 30), (edge, my0 + 30)], C["h"], 3.4)
        else: sh += elbow([(px, py + 17), (px, 626), (edge, 626)], C["h"], 3.4)
        marks += rect(px - 23, py - 17, 46, 34, "none", 5, "stroke='#fff' stroke-width='6'") + rect(px - 23, py - 17, 46, 34, "none", 5, f"stroke='{C['h']}' stroke-width='3'")
    o += svg(sh + marks)
    o += stack(mx0, 668, mw, [("Read the four windows together", "Protecting one asset while pushing water to its neighbour would not lower city risk. Designs should show where displaced water goes.")], icons=["search"], boxed=(0,))
    return page(11, 2, "Airport, port, fish ponds and eastern industry share one low-lying belt, so protecting only one of them at a time may simply push the flood water on to its neighbours", o, "Note: window descriptions come from visual reading of 10 m imagery and need confirmation in the field.", "Sentinel-2 L2A, 14 October 2026 (Copernicus); geoBoundaries/BPS")

def p12_chain():
    F = facts()
    xs = [M + i * 396 for i in range(4)]; cw = 300
    o = ""
    for x, (h, ic) in zip(xs, (("Pressures", "cloud-rain"), ("Conditions on the ground", "layers"), ("Who and what is exposed", "users"), ("Consequences", "triangle-alert"))):
        o += chip(ic, x, Y0, 30) + text(x + 40, Y0 + 5, 260, h, 16.5, C["ink"], 800) + svg(path(f"M{x},{Y0+40} L{x+cw},{Y0+40}", stroke=C["a"], sw=2))
    col0 = [("Tides and sea level", "Not modelled here", None, "dashed"), ("Land subsidence", "Not modelled here", None, "dashed"), ("Rain and river flow", "Not modelled here", None, "dashed"), ("Filling of ponds", "Water to land seen 2019–2026", None, "soft")]
    y0s = [236 + i * 108 for i in range(4)]; y1s = [260, 398, 536]
    for y, (t, s, ic, k) in zip(y0s, col0): o += node(xs[0], y, cw, 84, t, s, ic, k)
    col1 = [("Ground below 5 m", f"Up to {F['g5']['area']:.0f} km² of the city"), ("Less room to hold water", f"{ST['lc']['Water']:.0f} km² of open water left"), ("Drainage relies on pumps", "Capacity not yet surveyed")]
    col2 = [("Built-up land", f"{F['d5']['built']:.0f}–{F['g5']['built']:.0f} km² below 5 m"), ("Port, airport, industry", "On the same low belt"), ("Households and heritage", "Old Town canal edges")]
    col3 = [("Flooding of streets and homes", "Depth and frequency unknown"), ("Disrupted movement and supply", "Effects reach beyond the city"), ("Rising upkeep costs", "Pumps, roads and drains")]
    for y, (t, s) in zip(y1s, col1): o += node(xs[1], y, cw, 100, t, s, kind="soft")
    for y, (t, s) in zip(y1s, col2): o += node(xs[2], y, cw, 100, t, s, kind="soft")
    for y, (t, s) in zip(y1s, col3): o += node(xs[3], y, cw, 100, t, s, kind="solid")
    c0 = [y + 42 for y in y0s]; c1 = [y + 50 for y in y1s]
    sh = ""
    def link(col, ya, yb, lane): 
        a = xs[col] + cw; gx = a + 30 + lane * 18
        return elbow([(a, ya), (gx, ya), (gx, yb), (xs[col + 1] - 2, yb)], mix(C["a"], "#ffffff", .1), 2.6, halo=False) if abs(ya - yb) > 1 else elbow([(a, ya), (xs[col + 1] - 2, yb)], mix(C["a"], "#ffffff", .1), 2.6, halo=False)
    sh += link(0, c0[0], c1[0] - 18, 1) + link(0, c0[1], c1[0] + 18, 1) + link(0, c0[2], c1[2], 2) + link(0, c0[3], c1[1], 0)
    sh += link(1, c1[0] - 18, c1[0] - 18, 0) + link(1, c1[0] + 18, c1[1] - 18, 1) + link(1, c1[1] + 18, c1[1] + 18, 0) + link(1, c1[2], c1[2], 0)
    sh += link(2, c1[0] - 18, c1[0] - 18, 0) + link(2, c1[0] + 18, c1[2] - 18, 0) + link(2, c1[1], c1[1], 0) + link(2, c1[2] + 18, c1[2] + 18, 0)
    resp = [("Measure and monitor", "Levelling, tide gauges, yearly mask", "ruler"), ("Keep room for water", "Protect ponds and mangroves", "trees"), ("Set building rules", "Floor levels and escape routes", "building-2"), ("Maintain drainage", "Pumps, gates, backup power", "wrench")]
    for i, (x, (t, s, ic)) in enumerate(zip(xs, resp)):
        o += node(x, 718, cw, 92, t, s, ic, "soft", "#1d8a6a")
        sh += elbow([(x + 150, 718), (x + 150, 678 if i else 668)], "#1d8a6a", 2.8, halo=False, dash="7 5")
    o += svg(sh)
    o += text(M + 170, 680, 130, "Responses", 14, "#1d8a6a", 800)
    return page(12, 2, "Flood exposure in the north builds up through a chain of linked pressures and conditions, so each response should be aimed at one clearly identified point along that chain", o, "Note: a conceptual framework for discussion, not a tested causal model. Dashed boxes are pressures this review did not measure.", "Authors’ synthesis; area figures from the datasets used in this review")

def p13_region():
    reg = V.Region(EX / "centraljava_adm2.geojson", M, 224, 800, 440)
    vals = [ST["reg"][n]["share"] for n in reg.names]
    br = [2, 5, 10, 25, 50]; ramp = ["#eef2fb", "#cfdaf6", "#a3b8ee", "#6c8ce0", "#3158c4", C["dark"]]
    sh = "".join(path(reg.d(i), "#0b1730", extra="opacity='.12' transform='translate(5,9)'") for i in range(len(vals)))
    sh += "".join(path(reg.d(i), ramp[sum(v >= b for b in br)], "#fff", 1.3) for i, v in enumerate(vals))
    o = label(M, Y0, 800, 12, "Share of land below 5 m by regency and city", "%, raw surface") + svg(sh)
    for name, dx, dy in (("Semarang City", -40, -112), ("Demak", 80, -90), ("Pekalongan City", -10, -112), ("Tegal City", -50, -66), ("Cilacap", 60, 46)):
        i = reg.names.index(name); x, y = reg.centroids[i]
        o += pin(x, y, f"{name} {vals[i]:.0f}%", dx, dy)
    o += keys(M, 692, [(l, c) for l, c in zip(("under 2%", "2 to 5", "5 to 10", "10 to 25", "25 to 50", "50 and over"), ramp)], 126)
    o += stack(M, 732, 390, [("The north coast carries most of it", "High shares line the Java Sea; Cilacap is the main southern exception.")], size=14.5, head=16, icons=["map"])
    o += stack(M + 410, 732, 390, [("Share and area differ", "Small cities rank high by share; Demak and Cilacap hold the most area.")], size=14.5, head=16, icons=["chart-bar"])
    X = 896
    top = reg_sorted()[:10]
    o += label(X, Y0, 648, 13, "Ten highest shares")
    rows = [[f"{i+1}. {n}", f"{v['share']:.0f}%", f"{v['km2']:,.0f}", f"{v['total']:,.0f}"] for i, (n, v) in enumerate(top)]
    hi = [i for i, (n, _) in enumerate(top) if n == "Semarang City"]
    o += table(X, 218, ["Regency or city", "Below 5 m", "Area, km²", "Total, km²"], rows, [288, 120, 120, 120], 29, hi=hi)
    o += stack(X, 562, 314, [("Pekalongan and Tegal are extreme", f"{ST['reg']['Pekalongan City']['share']:.0f}% and {ST['reg']['Tegal City']['share']:.0f}% of these cities sit below 5 m, with little higher ground inside their limits.")], size=14.5, head=16)
    o += stack(X + 334, 562, 314, [("Demak is the neighbour to watch", f"About {ST['reg']['Demak']['km2']:,.0f} km² lies below 5 m, right beside Semarang’s eastern edge.")], size=14.5, head=16)
    o += stack(X, 692, 648, [("Semarang has an option they lack", "Southern hills allow growth away from the coast if slopes and runoff are managed. One global model is used for all, so ranks are firmer than exact areas.")], size=14.5, head=16, icons=["mountain"], boxed=(0,))
    return page(13, 3, "Across Central Java the low ground clusters along the north coast, where Tegal City, Pekalongan City and Demak face a far larger share of low land than Semarang does", o, source="Copernicus DEM GLO-90 © DLR, Airbus DS via EU/ESA; geoBoundaries/BPS, CC BY 3.0 IGO")

def p14_street():
    ph = [("oldtown1.jpg", M, Y0, 510, 310, "Canal edge, Old Town", "Temporary walls line the water; maintenance access is tight."),
          ("kotalama.jpg", M + 526, Y0, 334, 310, "Heritage facades", "Closed ground floors; reuse could bring care back."),
          ("becak.jpg", M, 560, 276, 182, "Pedestrian street", "Already designed for slow movement."),
          ("blenduk.jpg", M + 292, 560, 276, 182, "Blenduk Church", "Floor level and drainage need survey."),
          ("tugu.jpg", M + 584, 560, 276, 182, "Tugu Muda junction", "Mixed traffic meets civic buildings.")]
    o = ""
    for n, x, y, w, h, t, b in ph:
        o += img(n, x, y, w, h, (.5, .55), folder=EX) + stack(x, y + h + 8, w, [(t, b)], size=13.5, head=15)
    X = 944
    o += stack(X, Y0, 600, [("Satellite data stops at the roof", "Maps locate low ground but cannot show a blocked outlet, a raised doorstep or monthly flooding. A walking survey closes that gap.")], icons=["search"], boxed=(0,))
    o += label(X, 312, 600, 14, "Field checklist for each priority cell")
    rows = [["Floor level against road", "Level or tape", "Block"], ["Highest recent water mark", "Photo, height", "Street"], ["Drain and outlet condition", "Photo, sediment", "Segment"],
            ["Pump and gate status", "Operator talk", "Asset"], ["Who is hard to evacuate", "Community lead", "Area"], ["Heritage value and use", "Building form", "Building"]]
    o += table(X, 352, ["What to record", "How", "Unit"], rows, [290, 190, 120], 30, left=True)
    o += img("oldtown2.jpg", X, 574, 600, 168, (.5, .55), folder=EX)
    o += stack(X, 750, 600, [("Heritage setting and drainage in one", "Upgrades must keep water moving and protect the frontage.")], size=13.5, head=15)
    return page(14, 4, "Street photographs add what the maps cannot show, from crowded canal edges to ageing buildings and public spaces that any flood measure will have to work around", o, "Note: photographs were taken by others at different times and only illustrate conditions; they are not a flood survey.", "Wikimedia Commons: Philip Nalangan (CC BY 4.0); siska maria eviline (CC BY 2.0); @centraljawa (CC BY-SA 4.0); Crisco 1492, Midori (CC BY-SA 3.0)")

def p15_options():
    import math
    crit = ["Risk reduced", "Speed", "Cost burden", "Reversibility", "Co-benefits"]
    opts = [("Field survey and monitoring", "Levelling, tide gauges, water mask", [1, 4, 4, 4, 2], "Start now"),
            ("Building and permit rules", "Floor levels, retention, setback", [3, 3, 4, 3, 2], "Start now"),
            ("Drainage maintenance", "Dredging, pumps, gates, power", [3, 4, 3, 2, 2], "Start now"),
            ("Mangrove and pond retention", "Protect water, replant where suited", [2, 2, 3, 3, 4], "Pilot"),
            ("Sea dike and polder upgrades", "Raise and close defences", [4, 1, 1, 1, 2], "Study first"),
            ("Groundwater substitution", "Piped supply to cut extraction", [4, 1, 2, 2, 3], "Study first"),
            ("Guided growth uphill", "Southern sites with runoff limits", [2, 2, 2, 1, 3], "Plan")]
    o = label(M, Y0, 1040, 15, "Screening of seven measures", "fuller circle = more favourable")
    for j, c in enumerate(crit): o += text(M + 312 + j * 120, 220, 120, c, 13.5, C["ink"], 800, "center")
    o += text(M + 914, 220, 126, "Next step", 13.5, C["ink"], 800, "center")
    under = ""; sh = path(f"M{M},246 L{M+1040},246", stroke=C["ink"], sw=1.3)
    for i, (n, d, sc, step) in enumerate(opts):
        y = 254 + i * 68
        if i < 3: under += card(M - 8, y, 1056, 62, 10, .11)
        sh += path(f"M{M},{y+65} L{M+1040},{y+65}", stroke=mix("#ffffff", C["ink"], .12), sw=1)
        o += text(M, y + 10, 320, n, 16, C["ink"], 800) + text(M, y + 35, 320, d, 13, C["mute"], 500)
        for j, v in enumerate(sc):
            cx, cy = M + 372 + j * 120, y + 31
            sh += circle(cx, cy, 15, "#fff", C["a"], 1.8)
            if v == 4: sh += circle(cx, cy, 15, C["a"])
            else:
                a = math.radians(-90 + v * 90); sh += path(f"M{cx},{cy} L{cx},{cy-15} A15,15 0 {1 if v > 2 else 0} 1 {cx+15*math.cos(a):.2f},{cy+15*math.sin(a):.2f} Z", C["a"])
        col = {"Start now": C["a"], "Pilot": "#1d8a6a", "Study first": "#b45309", "Plan": C["mute"]}[step]
        o += text(M + 914, y + 20, 126, step, 15, col, 800, "center")
    o = under + svg(sh) + o
    X = 1128
    o += label(X, Y0, 416, 16, "How the next step is chosen")
    count = {k: sum(o_[3] == k for o_ in opts) for k in ("Start now", "Pilot", "Study first", "Plan")}
    n = lambda k: f"{count[k]} measure{'s' if count[k] > 1 else ''}"
    def ask(y, i, q, col):
        b = box(X, y, 236, 84, f"{edge(col, .7)}background:linear-gradient(150deg,#fff 30%,{mix('#ffffff', col, .1)});border-radius:16px;box-shadow:0 9px 22px rgba(10,25,49,.11)")
        b += box(X + 13, y + 26, 32, 32, f"background:{grad_css(col)};border-radius:50%;box-shadow:0 5px 12px {col}45") + text(X + 13, y + 32, 32, str(i), 14.5, "#fff", 800, "center")
        return b + text(X + 56, y + 21, 170, q, 15, C["ink"], 800, lh=1.4)
    def result(y, h, k, col, ic):
        return node(X + 280, y, 136, h, k, n(k), None, "solid", col)
    def tag(cx, cy, word, col):
        return box(cx - 18, cy - 11, 36, 22, f"{edge(col, .7)}background:#fff;border-radius:11px") + text(cx - 18, cy - 8, 36, word, 11.5, col, 800, "center")
    qs = [("Low cost and easy to reverse?", "Start now", C["a"]), ("Testable at small scale first?", "Pilot", "#1d8a6a"), ("Needs large works or new supply?", "Study first", "#b45309")]
    sh = ""; tags = ""; line = mix(C["ink"], "#ffffff", .28)
    for i, (q, out, col) in enumerate(qs):
        y = 222 + i * 142
        o += ask(y, i + 1, q, col) + result(y + 11, 62, out, col, None)
        sh += elbow([(X + 236, y + 42), (X + 278, y + 42)], col, 3.2, halo=False)
        tags += tag(X + 254, y + 42 - 20, "Yes", col)
        sh += elbow([(X + 118, y + 84), (X + 118, y + 140)], line, 3.2, halo=False)
        tags += tag(X + 148, y + 112, "No", C["mute"])
    o += node(X, 648, 416, 78, "Plan for the long term", f"{n('Plan')}: guided growth uphill", "map", "soft", "#475569") + svg(sh) + tags
    for i, (z, c) in enumerate((("z_port", "Defences and pumps"), ("z_ponds", "Room for water"), ("z_hills", "Higher ground"), ("z_centre", "Urban drainage"))):
        x = M + i * 376
        o += img(z + ".jpg", x, 738, 360, 76)
        o += box(x + 10, 748, len(c) * 7.6 + 24, 26, f"background:{C['dark']}d9;border-radius:13px") + text(x + 22, 753, 0, c, 12.5, "#fff", 700)
    return page(15, 4, "Surveys, permit rules and drainage upkeep should start this year, while sea dikes and new water supply schemes wait until the evidence is good enough to size them", o, "Note: scores are the authors’ judgement and should be tested with stakeholders.", "Authors’ qualitative screening; imagery Sentinel-2 (Copernicus, 2026)")

def p16_roadmap():
    o = label(M, Y0, 1488, 17, "A proposed five-year sequence with decision gates", "for discussion, not an adopted programme")
    x0, cw = M + 200, 257.6
    for i, y in enumerate(("2027", "2028", "2029", "2030", "2031")):
        o += svg(rect(x0 + i * cw + 2, 220, cw - 4, 32, C["dark"] if i == 0 else mix("#ffffff", C["a"], .14), 7)) + text(x0 + i * cw, 226, cw, y, 15, "#fff" if i == 0 else C["ink"], 800, "center")
    tracks = [("Evidence", [(0, 1.2, "Levelling and tide gauges"), (1.2, 2, "Flood model and scenarios"), (3.2, 1.8, "Update every dry season")], C["a"]),
              ("Rules", [(0, 1, "Interim permit rules"), (1, 1.6, "Amend detailed spatial plan"), (2.6, 2.4, "Enforce and audit")], "#1d8a6a"),
              ("Operations", [(0, 5, "Dredging, pumps, gates and backup power, every year")], "#b45309"),
              ("Capital works", [(1.4, 1.4, "Feasibility studies"), (2.9, 2.1, "Phased construction")], C["dark"]),
              ("Communities", [(0, 1.5, "Field mapping with residents"), (1.5, 1.5, "Early warning drills"), (3, 2, "Adaptation micro-grants")], "#7c4dbe")]
    for j, (n, bars_, col) in enumerate(tracks):
        y = 262 + j * 54
        o += text(M, y + 11, 190, n, 16, C["ink"], 800) + svg(path(f"M{M},{y+50} L{W-M},{y+50}", stroke=mix("#ffffff", C["ink"], .1), sw=1))
        for s, d, t in bars_:
            gid = f"g{j}{int(s * 10)}"; o += svg(V.grad(gid, mix(col, "#ffffff", .3), col, vert=False) + rect(x0 + s * cw + 4, y + 7, d * cw - 8, 34, f"url(#{gid})", 17), style="filter:drop-shadow(0 4px 6px rgba(10,25,49,.18))") + text(x0 + s * cw + 8, y + 15, d * cw - 16, t, 14, "#fff", 800, "center")
    g = ""
    for at, t in ((1.0, "Gate 1"), (2.8, "Gate 2")):
        x = x0 + at * cw; g += path(f"M{x},254 L{x},538", stroke=C["h"], sw=2.4, extra="stroke-dasharray='6 5'") + path(f"M{x-10},546 l10,-11 l10,11 l-10,11 z", C["h"])
        o += text(x + 16, 537, 0, t, 14, C["ink"], 800)
    o += svg(g)
    gates = [("Gate 1, early 2028: is the low belt confirmed?", "Amend the plan only after levelled heights replace the global model in priority cells. If they differ widely, redraw the zones."),
             ("Gate 2, late 2029: which works are justified?", "Fund construction only where modelling shows lower water levels without shifting floods to a neighbour.")]
    for i, (h, b) in enumerate(gates): o += stack(M, 580 + i * 122, 720, [(h, b)], size=14.5, head=16, icons=["flag"], boxed=(0,))
    X = 816
    o += label(X, 580, 728, 18, "Indicators to track")
    rows = [["Built-up land below 5 m, km²", f"{ST['ground']['5']['built']:.1f}", "No net increase"], ["Mangrove and wetland, km²", f"{ST['lc']['Mangroves']+ST['lc']['Wetland']:.1f}", "Increase"], ["Water surface, dry season, km²", f"{ST['water_new']:.1f}", "Stable or rising"],
            ["Priority cells surveyed", "0", "Top 20 by 2028"], ["Pumps with backup power", "not counted", "All"], ["Land subsidence, cm a year", "not measured", "Falling"]]
    o += table(X, 618, ["Indicator", "Baseline", "Target"], rows, [380, 160, 188], 28)
    return page(16, 4, "A five-year sequence puts better evidence and interim building rules first, with two clear decision gates to pass before the city commits public money to large defences", o, source="Authors’ proposal; baselines computed from the datasets in this review")

def p17_method():
    o = label(M, Y0, 1488, 19, "From open data to exhibits in five steps")
    steps = [("true_dim", "map", "1. Frame", "A city boundary sets the study area and a 10 m grid."),
             ("false", "satellite", "2. Observe", "Clear Sentinel-2 scenes give colour and water indices."),
             ("landcover", "layers", "3. Classify", "WorldCover 2021 supplies built-up, tree and water."),
             ("elev", "mountain", "4. Measure", "Copernicus DEM, plus a filtered ground estimate."),
             ("exposure", "target", "5. Combine", "Cross land use with height and sum by cell.")]
    sh = ""
    for i, (m, ic, h, b) in enumerate(steps):
        x = M + i * 306
        o += mapimg(m, x, 220, 264) + stack(x, 448, 264, [(h, b)], size=14.5, head=16.5, icons=[ic])
        if i < 4:
            sh += box(x + 262, 302, 46, 46, f"box-sizing:border-box;border:3px solid #fff;border-radius:50%;background:{grad_css(C['h'])};box-shadow:0 8px 18px rgba(10,25,49,.30)",
                      "<svg width='40' height='40'><path d='M10,20 H29 M21,11 L30,20 L21,29' fill='none' stroke='#fff' stroke-width='4.2' stroke-linecap='round' stroke-linejoin='round'/></svg>")
    o += sh
    o += label(M, 562, 920, 20, "Limits that change how to use the results")
    rows = [["Surface model, not terrain", "Roofs and trees raise heights", "Report a range"], ["Heights from 2011–2015", "Later subsidence missed", "Exposure likely higher"],
            ["Land cover from 2021", "New building missed", "May understate built-up"], ["One image per date", "Tide and season uncontrolled", "Change is indicative"],
            ["No hydraulic model", "No depth or duration", "Exposure is not risk"]]
    o += table(M, 602, ["Limitation", "Effect", "For use"], rows, [320, 340, 260], 35, left=True)
    X = 1024
    o += label(X, 562, 520, 21, "Reproduce or adapt it")
    o += stack(X, 602, 520, [("Run it for another city", "Edit boundary and dates in geodata.py; no account needed."),
                             ("Next data to add", "Levelled benchmarks, radar subsidence, tide and flood records."),
                             ("How to cite", "Name each dataset and date, and state the filtering choices.")], gap=16, icons=["globe", "database", "file-text"])
    return page(17, 4, "Every figure in this review can be rebuilt from open data, and each one carries limits that need to be settled before it is used to write or to enforce any planning regulation", o, "Sentinel-2 scenes: S2B_T49MDN_20261014 and S2B_T49MDN_20190713. Ground estimate: grey opening, 15 x 15 window on a 10 m grid.")

PAGES = [p1_cover, p2_summary, p3_area, p4_landcover, p5_elevation, p6_transect, p7_exposure, p8_cells, p9_change, p10_layers, p11_zoom, p12_chain, p13_region, p14_street, p15_options, p16_roadmap, p17_method]

def main():
    a = argparse.ArgumentParser(); a.add_argument("-o", default="out"); a.add_argument("--theme", default="cobalt-civic"); a.add_argument("--pptx"); a.add_argument("--only"); a = a.parse_args()
    C.update(S.theme(a.theme)); S.BASE = pathlib.Path("/")
    only = {int(x) for x in a.only.split(",")} if a.only else None
    css = S.font_css()
    pages = [halaman(f(), W, H, "#fff", css + " .grain{display:none}") for i, f in enumerate(PAGES, 1) if not only or i in only]
    render(pages, a.o, scale=1.5, pptx=a.pptx, nama="consult")

if __name__ == "__main__":
    main()
