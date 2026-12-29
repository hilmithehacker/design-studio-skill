"""Charts and concept diagrams that drop into any consult_kit Page at (x, y, w, h).
Text stays editable in PPTX; shapes are drawn. Highlight one thing, mute the rest.

    from chart_kit import *
    bars(p, 48, 220, 600, 400, ["A", "B"], [31, 18], highlight="A")
"""
import math
from consult_kit import INK, MUTE, WHITE
from viz import mix, box, path, circle, rect, squarify, ICONS, icon

def _f(v): return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.1f}"
def _on(p, labels, highlight, i): return p.p.a if not highlight or labels[i] in ([highlight] if isinstance(highlight, str) else highlight) else p.p.tint(p.p.g, .42)
def _xy(cx, cy, r, deg): a = math.radians(deg - 90); return cx + r * math.cos(a), cy + r * math.sin(a)
def _d(pts, close=False): return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if close else "")
def _ink(c): return INK if sum(int(c[i:i+2], 16) * k for i, k in ((1, .299), (3, .587), (5, .114))) > 150 else WHITE

# ---------- comparison and ranking ----------
def bars(p, x, y, w, h, labels, values, highlight="", label_w=130, fmt=_f, sort=True):
    """ranked horizontal bars"""
    d = sorted(zip(labels, values), key=lambda t: -t[1]) if sort else list(zip(labels, values))
    labels = [a for a, _ in d]; rh = h / len(d); mx = max(values)
    for i, (l, v) in enumerate(d):
        yy = y + i * rh + rh * .18; bw = (w - label_w - 70) * v / mx; c = _on(p, labels, highlight, i)
        p.T(x, yy + rh * .32 - 11, label_w - 10, l, 15, INK, 700, "right"); p.fill(x + label_w, yy, bw, rh * .64, c, 2, 90)
        p.T(x + label_w + bw + 10, yy + rh * .32 - 12, 0, fmt(v), 16, INK, 800)
def columns_grouped(p, x, y, w, h, labels, series, names, stacked=False, fmt=_f):
    """series = list of value lists; stacked=True for composition per category"""
    cols = [p.p.a, p.p.b, p.p.tint(p.p.g, .55), p.p.x]
    mx = max(map(sum, zip(*series))) if stacked else max(map(max, series)); gw = w / len(labels); base = y + h - 24
    for i, l in enumerate(labels):
        acc = 0
        for k, s in enumerate(series):
            bh = s[i] / mx * (h - 70)
            if stacked:
                p.fill(x + i*gw + gw*.2, base - acc - bh, gw*.6, bh - 2, cols[k], 1, 180); acc += bh
                if bh > 24: p.T(x + i*gw, base - acc + bh/2 - 10, gw, fmt(s[i]), 14, _ink(cols[k]), 800, "center")
            else:
                bw = gw * .72 / len(series); bx = x + i*gw + gw*.14 + k*bw
                p.fill(bx + 2, base - bh, bw - 4, bh, cols[k], 2, 180); p.T(bx - 10, base - bh - 22, bw + 20, fmt(s[i]), 13, INK, 800, "center")
        p.T(x + i*gw, base + 6, gw, l, 14, MUTE, 700, "center")
    legend(p, x, y, list(zip(names, cols)))
def legend(p, x, y, items, size=14):
    for name, c in items:
        p.add(box(x, y + 4, 13, 13, f"background:{c};border-radius:2px")); p.T(x + 20, y, 0, name, size, MUTE, 700); x += len(name) * size * .6 + 48
def diverging(p, x, y, w, h, labels, values, label_w=130, fmt=lambda v: f"{v:+g}"):
    """change above and below zero"""
    rh = h / len(labels); m = max(map(abs, values)); zx = x + label_w + (w - label_w) / 2; half = (w - label_w) / 2 - 56
    for i, (l, v) in enumerate(zip(labels, values)):
        yy = y + i*rh + rh*.2; bw = abs(v) / m * half; c = p.p.a if v >= 0 else p.p.b
        p.T(x, yy + rh*.3 - 11, label_w - 8, l, 15, INK, 700, "right"); p.fill(zx if v >= 0 else zx - bw, yy, bw, rh*.6, c, 1, 90)
        p.T(zx + bw + 8 if v >= 0 else zx - bw - 62, yy + rh*.3 - 11, 54, fmt(v), 15, INK, 800, "left" if v >= 0 else "right")
    p.rule(zx, y, zx, y + h, INK, 1.4)
def slope(p, x, y, w, h, labels, before, after, heads=("Before", "After"), highlight=""):
    mx, mn = max(before + after), min(before + after); Y = lambda v: y + 40 + (h - 60) * (1 - (v - mn) / ((mx - mn) or 1))
    x0, x1 = x + 150, x + w - 90
    p.T(x0 - 60, y, 120, heads[0], 15, MUTE, 800, "center"); p.T(x1 - 60, y, 120, heads[1], 15, MUTE, 800, "center")
    p.rule(x0, y + 28, x0, y + h); p.rule(x1, y + 28, x1, y + h)
    for i, l in enumerate(labels):
        c = _on(p, labels, highlight, i); p.draw(path(_d([(x0, Y(before[i])), (x1, Y(after[i]))]), stroke=c, sw=3.2 if c == p.p.a else 1.8))
        for xx, v in ((x0, before[i]), (x1, after[i])): p.draw(rect(xx - 5, Y(v) - 5, 10, 10, c, 1))
        p.T(x, Y(before[i]) - 11, 136, f"{l}  {_f(before[i])}", 14, INK, 800 if c == p.p.a else 500, "right"); p.T(x1 + 14, Y(after[i]) - 11, 0, _f(after[i]), 15, INK, 800)
def dumbbell(p, x, y, w, h, labels, a, b, names=("Before", "After"), label_w=130):
    mx = max(a + b) * 1.08; rh = (h - 30) / len(labels); X = lambda v: x + label_w + (w - label_w - 50) * v / mx
    legend(p, x + label_w, y, [(names[0], p.p.tint(p.p.g, .5)), (names[1], p.p.a)])
    for i, l in enumerate(labels):
        cy = y + 34 + i*rh + rh/2; p.T(x, cy - 11, label_w - 10, l, 15, INK, 700, "right"); p.rule(x + label_w, cy, x + w - 20, cy, sw=.8)
        p.add(box(min(X(a[i]), X(b[i])), cy - 4, abs(X(b[i]) - X(a[i])), 8, f"background:linear-gradient(90deg,{p.p.tint(p.p.a, .15)},{p.p.tint(p.p.a, .5)})"))
        p.draw(circle(X(a[i]), cy, 9, p.p.tint(p.p.g, .5))); p.draw(circle(X(b[i]), cy, 11, p.p.a)); p.T(X(max(a[i], b[i])) + 18, cy - 11, 0, _f(b[i]), 15, INK, 800)
def lollipop(p, x, y, w, h, labels, values, highlight=""):
    g = w / len(values); mx = max(values); base = y + h - 24
    for i, (l, v) in enumerate(zip(labels, values)):
        cx = x + g*i + g/2; top = base - v / mx * (h - 70); c = _on(p, labels, highlight, i)
        p.draw(path(_d([(cx, base), (cx, top)]), stroke=c, sw=4)); p.draw(circle(cx, top, 15, c)); p.T(cx - g/2, top - 40, g, _f(v), 15, INK, 800, "center"); p.T(cx - g/2, base + 6, g, l, 14, MUTE, 700, "center")
    p.rule(x, base, x + w, base, INK, 1.2)

# ---------- time ----------
def lines(p, x, y, w, h, years, series, names, highlight="", note=None, area=False, fmt=_f):
    """note = (series_index, point_index, "what happened here")"""
    mx = max(map(max, series)) * 1.12; L, R = x + 46, x + w - 110; base = y + h - 26
    X = lambda i: L + (R - L) * i / (len(years) - 1); Y = lambda v: base - (base - y - 10) * v / mx
    for k in range(5):
        v = mx * k / 4; p.rule(L, Y(v), R, Y(v), sw=.8); p.T(x, Y(v) - 9, 38, _f(round(v)), 12, MUTE, 600, "right")
    for i, t in enumerate(years): p.T(X(i) - 30, base + 6, 60, str(t), 13, MUTE, 700, "center")
    for k, s in enumerate(series):
        c = _on(p, names, highlight, k) if highlight else p.p.cycle(k); pts = [(X(i), Y(v)) for i, v in enumerate(s)]
        if area and (names[k] == highlight or (not highlight and k == 0)):
            gid = f"ar{int(x)}{int(y)}{k}"
            p.draw(f"<defs><linearGradient id='{gid}' x1='0' x2='0' y1='0' y2='1'><stop offset='0' stop-color='{c}' stop-opacity='.32'/><stop offset='1' stop-color='{c}' stop-opacity='0'/></linearGradient></defs><path d='{_d([(L, base)] + pts + [(R, base)], True)}' fill='url(#{gid})'/>")
        p.draw(path(_d(pts), stroke=c, sw=3.4 if names[k] == highlight else 2.4, extra="stroke-linejoin='round'"))
        p.draw(rect(pts[-1][0] - 5, pts[-1][1] - 5, 10, 10, c, 1)); p.T(R + 14, pts[-1][1] - 11, 0, f"{names[k]} {fmt(s[-1])}", 14, c if c == p.p.a else INK, 800)
    if note:
        k, i, t = note; px, py = X(i), Y(series[k][i]); ty = y if py - y > 70 else py + 40; tx = min(max(px - 190, L), R - 230)
        p.draw(path(_d([(px, ty + 44), (px, py - 14)]), stroke=INK, sw=1.4)); p.draw(path(_d([(px - 6, py - 16), (px + 6, py - 16), (px, py - 6)], True), fill=INK))
        p.outline(tx, ty, 230, 44, lift=True); p.T(tx + 10, ty + 12, 210, t, 14, INK, 700, "center")
def timeline(p, x, y, w, items, h=200):
    """items = [(date, title, detail)] alternating above and below one axis"""
    step = w / len(items); my = y + h / 2
    p.add(box(x, my - 3, w, 6, f"background:linear-gradient(90deg,{p.p.tint(p.p.a, .25)},{p.p.a})"))
    for i, (d, t, s) in enumerate(items):
        cx = x + step*i + step/2; up = i % 2 == 0; c = p.p.cycle(i)
        p.draw(path(_d([(cx, my), (cx, my - 26 if up else my + 26)]), stroke=c, sw=2)); p.draw(rect(cx - 9, my - 9, 18, 18, c, 2, f"transform='rotate(45 {cx} {my})'"))
        ty = my - 100 if up else my + 32
        p.T(cx - step*.75, ty, step*1.5, d, 20, c, 800, "center"); p.T(cx - step*.75, ty + 28, step*1.5, t, 15, INK, 800, "center"); p.T(cx - step*.75, ty + 48, step*1.5, s, 13, MUTE, 500, "center")

# ---------- part to whole ----------
def donut(p, cx, cy, r, labels, values, centre="", caption="", thick=.36, legend_x=None):
    cols = [p.p.a, p.p.b, p.p.tint(p.p.g, .55), p.p.x, p.p.tint(p.p.a, .45)]; tot = sum(values); a = 0; ri = r * (1 - thick)
    for i, v in enumerate(values):
        b = a + v / tot * 360; big = int(b - a > 180); o0, o1 = _xy(cx, cy, r, a + .8), _xy(cx, cy, r, b - .8); i1, i0 = _xy(cx, cy, ri, b - .8), _xy(cx, cy, ri, a + .8)
        p.draw(path(f"M{o0[0]:.1f},{o0[1]:.1f} A{r},{r} 0 {big} 1 {o1[0]:.1f},{o1[1]:.1f} L{i1[0]:.1f},{i1[1]:.1f} A{ri},{ri} 0 {big} 0 {i0[0]:.1f},{i0[1]:.1f} Z", fill=cols[i % 5])); a = b
    if centre: p.T(cx - ri, cy - r*.24, 2*ri, centre, r*.3, INK, 800, "center", 1.1); p.T(cx - ri, cy + r*.12, 2*ri, caption, 13, MUTE, 600, "center")
    lx = legend_x or cx + r + 30
    for i, (l, v) in enumerate(zip(labels, values)):
        yy = cy - len(labels) * 17 + i*34; p.add(box(lx, yy + 4, 14, 14, f"background:{cols[i % 5]};border-radius:2px")); p.T(lx + 22, yy, 0, f"{l}  {v / tot * 100:.0f}%", 15, INK, 700)
def waffle(p, x, y, size, pct, label="", c=None):
    u = size / 10
    for i in range(100):
        col, row = i % 10, 9 - i // 10
        p.add(box(x + col*u, y + row*u, u - 4, u - 4, f"background:{c or p.p.a if i < pct else p.p.tint(p.p.g, .16)};border-radius:2px"))
    p.T(x, y + size + 6, 0, f"{pct}%", 32, c or p.p.a, 800); p.T(x, y + size + 48, size, label, 14, MUTE, 500)
def treemap(p, x, y, w, h, labels, values):
    d = sorted(zip(values, labels), reverse=True)
    for i, (r, (v, l)) in enumerate(zip(squarify([v for v, _ in d], x, y, w, h), d)):
        rx, ry, rw, rh = r; c = mix(p.p.a, "#ffffff", min(.72, i * .13)); p.add(box(rx, ry, rw - 3, rh - 3, f"background:{c};border-radius:2px"))
        if rw > 70 and rh > 44: p.T(rx + 10, ry + 8, rw - 20, l, 15, _ink(c), 800); p.T(rx + 10, ry + 30, rw - 20, _f(v), 13, _ink(c), 600)

# ---------- relationship and distribution ----------
def heatmap(p, x, y, w, h, rows, cols, values, label_w=110):
    mx = max(map(max, values)); mn = min(map(min, values)); cw, ch = (w - label_w) / len(cols), (h - 26) / len(rows)
    for j, c in enumerate(cols): p.T(x + label_w + j*cw, y, cw, c, 13, MUTE, 800, "center")
    for i, r in enumerate(rows):
        p.T(x, y + 26 + i*ch + ch/2 - 10, label_w - 8, r, 14, INK, 700, "right")
        for j, v in enumerate(values[i]):
            c = p.p.tint(p.p.a, .08 + .92 * (v - mn) / ((mx - mn) or 1)); p.add(box(x + label_w + j*cw + 1.5, y + 26 + i*ch + 1.5, cw - 3, ch - 3, f"background:{c};border-radius:2px"))
            p.T(x + label_w + j*cw, y + 26 + i*ch + ch/2 - 10, cw, _f(v), 13, _ink(c), 700, "center")
def scatter(p, x, y, w, h, points, xlab="", ylab="", quadrants=()):
    """points = [(x, y, label, highlighted)]; quadrants = (top-left, top-right, bottom-left, bottom-right)"""
    xs, ys = [a[0] for a in points], [a[1] for a in points]
    lo = lambda v: min(v) - (max(v) - min(v)) * .12; hi = lambda v: max(v) + (max(v) - min(v)) * .12
    L, B = x + 26, y + h - 26; X = lambda v: L + (x + w - L) * (v - lo(xs)) / (hi(xs) - lo(xs)); Y = lambda v: B - (B - y) * (v - lo(ys)) / (hi(ys) - lo(ys))
    if quadrants:
        mx, my = (L + x + w) / 2, (y + B) / 2; p.soft(mx, y, x + w - mx, my - y, p.p.a, .1); p.rule(mx, y, mx, B, dash="6 5"); p.rule(L, my, x + w, my, dash="6 5")
        for t, (qx, qy, al) in zip(quadrants, ((L + 8, y + 6, "left"), (x + w - 208, y + 6, "right"), (L + 8, B - 26, "left"), (x + w - 208, B - 26, "right"))): p.T(qx, qy, 200, t, 13, MUTE, 800, al)
    p.rule(L, B, x + w, B, INK, 1.2); p.rule(L, y, L, B, INK, 1.2)
    for a, b, l, on in points:
        c = p.p.a if on else p.p.tint(p.p.g, .55); p.draw(circle(X(a), Y(b), 9 if on else 7, c, "#ffffff", 2))
        if l: p.T(X(a) + 13, Y(b) - 10, 0, l, 14 if on else 12, INK if on else MUTE, 800 if on else 600)
    p.T(L, B + 6, x + w - L, xlab + " →", 13, MUTE, 700, "right"); p.T(x + 32, y - 22, 0, "↑ " + ylab, 13, MUTE, 700)
def radar(p, cx, cy, r, axes, series, names):
    n = len(axes); P = lambda i, v: _xy(cx, cy, r * v, 360 * i / n)
    for k in (.25, .5, .75, 1): p.draw(path(_d([P(i, k) for i in range(n)], True), stroke=p.p.tint(p.p.g, .2), sw=1))
    for i, a in enumerate(axes):
        p.draw(path(_d([(cx, cy), P(i, 1)]), stroke=p.p.tint(p.p.g, .2), sw=1)); lx, ly = P(i, 1.2); p.T(lx - 60, ly - 9, 120, a, 13, INK, 700, "center")
    for k, s in enumerate(series):
        c = p.p.cycle(k); p.draw(path(_d([P(i, v) for i, v in enumerate(s)], True), fill=c, stroke=c, sw=2.4, extra="fill-opacity='.16'"))
    legend(p, cx - r, cy + r * 1.34, [(n_, p.p.cycle(k)) for k, n_ in enumerate(names)])

# ---------- contribution, target, stages ----------
def waterfall(p, x, y, w, h, steps, total_label="Total"):
    """steps = [(label, change)]; first entry is the starting value"""
    run = []; t = 0
    for i, (l, v) in enumerate(steps): run.append((l, t if i else 0, (t + v) if i else v, v, i == 0)); t = t + v if i else v
    run.append((total_label, 0, t, t, True)); mx = max(max(a, b) for _, a, b, _, _ in run); g = w / len(run); base = y + h - 24; Y = lambda v: base - v / mx * (h - 60)
    for i, (l, a, b, v, tot) in enumerate(run):
        c = p.p.g if tot else (p.p.a if v >= 0 else p.p.b)
        p.fill(x + g*i + g*.18, Y(max(a, b)), g*.64, abs(Y(a) - Y(b)), c, 1, 180); p.T(x + g*i, Y(max(a, b)) - 22, g, _f(v) if tot else f"{v:+g}", 14, INK, 800, "center"); p.T(x + g*i, base + 6, g, l, 13, MUTE, 700, "center")
        if i < len(run) - 1: p.rule(x + g*i + g*.82, Y(b), x + g*(i+1) + g*.18, Y(b), INK, .9, "3 3")
def bullet(p, x, y, w, rows, label_w=150, rh=52):
    """rows = [(label, actual, target, max)]"""
    for i, (l, v, t, m) in enumerate(rows):
        yy = y + i*rh; bw = w - label_w - 70; p.T(x, yy + 5, label_w - 10, l, 15, INK, 700, "right")
        for frac, tint in ((1, .1), (.75, .17), (.5, .25)): p.add(box(x + label_w, yy, bw*frac, 30, f"background:{p.p.tint(p.p.g, tint)}"))
        p.fill(x + label_w, yy + 9, bw * v / m, 12, p.p.a, 1, 90); p.add(box(x + label_w + bw*t/m - 2, yy + 2, 4, 26, f"background:{INK}")); p.T(x + label_w + bw + 12, yy + 4, 0, _f(v), 17, INK, 800)
def gauge(p, cx, cy, r, frac, value, caption=""):
    def arc(a, b, c, sw): s, e = _xy(cx, cy, r, a), _xy(cx, cy, r, b); p.draw(path(f"M{s[0]:.1f},{s[1]:.1f} A{r},{r} 0 {int(b - a > 180)} 1 {e[0]:.1f},{e[1]:.1f}", stroke=c, sw=sw))
    arc(-110, 110, p.p.tint(p.p.g, .18), r*.22); arc(-110, -110 + 220 * max(.01, min(frac, 1)), p.p.a, r*.22)
    p.T(cx - r, cy - r*.25, 2*r, value, r*.38, INK, 800, "center", 1.1); p.T(cx - r, cy + r*.25, 2*r, caption, 13, MUTE, 600, "center")
def funnel(p, x, y, w, h, stages, values):
    rh = h / len(stages); mx = max(values); cx = x + w * .34
    for i, (s, v) in enumerate(zip(stages, values)):
        a = w*.66 * v / mx / 2; nxt = values[i+1] if i < len(values) - 1 else v * .82; b = w*.66 * nxt / mx / 2; yy = y + i*rh
        c = mix(p.p.a, "#ffffff", i * .12); p.draw(path(_d([(cx - a, yy), (cx + a, yy), (cx + b, yy + rh - 4), (cx - b, yy + rh - 4)], True), fill=c))
        p.T(cx - a, yy + rh/2 - 16, 2*a, _f(v), 20, _ink(c), 800, "center"); p.T(x + w*.7, yy + rh/2 - 14, w*.3, s, 15, INK, 700)
        if i: p.T(x + w*.7, yy + rh/2 + 6, w*.3, f"{v / values[i-1] * 100:.0f}% of previous", 12, MUTE, 500)

# ---------- concept diagrams ----------
def cycle(p, cx, cy, r, items, centre=""):
    """items = [(icon, label)] around a loop with arc arrows"""
    n = len(items)
    for i, (ic, l) in enumerate(items):
        a = 360 * i / n; s, e = _xy(cx, cy, r, a + 24), _xy(cx, cy, r, a + 360/n - 27); c = p.p.cycle(i)
        p.draw(path(f"M{s[0]:.1f},{s[1]:.1f} A{r},{r} 0 0 1 {e[0]:.1f},{e[1]:.1f}", stroke=p.p.tint(c, .5), sw=10))
        tip = _xy(cx, cy, r, a + 360/n - 17); p.draw(path(_d([_xy(cx, cy, r - 13, a + 360/n - 28), tip, _xy(cx, cy, r + 13, a + 360/n - 28)], True), fill=p.p.tint(c, .5)))
    for i, (ic, l) in enumerate(items):
        px, py = _xy(cx, cy, r, 360 * i / n); p.badge(ic, px, py, 34, p.p.cycle(i))
        lx, ly = _xy(cx, cy, r + (58 if i % 2 == 0 else 100), 360 * i / n); p.T(lx - 85, ly - 10, 170, l, 15, INK, 800, "center")
    if centre: p.T(cx - r*.6, cy - 18, r*1.2, centre, 22, p.p.a, 800, "center")
def hub(p, cx, cy, items, centre, rx=260, ry=170):
    n = len(items)
    for i, (ic, l) in enumerate(items):
        a = math.radians(360 * i / n - 90); px, py = cx + rx * math.cos(a), cy + ry * math.sin(a)
        p.draw(path(_d([(cx, cy), (px, py)]), stroke=p.p.tint(p.p.g, .35), sw=2)); p.badge(ic, px, py, 28, p.p.cycle(i)); p.T(px - 80, py + 34, 160, l, 14, INK, 800, "center")
    p.draw(circle(cx, cy, 74, p.p.a)); p.T(cx - 66, cy - 20, 132, centre, 17, WHITE, 800, "center")
def pyramid(p, x, y, w, h, levels):
    """levels = [(title, note)] from top to base"""
    n = len(levels); rh = h / n; cx = x + w*.32
    for i, (t, s) in enumerate(levels):
        a, b = w*.32 * i / n + 14, w*.32 * (i + 1) / n + 14; yy = y + i*rh; c = mix(p.p.a, "#ffffff", i * .14)
        p.draw(path(_d([(cx - a, yy), (cx + a, yy), (cx + b, yy + rh - 4), (cx - b, yy + rh - 4)], True), fill=c))
        p.rule(cx + b + 8, yy + rh/2, x + w*.66, yy + rh/2, sw=1, dash="4 4"); p.T(x + w*.68, yy + rh/2 - 20, w*.32, t, 16, INK, 800); p.T(x + w*.68, yy + rh/2 + 2, w*.32, s, 13, MUTE, 500)
def tree(p, x, y, w, root, branches, h=260):
    """branches = [(title, [leaf, ...])]"""
    n = len(branches); g = w / n; p.node(x + w/2 - 130, y, 260, 48, root, kind="end")
    for i, (t, leaves) in enumerate(branches):
        cx = x + g*i + g/2; c = p.p.cycle(i); p.elbow([(x + w/2, y + 48), (x + w/2, y + 72), (cx, y + 72), (cx, y + 100)])
        p.node(cx - g*.42, y + 102, g*.84, 46, t, c=c)
        for j, l in enumerate(leaves):
            yy = y + 160 + j*38; p.soft(cx - g*.42, yy, g*.84, 32, c, .12); p.T(cx - g*.42, yy + 6, g*.84, l, 14, INK, 600, "center")
def venn(p, cx, cy, r, labels, centre=""):
    for i, l in enumerate(labels):
        a = [-90, 150, 30][i] if len(labels) == 3 else [180, 0][i]; rad = math.radians(a); px, py = cx + r*.62*math.cos(rad), cy + r*.62*math.sin(rad)
        p.draw(circle(px, py, r, p.p.cycle(i), extra="fill-opacity='.24'"))
        p.T(px + r*.5*math.cos(rad) - 75, py + r*.5*math.sin(rad) - 10, 150, l, 16, INK, 800, "center")
    if centre: p.T(cx - r*.45, cy - 10, r*.9, centre, 15, INK, 800, "center")
