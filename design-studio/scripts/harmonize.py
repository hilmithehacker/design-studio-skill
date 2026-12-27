"""Selaraskan warna .pptx ke 3 keluarga hue; gradien jadi gelap-ke-terang satu warna.
  python harmonize.py in.pptx -o out.pptx [--utama 1F6FB8 --pendukung 12857A --sinyal D9584A]
Luminans dipertahankan. Gambar raster tidak diubah. Render dan lihat hasilnya."""
import argparse, colorsys
from pptx import Presentation
from pptx.oxml.ns import qn
def hx(v): return tuple(int(v[i:i+2], 16) / 255 for i in (0, 2, 4))
def lum(c):
    f = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]
def make(fam, Y, s):
    lo, hi = 0., 1.
    for _ in range(30):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if lum(colorsys.hls_to_rgb(fam[0], m, s)) < Y else (lo, m)
    return "%02X%02X%02X" % tuple(round(x * 255) for x in colorsys.hls_to_rgb(fam[0], lo, s))
def run(src, dst, colors, keep=()):
    F = {k: (colorsys.rgb_to_hls(*hx(v))[0], colorsys.rgb_to_hls(*hx(v))[2]) for k, v in zip("btc", colors)}
    keep = {"FFFFFF", "000000", *(k.upper() for k in keep)}
    def fam(v):
        h, l, s = colorsys.rgb_to_hls(*hx(v)); d = h * 360
        return F["b" if 185 <= d < 300 or lum(hx(v)) < .03 else "t" if 70 <= d < 185 else "c"], s
    p = Presentation(src)
    for slide in p.slides:
        done = set()
        for g in slide._element.iter(qn("a:gradFill")):
            st = list(g.iter(qn("a:srgbClr"))); done.update(st)
            live = [x.get("val").upper() for x in st if x.get("val").upper() not in keep]
            if not live: continue
            f, _ = fam(live[0]); Y = sum(lum(hx(x.get("val"))) for x in st) / len(st)
            a, b = (.78, .90) if Y > .6 else (.012, .075) if Y < .05 else (.05, .17)
            for i, x in enumerate(st): x.set("val", make(f, a + (b - a) * i / max(1, len(st) - 1), f[1]))
        for x in slide._element.iter(qn("a:srgbClr")):
            v = x.get("val").upper()
            if x in done or v in keep: continue
            f, s = fam(v); x.set("val", make(f, lum(hx(v)), min(s, f[1])))
    p.save(dst)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("pptx"); a.add_argument("-o", required=True)
    a.add_argument("--utama", default="1F6FB8"); a.add_argument("--pendukung", default="12857A"); a.add_argument("--sinyal", default="D9584A")
    a.add_argument("--keep", nargs="*", default=[]); x = a.parse_args()
    run(x.pptx, x.o, (x.utama, x.pendukung, x.sinyal), x.keep); print(x.o)
