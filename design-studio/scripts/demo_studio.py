"""Contoh komponen studio dengan data penanda (ganti dengan data asli).
python demo_studio.py [--foto foto.jpg] -o demo.pptx   (4 halaman 16:9)"""
import argparse, random
from PIL import Image, ImageDraw
import studio as S
from canvas import Canvas
import themes

NAVY, BLUE, COR, W, MUT, INK = "#0A2342", "#1D5C96", "#C0462F", "#FFFFFF", "#4F5F75", "#12233B"

def penanda():
    r = random.Random(3); im = Image.new("RGB", (1600, 1000), "#55705F"); d = ImageDraw.Draw(im)
    for _ in range(1400):
        x, y = r.randrange(1600), r.randrange(1000); d.rectangle([x, y, x + r.randrange(8, 34), y + r.randrange(8, 24)],
            fill=r.choice(["#8E6F63", "#A9887A", "#3F5C48", "#6C8A72", "#C9C4BA"]))
    d.polygon([(0, 0), (1600, 0), (1600, 180), (0, 340)], fill="#2F6275")
    return im

def buat(foto, keluar):
    th = dict(themes.load("cobalt-civic"), head="Plus Jakarta Sans", body="Plus Jakarta Sans")
    c = Canvas(th, "16:9")
    src = Image.open(foto).convert("RGB") if foto else penanda()
    sw, sh = src.size
    def crop(fx, fy, f=.25):
        s = int(min(sw, sh) * f); return src.crop((int(sw * fx - s / 2), int(sh * fy - s / 2), int(sw * fx + s / 2), int(sh * fy + s / 2)))
    # 1 carousel/sampul dokumenter
    c.new_page(NAVY)
    S.latar(c, src, stops=((0, .94), (.45, .7), (1, .1)), arah="h")
    S.judul_sorot(c, .6, 1.2, [("Judul kail", None), ("dua sampai tiga", COR), ("baris pendek", BLUE)], 42)
    S.polaroid(c, crop(.3, .6), 8.0, 1.3, 2.4, 2.8, "Lokasi A", -6)
    S.polaroid(c, crop(.7, .65), 10.4, 3.2, 2.4, 2.8, "Lokasi B", 5)
    c.text(.6, 6.7, 9, .3, "Foto/citra contoh: ganti dengan sumber asli dan kreditnya", 10, "#D6E4F5")
    # 2 peta komik
    c.new_page(W)
    S.pasang(c, S.nada(S.potong(src, c.W, c.H), "#7F9AB2", "#C9D6E0", W, .86, .7), 0, 0, c.W, c.H)
    S.lapis(c, 0, 0, c.W, 1.8, [(0, .96), (1, 0)], W)
    c.text(.5, .3, 9, .6, "Judul peta berupa pertanyaan atau temuan", 28, NAVY, True, True)
    for i, (t, p, pos, sisi) in enumerate((("Titik 1", (5.0, 3.8), (1.4, 3.0), "kanan"), ("Titik 2", (8.2, 3.2), (11.9, 2.4), "kiri"),
                                           ("Titik 3", (7.6, 5.0), (11.9, 5.6), "kiri"))):
        S.sisipan(c, crop(.25 + .25 * i, .6, .18), pos[0], pos[1], .75, p, t, "Satu kalimat: apa yang terlihat di sini.", 2.0, sisi,
                  COR if i == 1 else BLUE, nomor=i + 1)
    S.balon(c, 3.4, 5.6, 2.8, .9, "Komentar pendek berisi pengamatan.", (5.2, 4.2))
    # 3 radial
    c.new_page("#F6F9FC")
    c.text(.5, .3, 9, .6, "Kerangka pikir: faktor, cara, hasil", 28, NAVY, True, True)
    cx, cy, R = c.W / 2, 4.2, 1.9
    S.foto_bulat(c, src, cx, cy, R, W, 5)
    S.cincin(c, cx, cy, R + .3, [(162, 270, BLUE), (270, 375, NAVY), (15, 162, COR)], .16, 4)
    S.simpul(c, cx, cy, R + .32, [(212, "Faktor 1", "Penjelasan singkat.", BLUE), (180, "Faktor 2", "Penjelasan singkat.", BLUE),
                                  (148, "Risiko", "Penjelasan singkat.", COR), (328, "Cara 1", "Penjelasan singkat.", NAVY),
                                  (0, "Cara 2", "Penjelasan singkat.", NAVY), (32, "Hasil", "Penjelasan singkat.", COR)], .9, tw=2.2)
    # 4 isometrik
    c.new_page(W)
    c.text(.5, .35, 7, .55, "Alur kerja enam tahap", 28, NAVY, True, True)
    x0, y0, x1, y1 = 1.3, 5.35, 11.9, 2.95
    p = S.alur_iso(c, x0, y0, x1, y1, [("database", .45), ("check", .45), ("layers", .7), ("network", .95),
                                       ("shield-check", .7), ("map", 1.1)], (BLUE, NAVY), u=.72)
    for i, (tx, ty) in enumerate(p):
        atas = i % 2 == 0; w, h = 2.3, 1.15; bx = min(max(tx - w / 2, .3), c.W - w - .3)
        dasar = y0 + (y1 - y0) * i / 5; by = ty - h - .65 if atas else dasar + 1.05
        c.line(tx, ty - .05 if atas else dasar + .62, tx, by + h if atas else by, "#9FB3C8", 1, True)
        S.kartu_tahap(c, bx, by, w, h, i + 1, f"Tahap {i + 1}", "Apa yang dikerjakan dan keluarannya.",
                      COR if i == 5 else (BLUE if atas else NAVY))
    c.save(keluar); print(keluar, c.warn)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--foto"); a.add_argument("-o", default="demo_studio.pptx")
    n = a.parse_args(); buat(n.foto, n.o)
