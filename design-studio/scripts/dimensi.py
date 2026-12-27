"""Beri kedalaman pada PPTX yang flat (dari alat apa pun): gradien satu warna + bayangan lembut.
python dimensi.py masuk.pptx -o keluar.pptx
Bentuk berwarna pekat diberi gradien gelap->asli; kartu putih/muda diberi bayangan. Teks, foto, tabel, chart tidak diubah."""
import argparse, colorsys
from pptx import Presentation
from pptx.enum.dml import MSO_FILL
import fx

def walk(shapes):
    for s in shapes:
        if s.shape_type == 6: yield from walk(s.shapes)
        else: yield s

def main():
    a = argparse.ArgumentParser(); a.add_argument("src"); a.add_argument("-o", "--out", required=True); o = a.parse_args()
    p = Presentation(o.src); W, H = p.slide_width, p.slide_height; ng = ns = 0
    for slide in p.slides:
        for s in walk(slide.shapes):
            try:
                if s.fill.type != MSO_FILL.SOLID: continue
                v = str(s.fill.fore_color.rgb); w, h = s.width, s.height
            except (AttributeError, TypeError, ValueError): continue
            if w * h > W * H * .85 or s._element.find('.//{*}alpha') is not None: continue  # latar penuh, transparan
            hu, l, sat = colorsys.rgb_to_hls(*(int(v[i:i+2], 16) / 255 for i in (0, 2, 4)))
            big = w > 914400 * 1.4 and h > 914400 * .7
            if l < .6 and (sat > .25 or l < .25) and min(w, h) > 914400 * .12:
                dark = colorsys.hls_to_rgb(hu, l * .62, sat)
                fx.grad(s, ["#%02X%02X%02X" % tuple(round(c * 255) for c in dark), "#" + v], 0 if w >= h else 90); ng += 1
                if big: fx.shadow(s, "#12233B", .22, 16, 5); ns += 1
            elif l > .9 and big and w * h < W * H * .5:
                fx.shadow(s, "#12233B", .12, 18, 5); ns += 1
    p.save(o.out); print(f"{o.out}: {ng} gradien, {ns} bayangan")

if __name__ == "__main__": main()
