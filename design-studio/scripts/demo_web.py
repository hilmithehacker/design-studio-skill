"""Contoh gaya editorial kaya (HTML -> PNG + PPTX teks bisa diedit). Isi hanya contoh.
python3 demo_web.py -o keluar/ [--foto foto.jpg]
"""
import argparse
from PIL import Image
from web_render import render, halaman
from web_fx import uri, duotone, tajam, kontur, titik

a = argparse.ArgumentParser(); a.add_argument("-o", default="keluar"); a.add_argument("--foto"); a = a.parse_args()
if a.foto: foto = Image.open(a.foto).convert("RGB")
else:  # pengganti foto: tekstur buatan
    foto = Image.merge("RGB", [Image.effect_noise((600, 750), s).resize((1200, 1500)) for s in (40, 60, 80)])
NAVY, COR, L = "#0A2342", "#C0462F", "#FF9C7E"
def box(x, y, w, h, s="", isi=""): return f"<div class='a' style='left:{x}px;top:{y}px;width:{w}px;height:{h}px;{s}'>{isi}</div>"
def tx(x, y, s, size, c, b=500, w=None, st="", cls=""):
    ws = f"width:{w}px" if w else "white-space:pre"
    return f"<div class='a t {cls}' style='left:{x}px;top:{y}px;{ws};font-size:{size}px;color:{c};font-weight:{b};line-height:1.3;{st}'>{s}</div>"
def img(im, x, y, w, h, s=""): return box(x, y, w, h, "overflow:hidden;" + s, f"<img class='cover' src='{uri(im)}'>")

W, H = 1080, 1350
# 1: sampul foto duotone + gradien dua arah + campuran huruf + polaroid
o = img(duotone(foto, "#04152E", "#8DB4DA"), 0, 0, W, H)
o += box(0, 0, W, H, "background:linear-gradient(180deg,rgba(4,18,40,.92),rgba(4,18,40,.15) 55%,rgba(4,18,40,.96) 92%)")
o += box(0, 0, W, H, "background:linear-gradient(75deg,rgba(192,70,47,.55),rgba(192,70,47,0) 42%)")
o += "<div class='a num' style='right:-10px;top:920px;font-size:260px;color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.3)'>KATA</div>"
o += tx(62, 100, "Kalimat pembuka,", 90, "#fff", 800, st="letter-spacing:-3px") + tx(62, 214, "penekanan.", 104, L, 800, st="letter-spacing:-3px")
for x, y, rot in ((96, 520, -7), (570, 600, 6)):
    kartu = img(tajam(foto), 14, 14, 308, 308) + tx(0, 334, "keterangan", 30, NAVY, 700, 336, "text-align:center", "hand")
    o += box(x, y, 336, 384, f"background:#fff;transform:rotate({rot}deg);box-shadow:0 26px 50px rgba(2,12,28,.55)", kartu.replace("class='a t ", "class='a "))
o += box(62, 1070, 600, 80, "background:#fff;transform:rotate(-1.2deg)") + tx(84, 1080, "Pertanyaan kunci?", 48, NAVY, 800)
o += tx(64, 1178, "Satu atau dua kalimat yang menjelaskan isi unggahan.", 24, "#DCE7F3")
p1 = halaman(o, W, H, NAVY)
# 2: daftar kartu bertumpuk di atas warna bergradien + kontur
o = box(0, 0, W, H, "background:linear-gradient(165deg,#8E2A18,#C0462F 30%,#0A2342 68%,#061529)") + kontur(W, H, "#fff", .13, 22, 11, 1040, 190)
o += tx(60, 110, "Sebelum memutuskan,", 68, "#fff", 800) + tx(60, 190, "cek lima hal ini.", 68, "#FFDD99", 800, st="letter-spacing:-2px")
for i in range(5):
    y, dx = 340 + i * 160, i % 2 * 34
    o += box(60 + dx, y, 926, 136, "background:rgba(255,255,255,.96);border-radius:26px;box-shadow:0 18px 34px rgba(3,10,24,.35)")
    o += box(84 + dx, y + 26, 84, 84, f"border-radius:22px;background:linear-gradient(135deg,{COR},{NAVY})") + tx(84 + dx, y + 34, str(i + 1), 46, "#fff", 400, 84, "text-align:center", "num")
    o += tx(194 + dx, y + 28, f"Butir pemeriksaan {i+1}", 30, NAVY, 800) + tx(194 + dx, y + 76, "Penjelasan satu kalimat yang bisa langsung dikerjakan.", 19, "#4F5F75")
p2 = halaman(o, W, H, NAVY)
# 3: angka besar, foto terpotong miring, panel gelap
o = box(0, 0, W, H, "background:linear-gradient(200deg,#fff,#F7F2E9 45%,#E9DFCF)") + titik(830, 90, 14, 9, "#1D5C96", 15, 2.2, .3)
o += tx(60, 100, "Judul yang menjawab", 66, NAVY, 800) + tx(60, 180, "satu pertanyaan", 66, COR, 800, st="letter-spacing:-2px")
o += img(duotone(foto, NAVY, "#D7E6F5"), 0, 320, W, 560, "clip-path:polygon(0 12%,100% 0,100% 88%,0 100%)")
o += box(60, 900, 470, 340, f"border-radius:30px;background:linear-gradient(140deg,{COR},#8E2A18);box-shadow:0 22px 40px rgba(142,42,24,.35)")
o += tx(94, 910, "00%", 140, "#fff", 400, cls="num") + tx(94, 1110, "penjelasan angka utama,\nberikut satuannya", 22, "#fff", 600)
for i in range(4):
    y = 912 + i * 82
    o += tx(564, y, f"Kategori {i+1}", 22, NAVY, 700) + box(564, y + 40, 456, 9, "background:#DDD3C2;border-radius:9px")
    o += box(564, y + 40, 456 - i * 95, 9, "background:linear-gradient(90deg,#0A2342,#1D5C96);border-radius:9px")
p3 = halaman(o, W, H)
render([p1, p2, p3], a.o, scale=2, pptx=f"{a.o}/contoh_web.pptx", nama="web")
