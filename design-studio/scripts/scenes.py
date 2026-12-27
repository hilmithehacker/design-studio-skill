"""Ilustrasi vektor prosedural (bukan foto): coast, city, hills, topo, streets, sunset. Ganti dengan foto asli bila ada."""
import math, random
from blocks import REGISTRY, panel
from canvas import mix
import ornaments as orn

def draw(c, x, y, w, h, kind="coast", seed=3):
    r = random.Random(seed); t = c.t; a, a2, hl, dk = t["accent"], t["accent2"], t["highlight"], t["dark"]
    sky = c.gradient(x, y, w, h, mix("#FFFFFF", a, .18), mix("#FFFFFF", hl, .28), 90)
    def ridge(base, amp, color, f, ph):
        pts = [(x + w * i / 40, y + h * (base - amp * (.6 * math.sin(f * i / 40 * 6.28 + ph) + .4 * math.sin(2.3 * f * i / 40 * 6.28 + ph * 2)))) for i in range(41)]
        c.poly(pts + [(x + w, y + h), (x, y + h)], fill=color)
    def house(px, base, s, wall, roof):
        c.rect(px, base - s * .6, s, s * .6, fill=wall); c.poly([(px - s * .1, base - s * .6), (px + s / 2, base - s), (px + s * 1.1, base - s * .6)], fill=roof)
        c.rect(px + s * .4, base - s * .3, s * .2, s * .3, fill=dk)
    def tree(px, base, s, color):
        c.rect(px - s * .05, base - s * .35, s * .1, s * .35, fill="#6B4A2F")
        for dx, dy, rr in ((0, .72, .3), (-.2, .52, .22), (.2, .52, .22)): c.oval(px + dx * s, base - dy * s, rr * s, fill=color)
    sun = min(w, h) * .11
    if kind not in ("topo", "streets"):
        c.oval(x + w * .76, y + h * .25, sun * 1.6, fill=hl, alpha=.25); c.oval(x + w * .76, y + h * .25, sun, fill=hl)
        for _ in range(3):
            cx, cy = x + w * r.uniform(.08, .6), y + h * r.uniform(.1, .28); s = h * .05
            for dx, rr in ((0, 1), (1.1, 1.35), (2.3, .9)): c.oval(cx + dx * s, cy, rr * s, fill="#FFFFFF", alpha=.85, ry=rr * s * .7)
    if kind in ("hills", "sunset"):
        for i, (b, col_) in enumerate(((.55, mix("#FFFFFF", a2, .45)), (.66, mix("#FFFFFF", a2, .75)), (.79, a2), (.9, dk))): ridge(b, .07, col_, 1 + i * .4, seed + i)
        for _ in range(14): u = min(h, w * .8); tree(x + w * r.uniform(.04, .96), y + h * r.uniform(.86, .99), u * r.uniform(.08, .15), mix(a2, "#14532D", .5))
    elif kind == "coast":
        ridge(.52, .05, mix("#FFFFFF", a2, .45), 1.1, seed)
        sea = y + h * .6; c.gradient(x, sea, w, y + h - sea, mix("#FFFFFF", a, .6), mix(a, dk, .55), 90)
        for q in range(5): orn.waves(c, x + w * .02, sea + h * (.04 + q * .075), w * .96, h * .02, mix("#FFFFFF", a, .35), 1, .012, 1)
        c.poly([(x, y + h * .66), (x + w * .42, y + h * .72), (x + w * .55, y + h), (x, y + h)], fill=mix(hl, "#C9A26B", .6))
        u = min(h, w * .62)   # skala objek mengikuti sisi terpendek
        n = max(3, min(6, int(w * .4 / (u * .13))))
        for i in range(n): house(x + w * .03 + i * w * .39 / n, y + h * (.77 + (i % 2) * .07), min(u * .12, w * .34 / n), "#FFFFFF" if i % 2 else mix("#FFFFFF", hl, .4), [a, a2, "#C8553D"][i % 3])
        for i in range(9):
            px = x + w * (.46 + i * .032) + r.uniform(-.02, .02); tree(px, y + h * (.75 + i * .026), u * r.uniform(.08, .12), "#2F7D4F")
        bx, by = x + w * .76, y + h * .74
        c.poly([(bx, by), (bx + w * .12, by), (bx + w * .095, by + h * .045), (bx + w * .025, by + h * .045)], fill="#FFFFFF")
        c.poly([(bx + w * .06, by - h * .14), (bx + w * .06, by - .02), (bx + w * .105, by - .02)], fill="#C8553D")
    elif kind == "city":
        base = y + h * .82
        for layer, col_, hh in ((0, mix("#FFFFFF", a, .35), .55), (1, mix("#FFFFFF", a, .65), .42), (2, dk, .3)):
            px = x
            while px < x + w - .1:
                bw = min(w * r.uniform(.035, .08), x + w - px); bh = h * r.uniform(hh * .45, hh)
                c.rect(px, base - bh, bw * .92, bh, fill=col_)
                if layer == 2:
                    for q in range(int(bh / .14)): c.rect(px + bw * .12, base - bh + .07 + q * .14, bw * .66, .045, fill=hl, alpha=.55)
                px += bw
        c.rect(x, base, w, y + h - base, fill=mix(a2, dk, .35)); c.rect(x, base + h * .07, w, h * .055, fill="#3B4352")
        for i in range(12): c.rect(x + w * i / 12 + .04, base + h * .094, w / 30, h * .008, fill="#FFFFFF")
        for i in range(12): tree(x + w * (i + .5) / 12, base + h * .03, h * .09, a2)
    elif kind == "topo":
        c.rect(x, y, w, h, fill=mix(t["bg"], a2, .1))
        for cx, cy, n in ((x + w * .3, y + h * .55, 9), (x + w * .76, y + h * .35, 7)):
            ph = [r.uniform(0, 6) for _ in range(3)]
            for q in range(1, n):
                rr = q * min(w, h) / (n * 2.1)
                pts = [(cx + rr * (1 + .18 * math.sin(2 * v + ph[0]) + .1 * math.sin(3 * v + ph[1] + q * .3)) * math.cos(v) * 1.3, cy + rr * (1 + .14 * math.sin(4 * v + ph[2])) * math.sin(v)) for v in (i / 60 * 6.283 for i in range(60))]
                pts = [(min(max(px, x), x + w), min(max(py, y), y + h)) for px, py in pts]
                c.poly(pts, line=mix(t["bg"], a, .35 + .06 * q), lw=1.5 if q % 3 == 0 else .75)
    else:  # streets: denah skematik dari atas
        c.rect(x, y, w, h, fill=mix(t["bg"], dk, .06))
        nx, ny = max(4, int(w / .9)), max(3, int(h / .8)); cw, ch = w / nx, h / ny
        for i in range(nx):
            for j in range(ny):
                bx, by = x + i * cw + .05, y + j * ch + .05; q = r.random()
                if q < .14:
                    c.rect(bx, by, cw - .1, ch - .1, fill=mix(t["bg"], "#2F7D4F", .4), r=.08)
                    for _ in range(6): c.oval(bx + r.random() * (cw - .2) + .05, by + r.random() * (ch - .2) + .05, .06, fill="#2F7D4F")
                else:
                    for u in range(2):
                        for v in range(2): c.rect(bx + u * (cw - .1) / 2 + .02, by + v * (ch - .1) / 2 + .02, (cw - .1) / 2 - .05, (ch - .1) / 2 - .05, fill=mix(t["bg"], [a, a2, dk, hl][r.randrange(4)], r.uniform(.25, .7)))
        c.poly([(x, y + h * .7), (x + w * .3, y + h * .55), (x + w * .62, y + h * .62), (x + w, y + h * .3)], line=mix(a, "#FFFFFF", .35), lw=16 * c.k, closed=False)

def scene(c, x, y, w, h, b):
    """blok ilustrasi: kind, caption"""
    x, y, w, h, ink, mut = panel(c, x, y, w, h, b)
    cap = .24 * c.k if b.get("caption") else 0
    draw(c, x, y, w, h - cap, b.get("kind", "coast"), b.get("seed", 3))
    if cap: c.text(x, y + h - cap + .03, w, cap - .03, b["caption"] + " (illustration)", 9, mut)

REGISTRY["scene"] = scene
