"""16 bentuk panah dan konektor (A-P) sebagai SVG, ukuran mengikuti objek yang dihubungkan.

Pakai:
    import panah as P
    k = P.Kanvas()                       # menampung <defs> gradasi
    isi  = P.blok(k, 564, 494, 90, 330, ("#3FB3E8", "#0E6FC4"))
    isi += P.kerucut(k, [(214,230),(664,230),(1114,230)], 190, (664,420), ("#3FB3E8","#083A66"))
    svg  = k.svg(isi, 1600, 900)         # lapisan SVG seukuran halaman, taruh di bawah teks
Semua koordinat dalam piksel halaman. `warna` = (awal, akhir).
Katalog contoh:  python panah.py -o keluar/     (HTML; PNG bila playwright tersedia)
"""
import argparse, itertools, math, pathlib

_ID = itertools.count()


class Kanvas:
    def __init__(s): s.defs = []

    def grad(s, c1, c2, x1, y1, x2, y2, a1=1, a2=1):
        i = f"pn{next(_ID)}"
        s.defs.append(f"<linearGradient id='{i}' gradientUnits='userSpaceOnUse' x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}'>"
                      f"<stop offset='0' stop-color='{c1}' stop-opacity='{a1}'/><stop offset='1' stop-color='{c2}' stop-opacity='{a2}'/></linearGradient>")
        return f"url(#{i})"

    def svg(s, isi, w=1600, h=900):
        return f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'><defs>{''.join(s.defs)}</defs>{isi}</svg>"


BAYANG = "style='filter:drop-shadow(0 7px 9px rgba(8,58,102,.18))'"


def poli(titik):
    """Poligon bersudut bulat; titik = [(x, y, radius)]."""
    d, n = "", len(titik)
    for i, (x, y, r) in enumerate(titik):
        def ke(px, py):
            L = math.hypot(px - x, py - y) or 1
            f = min(r, L * .45) / L
            return x + (px - x) * f, y + (py - y) * f
        p, q = ke(*titik[i - 1][:2]), ke(*titik[(i + 1) % n][:2])
        d += ("M" if i == 0 else "L") + f"{p[0]:.1f} {p[1]:.1f}Q{x} {y} {q[0]:.1f} {q[1]:.1f}"
    return d + "Z"


def _isi(d, f, extra=""): return f"<path d='{d}' fill='{f}' {extra}/>"
def _garis(d, f, w, extra=""): return f"<path d='{d}' fill='none' stroke='{f}' stroke-width='{w}' stroke-linejoin='round' {extra}/>"


def kepala(x, y, sudut, lebar, panjang, warna):
    """Kepala panah; (x, y) = tengah pangkal, sudut 0 = ke kanan, 90 = ke bawah."""
    return f"<g transform='translate({x} {y}) rotate({sudut})'>{_isi(poli([(0, -lebar/2, 6), (panjang, 0, 8), (0, lebar/2, 6)]), warna)}</g>"


def blok(k, x, y, panjang, lebar, warna, arah="kanan", batang=.58, kepala_=None, pudar=.12):
    """A. Panah blok. (x, y) = tengah pangkal. batang=0 -> segitiga lebar tanpa batang."""
    H, hl = lebar / 2, kepala_ or panjang * .56
    s, n = H * batang, panjang - hl
    pts = ([(0, -H, 7), (panjang, 0, 16), (0, H, 7)] if not batang else
           [(0, -s, 3), (n, -s, 3), (n, -H, 9), (panjang, 0, 13), (n, H, 9), (n, s, 3), (0, s, 3)])
    f = k.grad(warna[0], warna[1], 0, 0, panjang, 0, pudar, 1)
    rot = {"kanan": 0, "bawah": 90, "kiri": 180, "atas": 270}[arah]
    return f"<g transform='translate({x} {y}) rotate({rot})'>{_isi(poli(pts), f)}</g>"


def chevron(k, x, y, lebar, tinggi, warna, n=3):
    """B. Chevron bertingkat, makin pekat ke arah tujuan. (x, y) = kiri tengah."""
    w = lebar / (n + .7)
    t, h = w * .62, tinggi / 2
    f, o = k.grad(warna[0], warna[1], x, y - h, x + lebar, y + h), ""
    for i in range(n):
        a = x + i * w
        o += _isi(poli([(a, y-h, 7), (a+t, y-h, 7), (a+t+w*1.0, y, 11), (a+t, y+h, 7), (a, y+h, 7), (a+w, y, 11)]), f,
                  f"opacity='{.28 + .72 * i / max(n-1, 1):.2f}'")
    return o


def lengkung(k, x, y1, y2, warna, sisi="kiri", tebal=22, jauh=54):
    """C. Panah lengkung di samping dua objek; (x, y1) -> (x, y2), x = tepi objek."""
    s = -1 if sisi == "kiri" else 1
    f = k.grad(warna[0], warna[1], x, y1, x, y2)
    ex = x + s * 14
    o = _garis(f"M{x + s*4} {y1}C{x + s*jauh*1.25} {y1} {x + s*jauh*1.25} {y2} {ex + s*16} {y2}", f, tebal)
    return o + kepala(ex + s * 18, y2, 180 if s > 0 else 0, tebal * 2.2, 22, warna[1])


def kerucut(k, sumber, lebar_sumber, tujuan, warna, leher=56):
    """D. Beberapa sumber bergabung jadi satu panah. sumber = [(cx, y_bawah)], tujuan = (cx, y_ujung)."""
    cx, yb = tujuan
    y0 = sumber[0][1]
    ym = y0 + (yb - y0) * .74
    f, o = k.grad(warna[0], warna[1], 0, y0, 0, yb, .2, 1), ""
    w = lebar_sumber / 2
    for sx, sy in sumber:
        m = sy + (ym - sy) * .55
        o += _isi(f"M{sx-w} {sy}C{sx-w} {m} {cx-leher/2} {sy+(ym-sy)*.45} {cx-leher/2} {ym}H{cx+leher/2}C{cx+leher/2} {sy+(ym-sy)*.45} {sx+w} {m} {sx+w} {sy}Z", f, "opacity='.75'")
    return o + _isi(poli([(cx - leher*.9, ym - 3, 4), (cx + leher*.9, ym - 3, 4), (cx, yb, 8)]), warna[1])


def rantai(k, x, y, lebar, tinggi, daftar_warna, gigi=28):
    """E. Rantai chevron sebagai kotak proses. daftar_warna = [(c1,c2), ...]; teks ditaruh di atasnya."""
    n = len(daftar_warna)
    w, o = (lebar - gigi) / n, ""
    for i, (c1, c2) in enumerate(daftar_warna):
        a, b = x + i * w, x + i * w + w - 6
        pts = [(a, y, 8), (b, y, 6), (b+gigi, y+tinggi/2, 8), (b, y+tinggi, 6), (a, y+tinggi, 8)]
        if i: pts.append((a+gigi, y+tinggi/2, 6))
        o += _isi(poli(pts), k.grad(c1, c2, a, y, a + w, y + tinggi), BAYANG)
    return o


def simpul(k, cx, cy, warna, r=24):
    """F. Simpul bulat di sambungan dua kartu bertumpuk."""
    f = k.grad(warna[0], warna[1], cx - r, cy - r, cx + r, cy + r)
    return (f"<circle cx='{cx}' cy='{cy}' r='{r+6}' fill='#fff' opacity='.92'/><circle cx='{cx}' cy='{cy}' r='{r}' fill='{f}' {BAYANG}/>"
            + _garis(f"M{cx-r*.45} {cy-r*.18}L{cx} {cy+r*.28}L{cx+r*.45} {cy-r*.18}", "#fff", r * .2, "stroke-linecap='round'"))


def corong(k, cx, y0, y1, lebar_atas, lebar_bawah, warna):
    """G. Trapesium gradasi tanpa kepala; menyempit atau melebar."""
    f = (k.grad(warna[0], warna[1], 0, y0, 0, y1, .12, .75) if lebar_atas >= lebar_bawah
         else k.grad(warna[1], warna[0], 0, y0, 0, y1, .75, .12))
    return _isi(f"M{cx-lebar_atas/2} {y0}H{cx+lebar_atas/2}L{cx+lebar_bawah/2} {y1}H{cx-lebar_bawah/2}Z", f)


def tulang(k, cx, y0, y1, warna, lebar=46):
    """H. Satu panah vertikal besar; taruh lingkaran nomor di atas batangnya."""
    w, H = lebar / 2, lebar * .84
    f = k.grad(warna[0], warna[1], 0, y0, 0, y1)
    return _isi(poli([(cx-w, y0, w), (cx+w, y0, w), (cx+w, y1-H, 3), (cx+H, y1-H, 6), (cx, y1, 10), (cx-H, y1-H, 6), (cx-w, y1-H, 3)]), f)


def siku(k, x0, y0, x1, y1, warna, tebal=30, r=34):
    """I. Belok siku membulat: dari (x0,y0) ke kanan lalu turun sampai (x1,y1)."""
    f = k.grad(warna[0], warna[1], x0, y0, x1, y1, .35, 1)
    return _garis(f"M{x0} {y0}H{x1-r}Q{x1} {y0} {x1} {y0+r}V{y1-30}", f, tebal) + kepala(x1, y1 - 32, 90, tebal * 2.2, 32, warna[1])


def cabang(k, x0, cy, tujuan, daftar_warna, warna_pangkal, tebal=18):
    """J. Satu dipecah menjadi beberapa. tujuan = [(x, y)] ujung tiap cabang."""
    o, n = "", len(tujuan)
    for i, ((x, y), c) in enumerate(zip(tujuan, daftar_warna)):
        xe, m = x - 24, (x0 + x - 24) / 2
        sy = cy + (i - (n-1)/2) * 10
        f = k.grad(warna_pangkal, c, x0, 0, xe, 0, .3, 1)
        o += _isi(f"M{x0} {sy-6}C{m} {sy-6} {m} {y-tebal/2} {xe} {y-tebal/2}V{y+tebal/2}C{m} {y+tebal/2} {m} {sy+6} {x0} {sy+6}Z", f)
        o += kepala(xe - 2, y, 0, tebal * 2.2, 24, c)
    return o


def busur(k, cx, cy, r, daftar_warna, tebal=30, celah=32):
    """K. Busur melingkar. Hanya untuk hubungan yang memang timbal balik atau berulang."""
    o, n = "", len(daftar_warna)
    for i, (c1, c2) in enumerate(daftar_warna):
        a0 = -84 + i * 360 / n
        a1 = a0 + 360 / n - celah
        p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
        (sx, sy), (ex, ey) = p(a0), p(a1)
        o += _garis(f"M{sx:.1f} {sy:.1f}A{r} {r} 0 0 1 {ex:.1f} {ey:.1f}", k.grad(c1, c2, sx, sy, ex, ey), tebal)
        o += kepala(round(ex, 1), round(ey, 1), a1 + 90, tebal * 1.7, tebal * .9, c2)
    return o


def tangga(k, x, y_dasar, lebar, tinggi, daftar_warna, warna_panah):
    """L. Anak tangga naik dengan panah lengkung di atasnya."""
    n, o = len(daftar_warna), ""
    w = lebar / n
    for i, (c1, c2) in enumerate(daftar_warna):
        h = tinggi * (.4 + .6 * (i + 1) / n) * .82
        a = x + i * w
        o += f"<rect x='{a}' y='{y_dasar-h}' width='{w-6}' height='{h}' rx='10' fill='{k.grad(c1, c2, a, y_dasar-h, a, y_dasar, 1, .35)}'/>"
    a, b = (x, y_dasar - tinggi * .62), (x + lebar - 26, y_dasar - tinggi - 14)
    f = k.grad(warna_panah[0], warna_panah[1], *a, *b, .2, 1)
    o += _garis(f"M{a[0]} {a[1]}Q{x+lebar*.45} {a[1]-tinggi*.14} {b[0]} {b[1]}", f, 16, "stroke-linecap='round'")
    return o + kepala(b[0] - 6, b[1] + 3, -30, 46, 36, warna_panah[1])


def jalan(k, x0, x1, ys, warna, tebal=26, awal=None, akhir=None):
    """M. Jalan berkelok melewati baris di ketinggian ys."""
    d, kanan = f"M{x0 if awal is None else awal} {ys[0]}", True
    for a, b in zip(ys, ys[1:]):
        x, ext = (x1, (b - a) / 2) if kanan else (x0, -(b - a) / 2)
        d += f"H{x}C{x+ext*1.5} {a} {x+ext*1.5} {b} {x} {b}"
        kanan = not kanan
    ujung = akhir if akhir is not None else (x1 if kanan else x0)
    d += f"H{ujung}"
    f = k.grad(warna[0], warna[1], x0, ys[0], x1, ys[-1])
    return (_garis(d, f, tebal, "stroke-linecap='round'") + _garis(d, "#fff", 2.5, "stroke-dasharray='8 10' opacity='.75'")
            + kepala(ujung - (2 if kanan else -2), ys[-1], 0 if kanan else 180, tebal * 2.2, 42, warna[1]))


def pita_tahapan(k, x, y, lebar, tinggi, daftar_warna):
    """N. Satu baris proses bersegmen dengan kepala panah di segmen terakhir."""
    n, o = len(daftar_warna), ""
    w = lebar / n
    for i, (c1, c2) in enumerate(daftar_warna):
        a, b = x + i * w, x + i * w + w - 4
        r = 14 if i == 0 else 2
        if i < n - 1:
            pts = [(a, y, r), (b, y, 2), (b, y+tinggi, 2), (a, y+tinggi, r)]
        else:
            m, t = b - w * .28, tinggi * .48
            pts = [(a, y, 2), (m, y, 3), (m, y-t, 7), (b+4, y+tinggi/2, 9), (m, y+tinggi+t, 7), (m, y+tinggi, 3), (a, y+tinggi, 2)]
        o += _isi(poli(pts), k.grad(c1, c2, a, 0, b, 0))
    return o


def takik(k, x, y0, y1, warna, r=27, dalam=44, aksen="#F4633A"):
    """O. Panel kiri (gradasi warna) mengunci ke panel kanan lewat takik + lencana. x = batas kedua panel."""
    cy, h = (y0 + y1) / 2, 56
    f = k.grad(warna[0], warna[1], x - 170, y0, x, y1)
    o = _isi(f"M{x} {cy-h}C{x} {cy-h+30} {x+dalam} {cy-26} {x+dalam} {cy}C{x+dalam} {cy+26} {x} {cy+h-30} {x} {cy+h}Z", f)
    o += f"<circle cx='{x+6}' cy='{cy}' r='{r}' fill='#fff' {BAYANG}/>"
    return o + _garis(f"M{x-6} {cy-12}L{x+6} {cy}L{x-6} {cy+12}M{x+8} {cy-12}L{x+20} {cy}L{x+8} {cy+12}", aksen, 5, "stroke-linecap='round'")


def pita_lipat(k, x, y0, y1, x1, warna, lebar=86):
    """P. Pita turun lalu melipat ke kanan sampai x1. (x, y0) = kiri atas."""
    ym = y1 - 24
    o = _isi(f"M{x} {y0}H{x+lebar}V{ym}H{x}Z", k.grad(warna[0], warna[1], 0, y0, 0, ym, .35, 1))
    xm = x1 - 56
    o += _isi(poli([(x, ym, 2), (x+lebar, ym, 2), (xm, ym, 4), (xm, ym-26, 7), (x1, ym+24, 9), (xm, ym+74, 7), (xm, ym+48, 3), (x, ym+48, 16)]),
              k.grad(warna[1], "#083A66", x, 0, x1, 0), BAYANG)
    return o + _isi(f"M{x} {ym}H{x+lebar}L{x} {ym+48}Z", "#083A66", "opacity='.35'")


# ---------------- katalog contoh ----------------
N, B, C, K, K2, PU = "#083A66", "#0E6FC4", "#3FB3E8", "#F4633A", "#FF8A5C", "#EAF6FD"
TIGA = [(N, B), (B, C), (K, K2)]


def _t(x, y, s, sz=14, c=N, w=700, a="middle"):
    return f"<text x='{x}' y='{y}' font-size='{sz}' font-weight='{w}' fill='{c}' text-anchor='{a}'>{s}</text>"


def _box(x, y, w, h, s="", fill="#fff", fg=N, sz=15):
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='12' fill='{fill}' style='filter:drop-shadow(0 6px 9px rgba(8,58,102,.14))'/>"
            + _t(x + w/2, y + h/2 + sz*.35, s, sz, fg, 800))


def _bulat(x, y, s):
    return f"<circle cx='{x}' cy='{y}' r='18' fill='#fff' {BAYANG}/>" + _t(x, y + 6, s, 16, N, 800)


def _gelap(k, x, y, w, h): return k.grad(N, B, x, y, x + w, y + h)


def _A(k):
    return (_box(14, 30, 104, 44, "Faktor 1") + _box(14, 96, 104, 44, "Faktor 2") + _box(14, 162, 104, 44, "Faktor 3")
            + blok(k, 134, 118, 90, 184, (C, B)) + _box(238, 30, 116, 176, "Inti", _gelap(k, 238, 30, 116, 176), "#fff"))


def _B(k): return _box(18, 78, 104, 80, "Asal", _gelap(k, 18, 78, 104, 80), "#fff") + chevron(k, 140, 118, 122, 132, (C, B)) + _box(276, 30, 80, 176, "Hasil")


def _C(k):
    o = "".join(_box(70, 14 + i*76, 230, 58, f"Langkah {i+1}", k.grad(a, b, 70, 0, 300, 0), "#fff") for i, (a, b) in enumerate(TIGA))
    return o + lengkung(k, 70, 44, 116, (N, B), "kiri", 20, 48) + lengkung(k, 300, 120, 192, (B, K), "kanan", 20, 48)


def _D(k):
    o = "".join(_box(14 + i*120, 6, 100, 54, f"Sumber {i+1}") for i in range(3))
    return o + kerucut(k, [(64, 62), (184, 62), (304, 62)], 80, (184, 178), (C, N)) + _box(24, 186, 320, 46, "Gabungan", _gelap(k, 24, 186, 320, 46), "#fff")


def _E(k):
    o = rantai(k, 8, 70, 350, 96, TIGA)
    return o + "".join(_t(x, 128, s, 26, "#fff", 800) for x, s in [(60, "01"), (186, "02"), (300, "03")])


def _F(k):
    o = "".join(_box(34, 8 + i*82, 300, 58, s) for i, s in enumerate(["Kondisi", "Hambatan", "Dampak"]))
    return o + simpul(k, 184, 78, (N, B), 23) + simpul(k, 184, 160, (B, K), 23)


def _G(k):
    return (_box(14, 8, 340, 54, "Luas") + corong(k, 184, 66, 112, 320, 132, (C, B)) + _box(108, 116, 152, 44, "Fokus", _gelap(k, 108, 116, 152, 44), "#fff")
            + corong(k, 184, 164, 210, 132, 320, (B, C)) + _box(14, 214, 340, 22, "", PU) + _t(184, 230, "Turunan", 13, N, 800))


def _H(k):
    o = tulang(k, 65, 6, 228, (N, K))
    for i, y in enumerate((34, 98, 162)):
        o += _bulat(65, y, str(i+1)) + _box(120, y - 25, 234, 50, f"Tahap {i+1}")
    return o


def _I(k): return _box(18, 14, 150, 62, "Awal") + _box(200, 162, 150, 62, "Tujuan", _gelap(k, 200, 162, 150, 62), "#fff") + siku(k, 180, 45, 275, 157, (C, N))


def _J(k):
    o = _box(10, 86, 100, 66, "Induk", _gelap(k, 10, 86, 100, 66), "#fff") + cabang(k, 112, 119, [(228, 44), (228, 120), (228, 196)], [N, B, K], B)
    return o + "".join(_box(232, 20 + i*76, 126, 48, f"Bagian {i+1}") for i in range(3))


def _K(k):
    o = busur(k, 184, 118, 86, TIGA) + "<circle cx='184' cy='118' r='52' fill='#fff' " + BAYANG + "/>" + _t(184, 123, "Siklus", 17, N, 800)
    return o + _t(318, 42, "rencana") + _t(184, 232, "pelaksanaan") + _t(52, 42, "evaluasi")


def _L(k):
    o = tangga(k, 18, 226, 324, 168, TIGA, (C, K))
    return o + "".join(_t(x, y, s, 15, "#fff", 800) for x, y, s in [(69, 186, "Dasar"), (177, 160, "Lanjut"), (285, 134, "Capaian")])


def _M(k):
    o = jalan(k, 96, 270, [40, 118, 196], (N, K), awal=30, akhir=300)
    return o + "".join(_bulat(x, y, str(i+1)) for i, (x, y) in enumerate([(62, 40), (184, 118), (184, 196)]))


def _N(k):
    o = pita_tahapan(k, 10, 96, 344, 46, [("#B9DDF5", "#7CC4EC"), ("#54B8E8", B), (B, "#0B4F8C"), (K, K2)])
    return o + "".join(_t(50 + i*86 - (6 if i == 3 else 0), 125, s, 14, "#fff", 800) for i, s in enumerate(["Data", "Olah", "Uji", "Hasil"]))


def _O(k):
    o = f"<rect x='12' y='20' width='172' height='196' rx='16' fill='{_gelap(k, 12, 20, 172, 196)}'/>" + _t(92, 124, "Masalah", 17, "#fff", 800)
    return o + _box(184, 20, 172, 196) + _t(276, 124, "Jawaban", 17, N, 800) + takik(k, 184, 20, 216, (N, B))


def _P(k): return _box(14, 10, 186, 54, "Dasar") + pita_lipat(k, 30, 66, 162, 252, (C, B)) + _box(262, 128, 96, 70, "Hasil", k.grad(K, K2, 262, 128, 358, 198), "#fff")


KATALOG = [
    ("A", "Blok gradasi", "Banyak hal menuju satu inti", _A), ("B", "Chevron bertingkat", "Peralihan besar, terasa bergerak", _B),
    ("C", "Lengkung samping", "Langkah berurutan bergantian sisi", _C), ("D", "Pita mengerucut", "Beberapa sumber bergabung", _D),
    ("E", "Rantai chevron", "Panah sekaligus kotak proses", _E), ("F", "Simpul bulat", "Ringkas, di antara kartu bertumpuk", _F),
    ("G", "Corong", "Menyempit lalu melebar", _G), ("H", "Tulang alur", "Satu panah merangkai semua", _H),
    ("I", "Siku membulat", "Objek yang tidak sejajar", _I), ("J", "Cabang tiga", "Satu dipecah (sejajar, bukan urutan)", _J),
    ("K", "Busur melingkar", "Hanya hubungan berulang", _K), ("L", "Tangga naik", "Capaian bertahap", _L),
    ("M", "Jalan berkelok", "Urutan panjang, jadwal", _M), ("N", "Pita tahapan", "Satu baris proses", _N),
    ("O", "Takik antarpanel", "Dua panel besar bersambung", _O), ("P", "Pita lipat", "Turun lalu belok kanan", _P),
]


def papan(bagian):
    """bagian 0 = A-H, 1 = I-P; hasil SVG 1600x900."""
    k, o = Kanvas(), _t(32, 58, "Pilihan bentuk panah: " + ("A-H", "I-P")[bagian], 34, N, 800, "start")
    for i, (h, nama, guna, fn) in enumerate(KATALOG[bagian*8:bagian*8+8]):
        x, y = 32 + (i % 4) * 392, 96 + (i // 4) * 394
        o += f"<rect x='{x}' y='{y}' width='368' height='372' rx='18' fill='#F6FAFD'/><circle cx='{x+32}' cy='{y+32}' r='18' fill='{N}'/>"
        o += _t(x+32, y+38, h, 18, "#fff", 800) + _t(x+62, y+39, nama, 20, N, 800, "start")
        o += f"<g transform='translate({x} {y+76})'>{fn(k)}</g>" + _t(x+20, y+350, guna, 14.5, N, 700, "start")
    return k.svg(o)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", default="katalog_panah")
    out = pathlib.Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    pages = []
    for i in (0, 1):
        f = out / f"panah_{'AH' if i == 0 else 'IP'}.html"
        f.write_text("<!doctype html><meta charset='utf-8'><style>body{margin:0;font-family:'Plus Jakarta Sans',system-ui,sans-serif}</style>" + papan(i), encoding="utf-8")
        pages.append(f)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("HTML dibuat; pasang playwright untuk PNG.")
        return
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1.25)
        for f in pages:
            pg.goto(f.resolve().as_uri())
            pg.screenshot(path=str(f.with_suffix(".png")))
        br.close()
    print("selesai:", out)


if __name__ == "__main__":
    main()
