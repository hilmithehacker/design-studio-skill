"""Komponen 'studio': latar foto bergradasi, peta komik, carousel, diagram radial, infografis proses.
Semua bekerja di atas canvas.Canvas (hasil bisa diedit di PowerPoint). Lihat references/20_styles_from_references.md
dan contoh siap jalan scripts/demo_studio.py. Satuan inci; ukuran huruf pt basis 16:9."""
import io, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from canvas import EMU, mix, measure

W = "#FFFFFF"

# ---------------- foto ----------------
def _buka(src):
    im = src if isinstance(src, Image.Image) else Image.open(src)
    return ImageOps.exif_transpose(im).convert("RGB")

def potong(src, w, h, fokus=(.5, .5), dpi=170):
    """potong foto sesuai rasio w:h (inci) dengan titik fokus 0..1"""
    return ImageOps.fit(_buka(src), (int(w * dpi), int(h * dpi)), Image.LANCZOS, centering=fokus)

def nada(im, gelap="#0A2342", tengah="#2B6597", terang="#D7E8F6", kuat=.45, gamma=.85):
    """satukan warna foto dengan palet: campuran foto asli dan duotone tiga titik"""
    a = (np.asarray(im, np.float32) / 255) ** gamma
    l = (a * [.299, .587, .114]).sum(2)[..., None]
    g, m, t = (np.array([int(c[i:i+2], 16) for i in (1, 3, 5)]) / 255 for c in (gelap, tengah, terang))
    duo = np.where(l < .5, g + (m - g) * l * 2, m + (t - m) * (l - .5) * 2)
    return Image.fromarray((np.clip(a * (1 - kuat) + duo * kuat, 0, 1) * 255).astype(np.uint8))

def pasang(c, im, x, y, w, h, bentuk=None, jpg=True):
    """tempel gambar PIL (alpha dipertahankan bila jpg=False). bentuk: ellipse, hexagon, roundRect, ..."""
    b = io.BytesIO()
    if jpg and im.mode == "RGB": im.save(b, "JPEG", quality=90)
    else: im.save(b, "PNG")
    b.seek(0)
    p = c.sh.add_picture(b, *(int(v * EMU) for v in (x, y, w, h)))
    if bentuk: p._element.spPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}prstGeom").set("prst", bentuk)
    return p

def lapis(c, x, y, w, h, stops, warna="#08162C", arah="v", dpi=110):
    """lapisan gradasi transparan yang halus. stops = [(posisi 0..1, opasitas 0..1), ...]"""
    px, py = int(w * dpi), int(h * dpi); n = py if arah == "v" else px
    t = np.linspace(0, 1, n); al = np.full(n, float(stops[-1][1]))
    al[t <= stops[0][0]] = stops[0][1]
    for (p0, a0), (p1, a1) in zip(stops, stops[1:]):
        m = (t >= p0) & (t <= p1); s = (t[m] - p0) / max(p1 - p0, 1e-6); al[m] = a0 + (a1 - a0) * s * s * (3 - 2 * s)
    a = al[:, None] * np.ones((1, px)) if arah == "v" else np.ones((py, 1)) * al[None, :]
    a = a * 255 + np.random.default_rng(1).uniform(-.8, .8, a.shape)          # dither agar tidak bergaris
    o = np.zeros((py, px, 4), np.uint8); o[..., :3] = [int(warna[i:i+2], 16) for i in (1, 3, 5)]; o[..., 3] = np.clip(a, 0, 255)
    return pasang(c, Image.fromarray(o), x, y, w, h, jpg=False)

def latar(c, src, x=0, y=0, w=None, h=None, stops=((0, .9), (.45, .2), (1, .9)), warna="#08162C",
          kuat=.45, fokus=(.5, .5), arah="v"):
    """foto penuh + nada + gradasi: dua gambar terpisah sehingga foto mudah diganti"""
    w, h = w or c.W, h or c.H
    pasang(c, nada(potong(src, w, h, fokus), kuat=kuat), x, y, w, h)
    lapis(c, x, y, w, h, stops, warna, arah)

def foto_bulat(c, src, cx, cy, r, garis=W, tebal=3, fokus=(.5, .5)):
    pasang(c, potong(src, 2 * r, 2 * r, fokus, 220), cx - r, cy - r, 2 * r, 2 * r, "ellipse")
    c.oval(cx, cy, r, line=garis, lw=tebal)

def polaroid(c, src, x, y, w, h, teks="", sudut=-4, ink="#17233B"):
    """foto bingkai putih sedikit miring (dokumenter/kolase)"""
    pad, bawah = .09, .38 if teks else .09
    im = potong(src, w - 2 * pad, h - pad - bawah, dpi=200)
    bg = Image.new("RGB", (int(w * 200), int(h * 200)), W); bg.paste(im, (int(pad * 200), int(pad * 200)))
    p = pasang(c, bg, x, y, w, h); p.rotation = sudut
    if teks:
        a = math.radians(sudut); d = h / 2 - bawah / 2
        cx, cy = x + w / 2 - d * math.sin(a), y + h / 2 + d * math.cos(a)
        c.text(cx - w / 2, cy - .15, w, .3, teks, 11, ink, align="c", valign="m")
        c.sh[len(c.sh) - 1].rotation = sudut

# ---------------- bidang dan motif ----------------
def gelombang(c, y, warna, amp=.35, bawah=True, fase=0.0, alpha=None, x=0, w=None):
    """pembatas lengkung antara foto dan bidang warna"""
    w = w or c.W
    pts = [(x + w * i / 60, y + amp * math.sin(i / 60 * math.pi * 1.6 + fase)) for i in range(61)]
    ujung = c.H if bawah else 0
    return c.poly(pts + [(x + w, ujung), (x, ujung)], fill=warna, alpha=alpha)

def pita(c, titik, tebal, warna, alpha=None):
    """pita zig-zag di belakang subjek; titik = garis tengah"""
    atas = [(x, y - tebal / 2) for x, y in titik]; bwh = [(x, y + tebal / 2) for x, y in titik]
    return c.poly(atas + bwh[::-1], fill=warna, alpha=alpha)

def segi_enam(c, cx, cy, r, warna, lw=9, alpha=None):
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    return c.poly(pts, line=warna, lw=lw)

def ikon_raksasa(c, nama, x, y, s, warna=W, lw=3.5):
    """ikon garis tipis sangat besar sebagai motif sampul (pakai ikon yang sesuai subjek)"""
    c.icon(nama, x, y, s, warna, lw)

# ---------------- teks ----------------
def judul_sorot(c, x, y, baris, size=34, ink=W, head=True, jarak=.06, rata="l"):
    """judul bersorot per baris. baris = [(teks, warna_sorot_atau_None, warna_teks_opsional), ...]"""
    s = size * c.k; h = s * 1.38 / 72
    for i, b in enumerate(baris):
        teks, hl = b[0], b[1]; col = b[2] if len(b) > 2 else ink
        lw = measure(teks, c.t["head" if head else "body"], int(s), True) * 1.02 + .22
        xx = x - lw / 2 if rata == "c" else x
        yy = y + i * (h + jarak)
        if hl: c.rect(xx, yy, lw, h, fill=hl)
        c.text(xx + .1, yy, lw + .3, h, teks, size, col, True, head, "l", "m", fit=False)
    return y + len(baris) * (h + jarak)

# ---------------- penunjuk ----------------
def siku(c, titik, warna="#56657C", lw=1.2, putus=False, dot=.055):
    """garis penunjuk bersiku; titik terakhir = lokasi yang ditunjuk"""
    for (a, b) in zip(titik, titik[1:]): c.line(*a, *b, warna, lw, putus)
    px, py = titik[-1]; c.oval(px, py, dot, fill=warna, line=W, lw=1.2)

def pin(c, cx, cy, n, warna="#0A2342", r=.22, size=12):
    c.oval(cx, cy, r, fill=warna, line=W, lw=2)
    c.text(cx - r, cy - r, 2 * r, 2 * r, str(n), size, W, True, True, "c", "m", fit=False)

def balon(c, x, y, w, h, teks, sasaran, garis="#17233B", isi=W, size=13, ink="#17233B"):
    """balon ucapan komik dengan ekor mengarah ke sasaran"""
    tx, ty = sasaran; cx, cy = x + w / 2, y + h / 2
    if abs(ty - cy) / h > abs(tx - cx) / w:
        e = y + h if ty > cy else y; a = min(max(tx, x + .35), x + w - .35)
        kaki = [(a - .16, e), (a + .16, e)]; dalam = -.04 if ty > cy else .04
    else:
        e = x + w if tx > cx else x; a = min(max(ty, y + .25), y + h - .25)
        kaki = [(e, a - .13), (e, a + .13)]; dalam = None
    c.rect(x, y, w, h, fill=isi, r=.2, line=garis, lw=1.8)
    c.poly([kaki[0], sasaran, kaki[1]], fill=isi, line=garis, lw=1.8, closed=False)
    tutup = [(kaki[0][0], kaki[0][1] + dalam), (kaki[1][0], kaki[1][1] + dalam)] if dalam is not None else \
            [(kaki[0][0] + (-.04 if tx > cx else .04), kaki[0][1]), (kaki[1][0] + (-.04 if tx > cx else .04), kaki[1][1])]
    c.poly([kaki[0], tutup[0], tutup[1], kaki[1]], fill=isi)
    c.text(x + .12, y + .05, w - .24, h - .1, teks, size, ink, True, False, "c", "m")

def sisipan(c, src, cx, cy, r, sasaran, judul, teks, tw=2.4, sisi="kanan", warna="#1D5C96",
            ink="#12233B", muted="#4F5F75", fokus=(.5, .5), nomor=None, kartu=True):
    """lingkaran foto + keterangan + garis penunjuk ke peta (gaya peta penunjuk)"""
    tx, ty = sasaran
    mx = cx + (r + .12) * (1 if tx > cx else -1)
    siku(c, [(cx, cy), (mx + (tx - mx) * .35, cy), (tx, ty)], warna, 1.4)
    foto_bulat(c, src, cx, cy, r, W, 3.5, fokus)
    c.oval(cx, cy, r + .045, line=warna, lw=1.2)
    bx = cx + r + .18 if sisi == "kanan" else cx - r - .18 - tw
    al = "l" if sisi == "kanan" else "r"
    if kartu: c.rect(bx - .1, cy - r * .85 - .04, tw + .2, max(1.05, r * 1.3), fill=W, r=.1, alpha=.9)
    c.text(bx, cy - r * .85, tw, .32, judul, 14, ink, True, True, al, "b")
    c.text(bx, cy - r * .85 + .38, tw, max(.5, r * 1.7 - .38), teks, 11, muted, False, False, al)
    if nomor: pin(c, cx - r * .72, cy - r * .72, nomor, warna, .18, 11)

# ---------------- diagram konsep radial ----------------
def cincin(c, cx, cy, r, bagian, tebal=.14, celah=3):
    """cincin terbagi: bagian = [(derajat_awal, derajat_akhir, warna), ...]; 0 = kanan, searah jarum jam"""
    for a0, a1, col in bagian: c.sector(cx, cy, r - tebal, r, a0 + celah / 2, a1 - celah / 2, col)

def titik_lingkar(cx, cy, r, deg):
    return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))

def simpul(c, cx, cy, r, simpul_list, jarak=1.0, warna="#0A2342", ink="#12233B", muted="#4F5F75", tw=2.5):
    """simpul bernomor mengelilingi cincin. simpul_list = [(derajat, judul, teks, warna_opsional)]"""
    for i, s in enumerate(simpul_list):
        deg, judul, teks = s[:3]; col = s[3] if len(s) > 3 else warna
        a = titik_lingkar(cx, cy, r, deg); b = titik_lingkar(cx, cy, r + jarak * .55, deg)
        kanan = math.cos(math.radians(deg)) >= 0; e = (b[0] + (.35 if kanan else -.35), b[1])
        c.line(*a, *b, col, 1.3); c.line(*b, *e, col, 1.3); c.oval(*a, .05, fill=col)
        pin(c, e[0], e[1], i + 1, col, .2, 12)
        bx = e[0] + .3 if kanan else e[0] - .3 - tw; al = "l" if kanan else "r"
        c.text(bx, e[1] - .2, tw, .4, judul, 14, ink, True, True, al, "m")
        c.text(bx, e[1] + .22, tw, .85, teks, 11, muted, False, False, al)

# ---------------- infografis proses isometrik ----------------
def balok(c, x, y, w, d, t, warna):
    """balok isometrik; (x,y) = sudut depan bawah"""
    ux, uy = .866, .5
    p0 = (x, y); p1 = (x + w * ux, y - w * uy); p2 = (x - d * ux, y - d * uy)
    atas = lambda p: (p[0], p[1] - t)
    p3 = (p1[0] - d * ux, p1[1] - d * uy)
    c.poly([p0, p1, atas(p1), atas(p0)], fill=warna)
    c.poly([p0, p2, atas(p2), atas(p0)], fill=mix(warna, "#000000", .22))
    c.poly([atas(p0), atas(p1), atas(p3), atas(p2)], fill=mix(warna, W, .42))
    return ((atas(p0)[0] + atas(p3)[0]) / 2, (atas(p0)[1] + atas(p3)[1]) / 2)

def alur_iso(c, x0, y0, x1, y1, stasiun, warna=("#1D5C96", "#0A2342"), jalur="#C9D5E2", u=.8, ikon=True):
    """lajur produksi diagonal dengan balok di tiap tahap; mengembalikan titik puncak tiap balok
    untuk diberi kartu penjelas. stasiun = [(nama_ikon, tinggi_balok), ...]"""
    n = len(stasiun)
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); nx, ny = -dy / L * .2, dx / L * .2
    c.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], fill=jalur)
    for i in range(int(L / .28)):
        t = (i + .5) / int(L / .28); c.line(x0 + dx * t + nx, y0 + dy * t + ny, x0 + dx * t - nx, y0 + dy * t - ny, W, 1)
    puncak = []
    for i, (nama, tinggi) in enumerate(stasiun):
        t = i / max(n - 1, 1); px, py = x0 + dx * t, y0 + dy * t
        top = balok(c, px, py + u * .5, u, u, tinggi, warna[i % len(warna)])
        if ikon and nama: c.icon(nama, top[0] - .2, top[1] - .2, .4, "#0A2342", 1.6)
        puncak.append((top[0], top[1] - .1))
    return puncak

def kartu_tahap(c, x, y, w, h, n, judul, teks, warna="#1D5C96", ink="#12233B", muted="#4F5F75"):
    c.rect(x, y, w, h, fill=W, line=mix(warna, W, .5), lw=1)
    c.rect(x, y, w, .42, fill=warna)
    c.text(x + .5, y, w - .58, .42, judul, 12.5, W, True, True, "l", "m")
    pin(c, x + .24, y + .21, n, mix(warna, "#000000", .3), .16, 10.5)
    c.text(x + .12, y + .5, w - .24, h - .56, teks, 11, muted)
