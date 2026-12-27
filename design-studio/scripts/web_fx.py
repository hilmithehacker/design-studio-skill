"""Bahan visual untuk halaman web: efek foto, peta SVG dari GeoJSON, citra sejajar peta, ornamen."""
import base64, io, math, random
from PIL import Image, ImageEnhance

def uri(img, q=88):
    b = io.BytesIO()
    if img.mode == "RGBA": img.save(b, "PNG"); m = "png"
    else: img.convert("RGB").save(b, "JPEG", quality=q); m = "jpeg"
    return f"data:image/{m};base64," + base64.b64encode(b.getvalue()).decode()

def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def duotone(img, gelap, terang, tengah=None, kontras=1.25):
    """Foto diwarnai ulang: bayangan = gelap, sorot = terang (opsional warna tengah)."""
    g = ImageEnhance.Contrast(img.convert("L")).enhance(kontras)
    stops = [hexrgb(gelap)] + ([hexrgb(tengah)] if tengah else []) + [hexrgb(terang)]
    lut = []
    for ch in range(3):
        for v in range(256):
            t = v / 255 * (len(stops) - 1); i = min(int(t), len(stops) - 2); f = t - i
            lut.append(round(stops[i][ch] * (1 - f) + stops[i + 1][ch] * f))
    return Image.merge("RGB", (g, g, g)).point(lut)

def tajam(img, warna=1.25, kontras=1.12):
    return ImageEnhance.Sharpness(ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(warna)).enhance(kontras)).enhance(1.5)

class Peta:
    """Proyeksi sederhana lon/lat ke piksel (cukup untuk wilayah kota)."""
    def __init__(s, bbox, w, h):
        a, b, c, d = bbox; k = math.cos(math.radians((b + d) / 2))
        sk = min(w / ((c - a) * k), h / (d - b))
        s.kx, s.ky, s.w, s.h = sk * k, sk, w, h
        s.lon0 = (a + c) / 2 - w / 2 / s.kx; s.lat0 = (b + d) / 2 + h / 2 / s.ky
    def xy(s, lon, lat): return ((lon - s.lon0) * s.kx, (s.lat0 - lat) * s.ky)
    def lonlat(s, x, y): return (s.lon0 + x / s.kx, s.lat0 - y / s.ky)
    def bbox(s, x, y, w, h):
        a, d = s.lonlat(x, y); c, b = s.lonlat(x + w, y + h); return (a, b, c, d)
    def path(s, g, tol=.6):
        """Path SVG dari geometri shapely."""
        if g.is_empty: return ""
        if hasattr(g, "geoms"): return "".join(s.path(x, tol) for x in g.geoms)
        g = g.simplify(tol / s.kx)
        def seq(cs): return "M" + "L".join("%.1f %.1f" % s.xy(*c[:2]) for c in cs)
        if g.geom_type == "Polygon":
            return seq(g.exterior.coords) + "Z" + "".join(seq(i.coords) + "Z" for i in g.interiors)
        return seq(g.coords)
    def skala_px(s, km): return km / 111.32 * s.ky
    def citra(s, png, meta, skala=2):
        """Potongan citra (dari satelit.py) yang persis sejajar dengan peta ini."""
        import numpy as np, cv2
        from pyproj import Transformer
        W, H = int(s.w * skala), int(s.h * skala)
        xs, ys = np.meshgrid((np.arange(W) + .5) / skala, (np.arange(H) + .5) / skala)
        lon, lat = s.lon0 + xs / s.kx, s.lat0 - ys / s.ky
        E, N = Transformer.from_crs(4326, meta["crs"], always_xy=True).transform(lon, lat)
        a, _, c, _, e, f = meta["transform"]
        mx, my = ((E - c) / a).astype("float32"), ((N - f) / e).astype("float32")
        src = np.array(Image.open(png).convert("RGB"))
        return Image.fromarray(cv2.remap(src, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT))

def kontur(w, h, warna="#ffffff", opas=.14, n=14, seed=3, cx=None, cy=None, jarak=34):
    """Garis kontur dekoratif (ornamen topografi, bukan data elevasi)."""
    r = random.Random(seed); cx = w * .8 if cx is None else cx; cy = h * .2 if cy is None else cy
    f = [(r.uniform(2, 5), r.uniform(0, 6.3), r.uniform(.05, .13)) for _ in range(3)]
    out = []
    for i in range(1, n + 1):
        pts = []
        for k in range(121):
            t = k / 120 * 2 * math.pi
            rr = i * jarak * (1 + sum(a * math.sin(round(q) * t + p + i * .11) for q, p, a in f))
            pts.append("%.1f %.1f" % (cx + rr * math.cos(t), cy + rr * .78 * math.sin(t)))
        out.append(f"<path d='M{'L'.join(pts)}Z' fill='none' stroke='{warna}' stroke-width='1.2'/>")
    return f"<svg class='a' style='left:0;top:0;opacity:{opas}' width='{w}' height='{h}'>{''.join(out)}</svg>"

def titik(x, y, nx, ny, warna, jarak=13, r=2, opas=.5):
    c = "".join(f"<circle cx='{i*jarak+r}' cy='{j*jarak+r}' r='{r}'/>" for i in range(nx) for j in range(ny))
    return f"<svg class='a' style='left:{x}px;top:{y}px;opacity:{opas}' width='{nx*jarak}' height='{ny*jarak}' fill='{warna}'>{c}</svg>"
