"""Peta berbasemap dengan gaya seragam: bingkai sama, batas administrasi bertingkat, label halo putih,
utara dan skala tanpa kotak. Semua peta satu set memakai batas dan ukuran yang sama sehingga skalanya sama.

    python peta_dasar.py spec.json -o peta/

spec.json:
{"boundary": "kelurahan.geojson", "group_field": "KECAMATAN", "size": [480, 408],
 "maps": [{"name": "admin"},
          {"name": "genangan", "layers": [{"file": "rob.geojson", "color": "#1F6FB2", "alpha": 190}]},
          {"name": "kelas", "layers": [{"file": "znt.geojson", "field": "kelas",
                                        "colors": {"1": "#FFF0A8", "2": "#FEB24C"}, "alpha": 200}]},
          {"name": "titik", "points": {"file": "titik.geojson", "color": "#10356B"}}]}
Semua GeoJSON dalam EPSG:4326. Perlu: pillow, shapely, pyproj.
"""
import argparse, hashlib, json, math, tempfile, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from shapely.geometry import shape
from shapely import transform
from shapely.ops import unary_union
import numpy as np

ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/{}/MapServer/tile/{{z}}/{{y}}/{{x}}"
BASEMAPS = {"topo": ESRI.format("World_Topo_Map"), "gray": ESRI.format("Canvas/World_Light_Gray_Base"),
            "imagery": ESRI.format("World_Imagery")}
CREDIT = {"topo": "Esri World Topographic Map", "gray": "Esri Light Gray Canvas", "imagery": "Esri World Imagery"}
R = 20037508.342789244
T3857 = Transformer.from_crs(4326, 3857, always_xy=True).transform
FONT = Path(__file__).resolve().parent.parent / "assets" / "fonts"


def load(path):
    out = []
    for f in json.load(open(path, encoding="utf-8"))["features"]:
        g = transform(shape(f["geometry"]), lambda c: np.column_stack(T3857(c[:, 0], c[:, 1])))
        out.append((g.buffer(0) if "Polygon" in g.geom_type else g, f.get("properties") or {}))
    return out


def font(px):
    for p in [FONT / "PlusJakartaSans.ttf", Path.home() / ".local/share/fonts/PlusJakartaSans.ttf",
              Path("C:/Windows/Fonts/segoeuib.ttf"), Path("C:/Windows/Fonts/arialbd.ttf"),
              Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]:
        if p.exists():
            f = ImageFont.truetype(str(p), int(px))
            try:
                f.set_variation_by_name("ExtraBold")
            except Exception:
                pass
            return f
    return ImageFont.load_default(size=int(px))


def tile(url, z, x, y):
    cache = Path(tempfile.gettempdir()) / "peta_dasar_tiles"
    cache.mkdir(exist_ok=True)
    p = cache / f"{hashlib.md5(url.encode()).hexdigest()[:8]}_{z}_{x}_{y}"
    if not p.exists():
        req = urllib.request.Request(url.format(z=z, x=x, y=y), headers={"User-Agent": "peta-dasar/1.0"})
        p.write_bytes(urllib.request.urlopen(req, timeout=40).read())
    return Image.open(p).convert("RGB")


def polys(g):
    if g.is_empty:
        return
    if g.geom_type == "Polygon":
        yield g
    elif hasattr(g, "geoms"):
        for q in g.geoms:
            yield from polys(q)


def render(city, units, groups, m, size, base, pad, out, base_dir):
    """size = ukuran peta dalam satuan slide; gambar keluar 2x, digambar 4x lalu diperkecil."""
    w, h = size
    a, b, c, d = city.bounds
    cx, cy = (a + c) / 2, (b + d) / 2
    gh = (d - b) * (1 + pad)
    gw = gh * w / h
    if gw < (c - a) * (1 + pad):
        gw = (c - a) * (1 + pad)
        gh = gw * h / w
    x0, y1 = cx - gw / 2, cy + gh / 2
    f = 4
    W, H = w * f, h * f
    k = W / gw
    z = min(17, max(1, round(math.log2(2 * R / 256 / (gw / (w * 2))))))
    t = 2 * R / 2 ** z
    i0, i1 = int((x0 + R) // t), int((x0 + gw + R) // t)
    j0, j1 = int((R - y1) // t), int((R - y1 + gh) // t)
    url = BASEMAPS[m.get("basemap", base)]
    mos = Image.new("RGB", ((i1 - i0 + 1) * 256, (j1 - j0 + 1) * 256))
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            mos.paste(tile(url, z, i, j).resize((256, 256)), ((i - i0) * 256, (j - j0) * 256))
    px = 256 / t
    ox, oy = (x0 + R) * px - i0 * 256, (R - y1) * px - j0 * 256
    im = mos.resize((W, H), Image.LANCZOS, box=(ox, oy, ox + gw * px, oy + gh * px)).convert("RGBA")
    P = lambda cs: [((p[0] - x0) * k, (y1 - p[1]) * k) for p in cs]

    def fill(g, color, alpha):
        mask = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(mask)
        for p in polys(g):
            dr.polygon(P(p.exterior.coords), fill=alpha)
            for r in p.interiors:
                dr.polygon(P(r.coords), fill=0)
        lay = Image.new("RGBA", (W, H), color)
        lay.putalpha(mask)
        im.alpha_composite(lay)

    def line(g, color, lw):
        dr = ImageDraw.Draw(im)
        for p in polys(g):
            dr.line(P(p.exterior.coords), fill=color, width=int(lw * f), joint="curve")

    for layer in m.get("layers", []):
        for g, props in load(base_dir / layer["file"]):
            color = layer.get("color") or layer["colors"].get(str(props.get(layer["field"])))
            if color:
                fill(g.intersection(city), color, layer.get("alpha", 180))
    for g in units:
        line(g, "#5F6773", .75)
    for g in groups.values():
        line(g, "#FFFFFF", 2.25)
        line(g, "#374151", 1.25)
    line(city, "#FFFFFF", 3.5)
    line(city, "#111827", 2)
    dr = ImageDraw.Draw(im)
    if "points" in m:
        r = m["points"].get("radius", 1.7) * f
        for g, _ in load(base_dir / m["points"]["file"]):
            u, v = (g.x - x0) * k, (y1 - g.y) * k
            dr.ellipse((u - r, v - r, u + r, v + r), fill=m["points"].get("color", "#10356B"),
                       outline="#FFFFFF", width=2)

    def text(u, v, s, n):
        dr.text((u, v), s, font=font(n * f), fill="#111827", anchor="mm",
                stroke_width=int(2.6 * f), stroke_fill="#FFFFFF")

    for name, g in groups.items():
        q = g.representative_point()
        text((q.x - x0) * k, (y1 - q.y) * k, name, 16.5 if w < 520 else 18)
    nx, ny = W - 28 * f, 14 * f
    arrow = [(nx, ny), (nx + 9 * f, ny + 24 * f), (nx, ny + 18 * f), (nx - 9 * f, ny + 24 * f)]
    dr.line(arrow + [arrow[0]], fill="#FFFFFF", width=4 * f, joint="curve")
    dr.polygon(arrow, fill="#111827")
    text(nx, ny + 36 * f, "U", 14)
    # skala: panjang "bulat" terbesar di bawah seperempat lebar peta
    true_w = gw * math.cos(math.atan(math.sinh(cy / 6378137)))
    km = max([v for v in (.1, .2, .5, 1, 2, 5, 10, 20, 50, 100, 200, 500) if v * 1000 <= true_w / 4] or [.1])
    L = km * 1000 / true_w * W
    x, y = 16 * f, H - 18 * f
    dr.rectangle((x - 2 * f, y - 2 * f, x + L + 2 * f, y + 6 * f), fill="#FFFFFF")
    dr.rectangle((x, y, x + L / 2, y + 4 * f), fill="#111827")
    dr.rectangle((x + L / 2, y, x + L, y + 4 * f), fill="#9CA3AF")
    for pos, label in [(0, "0"), (.5, f"{km / 2:g}"), (1, f"{km:g} km")]:
        text(x + L * pos + (3 * f if pos == 0 else 0), y - 13 * f, label, 13)
    im.convert("RGB").resize((w * 2, h * 2), Image.LANCZOS).save(out, quality=92)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("-o", "--out", default="peta")
    args = ap.parse_args()
    spec = json.load(open(args.spec, encoding="utf-8"))
    base_dir = Path(args.spec).resolve().parent
    feats = load(base_dir / spec["boundary"])
    units = [g for g, _ in feats]
    city = unary_union(units).buffer(15).buffer(-15)
    groups = {}
    if spec.get("group_field"):
        for g, p in feats:
            groups.setdefault(str(p[spec["group_field"]]), []).append(g)
        groups = {n: unary_union(v).buffer(8).buffer(-8) for n, v in groups.items()}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for m in spec["maps"]:
        base = spec.get("basemap", "topo")
        dst = out / f"{m['name']}.jpg"
        render(city, units, groups, m, spec.get("size", [480, 408]), base, spec.get("pad", .07), dst, base_dir)
        print(dst, "| sumber peta dasar:", CREDIT[m.get("basemap", base)])


if __name__ == "__main__":
    main()
