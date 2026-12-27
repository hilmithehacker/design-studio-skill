"""Rich HTML/SVG visual components for build_studio.py. All coordinates are page pixels.
Shapes are SVG; every label is an HTML element with class "t", so it stays editable in PPTX."""
import json, math, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ICONS = json.loads((HERE.parent / "assets/icons.json").read_text(encoding="utf-8"))

# ---------- basics ----------
def mix(a, b, t):
    a, b = [[int(c[i:i+2], 16) for i in (1, 3, 5)] for c in (a, b)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def box(x, y, w, h, style="", inner=""):
    return f"<div class='a' style='left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;{style}'>{inner}</div>"
def text(x, y, w, s, size, color, weight=500, align="left", extra="", lh=1.25):
    ww = f"width:{w:.1f}px;" if w else "white-space:pre;"
    return (f"<div class='a t' style='left:{x:.1f}px;top:{y:.1f}px;{ww}font-size:{size}px;color:{color};font-weight:{weight};"
            f"text-align:{align};line-height:{lh};{extra}'>{s}</div>")
def svg(body, W=1600, H=900, style=""):
    return f"<svg class='a' style='left:0;top:0;overflow:visible;{style}' width='{W}' height='{H}' viewBox='0 0 {W} {H}'>{body}</svg>"
def path(d, fill="none", stroke="none", sw=0, extra=""):
    return f"<path d='{d}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' {extra}/>"
def circle(x, y, r, fill="none", stroke="none", sw=0, extra=""):
    return f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' {extra}/>"
def rect(x, y, w, h, fill, r=0, extra=""):
    return f"<rect x='{x:.1f}' y='{y:.1f}' width='{max(w,0):.1f}' height='{max(h,0):.1f}' rx='{r}' fill='{fill}' {extra}/>"
def poly(pts, close=False): return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if close else "")
def grad(id_, c1, c2, o1=1, o2=1, vert=True):
    return (f"<defs><linearGradient id='{id_}' x1='0' y1='0' x2='{0 if vert else 1}' y2='{1 if vert else 0}'>"
            f"<stop offset='0' stop-color='{c1}' stop-opacity='{o1}'/><stop offset='1' stop-color='{c2}' stop-opacity='{o2}'/></linearGradient></defs>")
def icon(name, x, y, size, color, sw=1.8):
    s = size / 24
    body = "".join(path(poly(p), stroke=color, sw=sw, extra="stroke-linecap='round' stroke-linejoin='round'") for p in ICONS.get(name, []))
    return f"<g transform='translate({x:.1f},{y:.1f}) scale({s:.3f})'>{body}</g>"
def badge(name, cx, cy, r, c1, c2, uid):
    return grad(uid, c1, c2) + circle(cx, cy, r, f"url(#{uid})") + icon(name, cx - r * .55, cy - r * .55, r * 1.1, "#fff")

# ---------- ornaments ----------
def contours(cx, cy, color, n=12, r0=40, gap=30, opacity=.16, seed=1.7):
    out = ""
    for i in range(n):
        r = r0 + i * gap
        pts = [(cx + (r * (1 + .10 * math.sin(3 * a + seed + i * .23) + .06 * math.sin(5 * a - i * .31))) * math.cos(a),
                cy + (r * (1 + .10 * math.sin(2 * a + seed * 2 + i * .17))) * math.sin(a)) for a in [k / 90 * math.tau for k in range(90)]]
        out += path(poly(pts, True), stroke=color, sw=1.3, extra=f"opacity='{opacity}'")
    return out
def dots(x, y, nx, ny, color, step=15, r=2, opacity=.4):
    return "".join(circle(x + i * step, y + j * step, r, color, extra=f"opacity='{opacity}'") for i in range(nx) for j in range(ny))
def blob(cx, cy, r, fill, opacity=1, seed=2.0):
    pts = [(cx + r * (1 + .14 * math.sin(3 * a + seed) + .08 * math.sin(2 * a - seed)) * math.cos(a),
            cy + r * (1 + .12 * math.cos(3 * a + seed * 1.6)) * math.sin(a)) for a in [k / 120 * math.tau for k in range(120)]]
    return path(poly(pts, True), fill, extra=f"opacity='{opacity}'")

# ---------- charts ----------
def smooth(pts):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        d += f" C{p1[0]+(p2[0]-p0[0])/6:.1f},{p1[1]+(p2[1]-p0[1])/6:.1f} {p2[0]-(p3[0]-p1[0])/6:.1f},{p2[1]-(p3[1]-p1[1])/6:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d
def spark(x, y, w, h, values, color, uid, fill=True):
    lo, hi = min(values), max(values); k = (hi - lo) or 1
    p = [(x + i * w / (len(values) - 1), y + h - (v - lo) / k * h) for i, v in enumerate(values)]
    out = ""
    if fill: out += grad(uid, color, color, .32, 0) + path(smooth(p) + f" L{x+w},{y+h+6} L{x},{y+h+6} Z", f"url(#{uid})")
    return out + path(smooth(p), stroke=color, sw=2.6) + circle(*p[-1], 4.5, color, "#fff", 2)
def donut(cx, cy, r, thick, values, colors, gap=2.2):
    out, a = "", -90
    tot = sum(values)
    for v, c in zip(values, colors):
        b = a + v / tot * 360
        p = lambda ang, rr: (cx + rr * math.cos(math.radians(ang)), cy + rr * math.sin(math.radians(ang)))
        a1, b1 = a + gap / 2, b - gap / 2; big = 1 if b1 - a1 > 180 else 0
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = p(a1, r), p(b1, r), p(b1, r - thick), p(a1, r - thick)
        out += path(f"M{x1:.1f},{y1:.1f} A{r},{r} 0 {big} 1 {x2:.1f},{y2:.1f} L{x3:.1f},{y3:.1f} A{r-thick},{r-thick} 0 {big} 0 {x4:.1f},{y4:.1f} Z", c)
        a = b
    return out
def gauge(cx, cy, r, frac, c1, c2, track, uid, thick=22):
    pt = lambda f: (cx - r * math.cos(f * math.pi), cy - r * math.sin(f * math.pi))
    arc = lambda f: f"M{pt(0)[0]:.1f},{pt(0)[1]:.1f} A{r},{r} 0 0 1 {pt(f)[0]:.1f},{pt(f)[1]:.1f}"
    return (grad(uid, c1, c2, vert=False) + path(arc(1), stroke=track, sw=thick, extra="stroke-linecap='round'")
            + path(arc(frac), stroke=f"url(#{uid})", sw=thick, extra="stroke-linecap='round'") + circle(*pt(frac), thick * .32, "#fff"))
def radar(cx, cy, r, series, colors, ink):
    n = len(series[0]); ang = lambda i: -math.pi / 2 + i / n * math.tau
    pt = lambda i, v: (cx + r * v * math.cos(ang(i)), cy + r * v * math.sin(ang(i)))
    out = "".join(path(poly([pt(i, k) for i in range(n)], True), mix("#ffffff", ink, .03) if k == 1 else "none", mix("#ffffff", ink, .14), 1) for k in (1, .75, .5, .25))
    out += "".join(path(poly([(cx, cy), pt(i, 1)]), stroke=mix("#ffffff", ink, .14), sw=1) for i in range(n))
    for s, c in zip(series, colors):
        p = [pt(i, v / 100) for i, v in enumerate(s)]
        out += path(poly(p, True), c, c, 2.4, "fill-opacity='.18'") + "".join(circle(x, y, 4, c, "#fff", 1.5) for x, y in p)
    return out, [pt(i, 1.17) for i in range(n)]
def squarify(values, x, y, w, h):
    """binary-split treemap: list of (x, y, w, h) in input order (values sorted descending)"""
    if len(values) == 1: return [(x, y, w, h)]
    tot, acc, i = sum(values), 0, 0
    while i < len(values) - 1 and acc + values[i] / 2 < tot / 2: acc += values[i]; i += 1
    i = max(i, 1); f = sum(values[:i]) / tot
    if w >= h: return squarify(values[:i], x, y, w * f, h) + squarify(values[i:], x + w * f, y, w * (1 - f), h)
    return squarify(values[:i], x, y, w, h * f) + squarify(values[i:], x, y + h * f, w, h * (1 - f))
def ribbon(x1, y1, x2, y2, t, color, opacity=.45):
    m = (x1 + x2) / 2
    return path(f"M{x1},{y1:.1f} C{m},{y1:.1f} {m},{y2:.1f} {x2},{y2:.1f} L{x2},{y2+t:.1f} C{m},{y2+t:.1f} {m},{y1+t:.1f} {x1},{y1+t:.1f} Z", color, extra=f"opacity='{opacity}'")
def link(x1, y1, x2, y2, color, sw=2.2):
    m = (x1 + x2) / 2
    return path(f"M{x1},{y1} C{m},{y1} {m},{y2} {x2},{y2}", stroke=color, sw=sw) + circle(x1, y1, 4, color) + path(f"M{x2-9},{y2-6} L{x2},{y2} L{x2-9},{y2+6}", stroke=color, sw=sw)

# ---------- maps ----------
class Region:
    """GeoJSON polygons fitted into a box. centroids are page pixels."""
    def __init__(self, file, x, y, w, h):
        g = json.loads(pathlib.Path(file).read_text(encoding="utf-8"))
        self.names, self.values, raw = [], [], []
        for f in g["features"]:
            geo = f["geometry"]; polys = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
            raw.append([p[0] for p in polys]); pr = f["properties"]
            self.names.append(pr.get("name", "")); self.values.append(float(pr.get("value", 0)))
        xs = [c[0] for f in raw for r in f for c in r]; ys = [c[1] for f in raw for r in f for c in r]
        k = math.cos(math.radians((min(ys) + max(ys)) / 2)) if abs(max(ys)) <= 90 else 1
        s = min(w / ((max(xs) - min(xs)) * k), h / (max(ys) - min(ys)))
        ox = x + (w - (max(xs) - min(xs)) * k * s) / 2; oy = y + (h - (max(ys) - min(ys)) * s) / 2
        self.rings = [[[(ox + (c[0] - min(xs)) * k * s, oy + (max(ys) - c[1]) * s) for c in r] for r in f] for f in raw]
        self.box = (ox, oy, (max(xs) - min(xs)) * k * s, (max(ys) - min(ys)) * s)
        self.centroids = [self._centroid(max(f, key=lambda r: abs(self._area(r)))) for f in self.rings]
    @staticmethod
    def _area(r): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2
    def _centroid(self, r):
        a = self._area(r) or 1e-9
        cx = sum((p[0] + q[0]) * (p[0] * q[1] - q[0] * p[1]) for p, q in zip(r, r[1:] + r[:1])) / (6 * a)
        cy = sum((p[1] + q[1]) * (p[0] * q[1] - q[0] * p[1]) for p, q in zip(r, r[1:] + r[:1])) / (6 * a)
        return cx, cy
    def classes(self, n=5):
        s = sorted(self.values); br = [s[min(len(s) - 1, int(len(s) * i / n))] for i in range(1, n)]
        return [sum(v >= b for b in br) for v in self.values], [s[0]] + br + [s[-1]]
    def d(self, i, f=lambda p: p): return " ".join(poly([f(p) for p in r], True) for r in self.rings[i])
    def flat(self, ramp, stroke="#fff", sw=1.4, shadow=True):
        cls, _ = self.classes(len(ramp))
        out = ""
        if shadow: out += "".join(path(self.d(i), "#0b1730", extra="opacity='.16' transform='translate(7,12)'") for i in range(len(self.names)))
        return out + "".join(path(self.d(i), ramp[c], stroke, sw, "stroke-linejoin='round'") for i, c in enumerate(cls))
    def iso(self, cx, cy, scale=1.0, squash=.52, rot=-.38):
        """return projection function: rotate + squash around region centre, placed at cx, cy"""
        bx, by, bw, bh = self.box; mx, my = bx + bw / 2, by + bh / 2
        def f(p):
            dx, dy = (p[0] - mx) * scale, (p[1] - my) * scale
            return (cx + dx * math.cos(rot) - dy * math.sin(rot), cy + (dx * math.sin(rot) + dy * math.cos(rot)) * squash)
        return f
    def extrude(self, f, heights, tops, side, stroke="#ffffff"):
        out = ""
        order = sorted(range(len(self.names)), key=lambda i: f(self.centroids[i])[1])
        for i in order:
            h = heights[i]
            for r in self.rings[i]:
                q = [f(p) for p in r]
                for a, b in zip(q, q[1:] + q[:1]):
                    out += path(poly([a, b, (b[0], b[1] - h), (a[0], a[1] - h)], True), mix(tops[i], side, .5 if b[0] > a[0] else .68))
            out += path(self.d(i, lambda p: (f(p)[0], f(p)[1] - h)), tops[i], stroke, .9)
        return out
