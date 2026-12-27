"""Aksen dekoratif dan objek vektor. Semua asli (dibuat dari geometri), bebas dipakai, bisa diedit."""
import math
from canvas import mix

def burst(c, cx, cy, r, color, n=36, inner=.28):
    """pijar bintang: bilah runcing memancar"""
    with c.group():
        for i in range(n):
            a = 2 * math.pi * i / n
            L = r * (1 if i % (n // 4) else 1.12) * (.78 + .22 * abs(math.cos(2 * a)))
            d = math.pi / n * .55
            c.poly([(cx + r * inner * math.cos(a), cy + r * inner * math.sin(a)),
                    (cx + L * math.cos(a - d), cy + L * math.sin(a - d)),
                    (cx + L * math.cos(a + d), cy + L * math.sin(a + d))], fill=color)

def rings(c, cx, cy, r, color, n=5, lw=1):
    with c.group():
        for i in range(1, n + 1): c.oval(cx, cy, r * i / n, line=color, lw=lw)

def arcs(c, cx, cy, r, colors, a0=180, a1=360, thick=.16):
    """pelangi busur bertingkat"""
    with c.group():
        for i, col in enumerate(colors):
            R = r * (1 - i * (thick + .05))
            if R > r * thick: c.sector(cx, cy, R - r * thick, R, a0, a1, col)

def dots(c, x, y, w, h, color, step=.14, d=.022, fade=True):
    with c.group():
        nx, ny = min(int(w / step) + 1, 24), min(int(h / step) + 1, 14)
        for i in range(nx):
            for j in range(ny):
                s = d * (1 - .7 * i / max(nx - 1, 1)) if fade else d
                c.oval(x + i * w / max(nx - 1, 1), y + j * h / max(ny - 1, 1), s, fill=color)

def waves(c, x, y, w, h, color, n=7, amp=.18, lw=.8, phase=0.0):
    with c.group():
        for k in range(n):
            pts = [(x + w * i / 48, y + h * k / max(n - 1, 1) + h * amp * math.sin(i / 48 * 7 + k * .45 + phase))
                   for i in range(49)]
            c.poly(pts, line=color, lw=lw, closed=False)

def stripes(c, x, y, w, h, color, n=7):
    with c.group():
        p = w / n
        for i in range(n):
            c.poly([(x + i * p + h * .6, y), (x + i * p + h * .6 + p * .45, y), (x + i * p + p * .45, y + h), (x + i * p, y + h)], fill=color)

def chevrons(c, x, y, s, color, n=3):
    with c.group():
        for i in range(n):
            ox = x + i * s * .55
            c.poly([(ox, y), (ox + s * .4, y + s / 2), (ox, y + s)], line=color, lw=max(1.25, s * 10), closed=False)

def plus_grid(c, x, y, color, nx=5, ny=3, step=.18, s=.035):
    with c.group():
        for i in range(nx):
            for j in range(ny):
                px, py = x + i * step, y + j * step
                c.line(px - s, py, px + s, py, color); c.line(px, py - s, px, py + s, color)

def cut_panel(c, x, y, w, h, fill, cut=.35, corner="tr", alpha=None):
    """persegi dengan satu sudut terpotong"""
    p = {"tl": (x, y), "tr": (x + w, y), "br": (x + w, y + h), "bl": (x, y + h)}
    cutpts = {"tl": [(x, y + cut), (x + cut, y)], "tr": [(x + w - cut, y), (x + w, y + cut)],
              "br": [(x + w, y + h - cut), (x + w - cut, y + h)], "bl": [(x + cut, y + h), (x, y + h - cut)]}
    pts = []
    for k in ("tl", "tr", "br", "bl"): pts += cutpts[k] if k == corner else [p[k]]
    return c.poly(pts, fill=fill, alpha=alpha)

def _box(c, ox, oy, u, gx, gy, sx, sy, hz, color):
    def P(x, y, z): return (ox + (x - y) * .866 * u, oy + (x + y) * .5 * u - z * u)
    top = [P(gx, gy, hz), P(gx + sx, gy, hz), P(gx + sx, gy + sy, hz), P(gx, gy + sy, hz)]
    left = [P(gx, gy + sy, hz), P(gx + sx, gy + sy, hz), P(gx + sx, gy + sy, 0), P(gx, gy + sy, 0)]
    right = [P(gx + sx, gy, hz), P(gx + sx, gy + sy, hz), P(gx + sx, gy + sy, 0), P(gx + sx, gy, 0)]
    c.poly(left, fill=mix(color, "#000000", .12)); c.poly(right, fill=mix(color, "#000000", .32))
    c.poly(top, fill=mix(color, "#FFFFFF", .28))
    if hz > .7:  # jendela
        for z in [i * .28 for i in range(1, int(hz / .28))]:
            c.line(*P(gx + .1, gy + sy, z), *P(gx + sx - .1, gy + sy, z), mix(color, "#FFFFFF", .7), 1)

def iso_city(c, x, y, w, h, colors, ground, seed=3, n=4, tree="#3F8F5A", water=None):
    """blok kota isometrik di dalam kotak (x,y,w,h). n = petak per sisi"""
    import random
    rng = random.Random(seed)
    hmax = 2.0
    u = min(w / (n * 1.732), h / (n + hmax))
    ox, oy = x + w / 2, y + h - n * u - (h - (n + hmax) * u) / 2
    def P(a, b): return (ox + (a - b) * .866 * u, oy + (a + b) * .5 * u)
    with c.group():
        c.poly([P(0, 0), P(n, 0), P(n, n), P(0, n)], fill=ground)
        for k in range(1, n):
            c.line(*P(k, 0), *P(k, n), "#FFFFFF", u * 5); c.line(*P(0, k), *P(n, k), "#FFFFFF", u * 5)
        for s in range(2 * n - 1):
            for i in range(n):
                j = s - i
                if not 0 <= j < n: continue
                r = rng.random()
                if water and i == n - 1:
                    c.poly([P(i + .05, j), P(i + .95, j), P(i + .95, j + 1), P(i + .05, j + 1)], fill=water)
                elif r < .17:
                    for dx, dy in ((.3, .35), (.68, .55), (.4, .75)):
                        px, py = P(i + dx, j + dy)
                        c.line(px, py, px, py - u * .16, "#6B4F3A", 1.5); c.oval(px, py - u * .24, u * .13, fill=tree)
                else:
                    col = colors[rng.randrange(len(colors))]
                    hz = rng.choice([.35, .55, .8, 1.1, 1.5, 1.9]) * (1 - .25 * (s / (2 * n)))
                    _box(c, ox, oy, u, i + .16, j + .16, .68, .68, hz, col)
