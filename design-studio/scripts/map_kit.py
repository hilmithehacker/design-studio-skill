"""Annotated and creative maps inside any consult_kit Page, from real GeoJSON.
Layer in this order: underlay, base or one main technique, highlight, points and flows,
callouts, then north, scale and legend. One main technique per map.

    from map_kit import *
    m = GeoMap(p, "areas.geojson", 48, 200, 900, 620, value="value", name="name")
    m.choropleth(); m.highlight(["District A"]); m.callout("District A", 1000, 260, "District A", "42 sites")
    m.north(); m.scalebar()

Coordinates are lon/lat (EPSG:4326). Text stays editable in PPTX. See references/29_visual_kit.md.
"""
import json, math, pathlib, random
from consult_kit import INK, MUTE, WHITE
from viz import mix, box, path, circle, rect, icon, ICONS
from chart_kit import _d, _f, _ink

HALO = "text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 3px #fff,0 0 5px #fff;"

class GeoMap:
    def __init__(s, page, src, x, y, w, h, value="value", name="name", pad=8, bounds=None):
        s.p, s.x, s.y, s.w, s.h = page, x, y, w, h
        d = json.loads(pathlib.Path(src).read_text(encoding="utf-8")) if isinstance(src, (str, pathlib.Path)) else src
        s.names, s.values, s.props, raw = [], [], [], []
        for f in d["features"]:
            g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            raw.append([q[0] for q in polys]); pr = f["properties"]; s.props.append(pr)
            s.names.append(str(pr.get(name, ""))); s.values.append(float(pr.get(value) or 0))
        xs = [c[0] for f in raw for r in f for c in r]; ys = [c[1] for f in raw for r in f for c in r]
        x0, y0, x1, y1 = bounds or (min(xs), min(ys), max(xs), max(ys))
        s.k = math.cos(math.radians((y0 + y1) / 2))
        s.s = min((w - 2*pad) / ((x1 - x0) * s.k), (h - 2*pad) / (y1 - y0))
        s.ox = x + (w - (x1 - x0) * s.k * s.s) / 2; s.oy = y + (h - (y1 - y0) * s.s) / 2; s.x0, s.y1 = x0, y1
        s.rings = [[[s.xy(c[0], c[1]) for c in r] for r in f] for f in raw]
        s.centres = [s._centroid(max(f, key=lambda r: abs(s._area(r)))) for f in s.rings]

    # ---------- geometry ----------
    def xy(s, lon, lat): return (s.ox + (lon - s.x0) * s.k * s.s, s.oy + (s.y1 - lat) * s.s)
    def at(s, where):
        """area name, (lon, lat) pair"""
        return s.centres[s.names.index(where)] if isinstance(where, str) else s.xy(*where)
    @staticmethod
    def _area(r): return sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(r, r[1:] + r[:1])) / 2
    def _centroid(s, r):
        a = s._area(r) or 1e-9
        return tuple(sum((q[0][i] + q[1][i]) * (q[0][0]*q[1][1] - q[1][0]*q[0][1]) for q in zip(r, r[1:] + r[:1])) / (6*a) for i in (0, 1))
    def path_of(s, i): return " ".join(_d(r, True) for r in s.rings[i])
    def inside(s, px, py, i):
        hit = False
        for r in s.rings[i]:
            for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
                if (ay > py) != (by > py) and px < (bx - ax) * (py - ay) / (by - ay) + ax: hit = not hit
        return hit
    def _shapes(s, fills, stroke="#ffffff", sw=1.4, extra=""):
        s.p.draw("".join(path(s.path_of(i), fills[i], stroke, sw, "stroke-linejoin='round' " + extra) for i in range(len(s.names))))

    # ---------- base and area techniques ----------
    def underlay(s, image, lonlat_bounds, opacity=1):
        """basemap or satellite picture with known (west, south, east, north)"""
        from cover_kit import data_uri
        (ax, ay), (bx, by) = s.xy(lonlat_bounds[0], lonlat_bounds[3]), s.xy(lonlat_bounds[2], lonlat_bounds[1])
        s.p.add(box(s.x, s.y, s.w, s.h, "overflow:hidden", f"<img src='{data_uri(image)}' style='position:absolute;left:{ax-s.x}px;top:{ay-s.y}px;width:{bx-ax}px;height:{by-ay}px;opacity:{opacity}'>"))
    def shadow(s, dx=8, dy=12, opacity=.16):
        s.p.draw("".join(path(s.path_of(i), "#101828", extra=f"opacity='{opacity}' transform='translate({dx},{dy})'") for i in range(len(s.names))))
    def base(s, fill=None, lift=True, stroke="#ffffff"):
        if lift: s.shadow()
        s._shapes([fill or s.p.p.tint(s.p.p.g, .16)] * len(s.names), stroke)
    def ramp(s, n, c=None): return [s.p.p.tint(c or s.p.p.a, .1 + .9*i/(n - 1)) for i in range(n)]
    def breaks(s, n=5, method="quantile"):
        v = sorted(s.values)
        br = [v[min(len(v)-1, len(v)*i//n)] for i in range(1, n)] if method == "quantile" else [v[0] + (v[-1]-v[0])*i/n for i in range(1, n)]
        return br, v[0], v[-1]
    def choropleth(s, n=5, method="quantile", colors=None, legend_xy=None, title="", fmt=_f, lift=True):
        br, lo, hi = s.breaks(n, method); colors = colors or s.ramp(n)
        if lift: s.shadow()
        s._shapes([colors[sum(v >= b for b in br)] for v in s.values])
        if legend_xy:
            edges = [lo] + br + [hi]; s.legend(*legend_xy, [(f"{fmt(edges[i])} – {fmt(edges[i+1])}", colors[i]) for i in range(n)], title)
    def categorical(s, key, colors, legend_xy=None, title=""):
        """colors = {category: colour}"""
        s.shadow(); s._shapes([colors.get(str(pr.get(key)), s.p.p.tint(s.p.p.g, .15)) for pr in s.props])
        if legend_xy: s.legend(*legend_xy, list(colors.items()), title)
    def bivariate(s, key_a, key_b, legend_xy=None, labels=("A", "B")):
        """two variables, 3 x 3 colour grid"""
        def cls(k):
            v = sorted(float(pr[k]) for pr in s.props); q = [v[len(v)//3], v[2*len(v)//3]]
            return [sum(float(pr[k]) >= b for b in q) for pr in s.props]
        grid = lambda i, j: mix(mix("#e9e9ec", s.p.p.a, i/2), s.p.p.b, j/2*.55)
        a, b = cls(key_a), cls(key_b); s._shapes([grid(a[i], b[i]) for i in range(len(s.names))])
        if legend_xy:
            lx, ly = legend_xy
            for i in range(3):
                for j in range(3): s.p.add(box(lx + i*26, ly + (2-j)*26, 25, 25, f"background:{grid(i, j)}"))
            s.p.T(lx, ly + 84, 0, labels[0] + " →", 13, INK, 700); s.p.T(lx + 88, ly + 28, 0, "↑ " + labels[1], 13, INK, 700)
    def highlight(s, names, c=None, dim=.62):
        """fade everything else, lift the chosen areas with shadow and an outline"""
        c = c or s.p.p.a; ids = [s.names.index(n) for n in names]
        s.p.draw("".join(path(s.path_of(i), "#ffffff", extra=f"opacity='{dim}'") for i in range(len(s.names)) if i not in ids))
        s.p.draw("".join(path(s.path_of(i), "#101828", extra="opacity='.22' transform='translate(5,8)'") for i in ids))
        s.p.draw("".join(path(s.path_of(i), c, "#ffffff", 4) + path(s.path_of(i), "none", mix(c, "#000000", .3), 1.6) for i in ids))
    def extrude(s, key=None, height=110, c=None, squash=.56, rot=-.34, colors=None):
        """tilted 3D view; use alone, not with flat layers"""
        vals = [float(pr[key]) for pr in s.props] if key else s.values; mx = max(vals) or 1
        mx_, my_ = s.x + s.w/2, s.y + s.h/2
        def f(q):
            dx, dy = (q[0]-mx_)*.86, (q[1]-my_)*.86
            return (mx_ + dx*math.cos(rot) - dy*math.sin(rot), my_ + height*.35 + (dx*math.sin(rot) + dy*math.cos(rot))*squash)
        base = c or s.p.p.a; out = ""
        for i in sorted(range(len(vals)), key=lambda i: f(s.centres[i])[1]):
            h = vals[i]/mx*height + 6; top = colors[i] if colors else s.p.p.tint(base, .18 + .82*vals[i]/mx)
            for r in s.rings[i]:
                q = [f(a) for a in r]
                for a, b in zip(q, q[1:] + q[:1]):
                    out += path(_d([a, b, (b[0], b[1]-h), (a[0], a[1]-h)], True), mix(top, "#101828", .28 if b[0] > a[0] else .46))
            out += path(" ".join(_d([(f(a)[0], f(a)[1]-h) for a in r], True) for r in s.rings[i]), top, "#ffffff", .9)
        s.p.draw(out)
        s.iso = {n: (f(s.centres[i])[0], f(s.centres[i])[1] - (vals[i]/mx*height + 6)) for i, n in enumerate(s.names)}

    # ---------- symbols ----------
    def bubbles(s, values=None, max_r=34, c=None, labels=False, legend_xy=None):
        v = values or s.values; mx = max(v); c = c or s.p.p.a
        for i in sorted(range(len(v)), key=lambda i: -v[i]):
            px, py = s.centres[i]; r = max(3, max_r * (v[i]/mx)**.5)
            s.p.draw(circle(px, py, r, c, "#ffffff", 1.6, "fill-opacity='.72'"))
            if labels and r > 17: s.p.T(px - r, py - 9, 2*r, _f(v[i]), 13, WHITE, 800, "center")
        if legend_xy:
            lx, ly = legend_xy
            for k in (1, .5, .2):
                r = max_r * k**.5; s.p.draw(circle(lx + max_r, ly + 2*max_r - r, r, "none", INK, 1)); s.p.T(lx + 2*max_r + 12, ly + 2*max_r - 2*r - 8, 0, _f(mx*k), 12, MUTE, 700)
    def spikes(s, values=None, height=90, c=None):
        v = values or s.values; mx = max(v); c = c or s.p.p.a
        for i in sorted(range(len(v)), key=lambda i: s.centres[i][1]):
            px, py = s.centres[i]; hh = height * v[i]/mx
            s.p.draw(path(_d([(px-8, py), (px, py-hh), (px+8, py)], True), c, c, 1.2, "fill-opacity='.5'"))
    def dot_density(s, per_dot, values=None, c=None, r=2.6, seed=4):
        rnd = random.Random(seed); v = values or s.values; out = ""
        for i, val in enumerate(v):
            pts = [a for ring in s.rings[i] for a in ring]; xs, ys = [a[0] for a in pts], [a[1] for a in pts]; n = int(val/per_dot); tries = 0
            while n > 0 and tries < 4000:
                tries += 1; px, py = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
                if s.inside(px, py, i): out += circle(px, py, r, c or s.p.p.a); n -= 1
        s.p.draw(out)
    def heat(s, lonlats, radius=60, c=None, strength=.55):
        """soft density from points"""
        c = c or s.p.p.a; gid = f"ht{int(s.x)}{int(s.y)}"
        body = f"<defs><radialGradient id='{gid}'><stop offset='0' stop-color='{c}' stop-opacity='{strength}'/><stop offset='1' stop-color='{c}' stop-opacity='0'/></radialGradient></defs>"
        s.p.draw(body + "".join(circle(*s.xy(*q), radius, f"url(#{gid})") for q in lonlats))
    def hexbin(s, lonlats, size=22, colors=None):
        colors = colors or s.ramp(4); bins = {}
        for q in lonlats:
            px, py = s.xy(*q); j = round(py / (size*1.5)); i = round((px - (j % 2)*size*.866) / (size*1.732))
            bins[i, j] = bins.get((i, j), 0) + 1
        mx = max(bins.values())
        for (i, j), n in bins.items():
            cx, cy = i*size*1.732 + (j % 2)*size*.866, j*size*1.5
            pts = [(cx + (size-1.5)*math.cos(math.radians(60*k-30)), cy + (size-1.5)*math.sin(math.radians(60*k-30))) for k in range(6)]
            s.p.draw(path(_d(pts, True), colors[min(len(colors)-1, int((n-1)/mx*len(colors)))], "#ffffff", 1))
    def points(s, items, kind="pin", c=None, size=13, labels=True):
        """items = [(lonlat or area name, label)]; kind: pin, square, diamond, ring, number, or an icon name"""
        c = c or s.p.p.a
        for n, (where, label) in enumerate(items, 1):
            px, py = s.at(where)
            if kind == "pin":
                s.p.draw(path(f"M{px},{py} C{px-size*.4},{py-size*.9} {px-size},{py-size*1.2} {px-size},{py-size*2} A{size},{size} 0 1 1 {px+size},{py-size*2} C{px+size},{py-size*1.2} {px+size*.4},{py-size*.9} {px},{py} Z", c, "#ffffff", 2) + circle(px, py-size*2, size*.38, "#ffffff")); ly = py - size*2
            else:
                ly = py
                if kind == "square": s.p.draw(rect(px-size*.6, py-size*.6, size*1.2, size*1.2, c, 1, "stroke='#ffffff' stroke-width='2'"))
                elif kind == "diamond": s.p.draw(path(_d([(px, py-size*.8), (px+size*.8, py), (px, py+size*.8), (px-size*.8, py)], True), c, "#ffffff", 2))
                elif kind == "ring": s.p.draw(circle(px, py, size*1.5, c, extra="fill-opacity='.18'") + circle(px, py, size*.7, c, "#ffffff", 2.4))
                elif kind == "number": s.p.badge(str(n), px, py, size, c)
                elif kind in ICONS: s.p.draw(circle(px, py, size*1.15, c, "#ffffff", 2) + icon(kind, px-size*.7, py-size*.7, size*1.4, "#ffffff", 2.2))
            if labels and label: s.label((px + size*1.25, ly - 10), label, 14, raw=True)
    def buffers(s, where, km=(1, 3), c=None, labels=True):
        """distance bands around a place"""
        c = c or s.p.p.a; px, py = s.at(where); unit = s.s / 111.32
        for i, d in enumerate(sorted(km, reverse=True)):
            s.p.draw(circle(px, py, d*unit, c, c, 1.4, "fill-opacity='.08' stroke-dasharray='7 5'"))
            if labels: s.label((px - 30, py - d*unit - 8), f"{d:g} km", 12, raw=True)

    # ---------- movement ----------
    def flows(s, items, c=None, max_w=16, bend=.22):
        """items = [(from, to, value)]: tapered curved arrows, width follows value"""
        c = c or s.p.p.a; mx = max(v for *_, v in items)
        for a, b, v in items:
            (ax, ay), (bx, by) = s.at(a), s.at(b); qx, qy = (ax+bx)/2 - (by-ay)*bend, (ay+by)/2 + (bx-ax)*bend
            wd = max(3, max_w*v/mx); N = 26; left, right = [], []
            for k in range(N + 1):
                t = k/N*.9
                px = (1-t)**2*ax + 2*(1-t)*t*qx + t*t*bx; py = (1-t)**2*ay + 2*(1-t)*t*qy + t*t*by
                dx = 2*(1-t)*(qx-ax) + 2*t*(bx-qx); dy = 2*(1-t)*(qy-ay) + 2*t*(by-qy); L = math.hypot(dx, dy) or 1
                half = wd/2 * (.18 + .82*t/.9); left.append((px - dy/L*half, py + dx/L*half)); right.append((px + dy/L*half, py - dx/L*half))
            tx, ty = bx - qx, by - qy; L = math.hypot(tx, ty) or 1; ux, uy = tx/L, ty/L; ex, ey = (left[-1][0]+right[-1][0])/2, (left[-1][1]+right[-1][1])/2
            tip = (ex + ux*wd*1.5, ey + uy*wd*1.5)
            s.p.draw(path(_d(left + [(ex - uy*wd, ey + ux*wd), tip, (ex + uy*wd, ey - ux*wd)] + right[::-1], True), c, "#ffffff", .8, "fill-opacity='.85'"))
    def route(s, lonlats, c=None, sw=5, dash=""):
        c = c or s.p.p.x; pts = [s.xy(*q) for q in lonlats]
        s.p.draw(path(_d(pts), stroke="#ffffff", sw=sw+4, extra="stroke-linejoin='round' stroke-linecap='round'") + path(_d(pts), stroke=c, sw=sw, extra="stroke-linejoin='round' " + (f"stroke-dasharray='{dash}'" if dash else "")))
        (ax, ay), (bx, by) = pts[-2], pts[-1]; L = math.hypot(bx-ax, by-ay) or 1; ux, uy = (bx-ax)/L, (by-ay)/L; k = sw*2.4
        s.p.draw(path(_d([(bx+ux*k*.6, by+uy*k*.6), (bx-ux*k*.8-uy*k*.7, by-uy*k*.8+ux*k*.7), (bx-ux*k*.8+uy*k*.7, by-uy*k*.8-ux*k*.7)], True), c, "#ffffff", 1.5))

    # ---------- annotation ----------
    def label(s, where, t, size=14, color=INK, raw=False, weight=800):
        """text with a white halo, no box"""
        px, py = where if raw else s.at(where)
        s.p.add(f"<div class='a t' style='left:{px if raw else px - 90:.1f}px;top:{py if raw else py - size*.7:.1f}px;{'' if raw else 'width:180px;text-align:center;'}font-size:{size}px;font-weight:{weight};color:{color};white-space:nowrap;line-height:1.3;{HALO}'>{t}</div>")
    def labels(s, names=None, size=13):
        for n in names or s.names: s.label(n, n, size)
    def callout(s, where, tx, ty, title, value="", w=240, c=None):
        """label card plus elbow leader that ends in a small pointed tip at the place"""
        c = c or s.p.p.a; px, py = s.iso[where] if hasattr(s, "iso") and isinstance(where, str) else s.at(where)
        h = 76 if value else 46; right = tx + w/2 > px; sx = tx if right else tx + w; sy = ty + h/2
        ex = sx - 26 if right else sx + 26
        ux, uy = px - ex, py - sy; L = math.hypot(ux, uy) or 1; ux, uy = ux/L, uy/L
        s.p.draw(path(_d([(sx, sy), (ex, sy), (px - ux*8, py - uy*8)]), stroke="#ffffff", sw=5) + path(_d([(sx, sy), (ex, sy), (px - ux*8, py - uy*8)]), stroke=INK, sw=1.6)
                 + path(_d([(px, py), (px - ux*11 - uy*5, py - uy*11 + ux*5), (px - ux*11 + uy*5, py - uy*11 - ux*5)], True), INK))
        s.p.outline(tx, ty, w, h, lift=True)
        if value: s.p.T(tx + 14, ty + 8, w - 28, value, 26, c, 800); s.p.T(tx + 14, ty + 46, w - 28, title, 13, MUTE, 700)
        else: s.p.T(tx + 14, ty + 13, w - 28, title, 15, INK, 800)
    def lens(s, where, cx, cy, r=120, zoom=3, fill=None):
        """magnified circle of one part, joined to its location"""
        px, py = s.at(where); sr = r/zoom; gid = f"ln{int(cx)}{int(cy)}"
        L = math.hypot(cx-px, cy-py) or 1; nx, ny = -(cy-py)/L, (cx-px)/L
        s.p.draw(path(_d([(px + nx*sr, py + ny*sr), (cx + nx*r, cy + ny*r), (cx - nx*r, cy - ny*r), (px - nx*sr, py - ny*sr)], True), INK, extra="opacity='.07'") + circle(px, py, sr, "none", INK, 1.8))
        br, *_ = s.breaks(5); colors = s.ramp(5)
        inner = "".join(path(s.path_of(i), fill or colors[sum(v >= b for b in br)], "#ffffff", 2.2/zoom) for i, v in enumerate(s.values))
        s.p.draw(f"<clipPath id='{gid}'><circle cx='{cx}' cy='{cy}' r='{r}'/></clipPath>" + circle(cx+4, cy+8, r, "#101828", extra="opacity='.18'") + circle(cx, cy, r, "#ffffff")
                 + f"<g clip-path='url(#{gid})'><g transform='translate({cx},{cy}) scale({zoom}) translate({-px},{-py})'>{inner}</g></g>" + circle(cx, cy, r, "none", INK, 2))
        for i, n in enumerate(s.names):
            qx, qy = cx + (s.centres[i][0]-px)*zoom, cy + (s.centres[i][1]-py)*zoom
            if math.hypot(qx-cx, qy-cy) < r*.66: s.label((qx - len(n)*3.6, qy - 9), n, 13, raw=True)

    # ---------- map furniture, no boxes ----------
    def legend(s, x, y, items, title=""):
        if title: s.p.T(x, y, 0, title, 14, INK, 800); y += 26
        for i, (l, c) in enumerate(items):
            s.p.add(box(x, y + i*24 + 3, 22, 15, f"background:{c};border:1px solid rgba(0,0,0,.08)")); s.p.T(x + 30, y + i*24, 0, str(l), 13, INK, 600)
    def north(s, x=None, y=None):
        x, y = x or s.x + s.w - 30, y or s.y + 12
        s.p.draw(path(_d([(x, y), (x+9, y+26), (x, y+20)], True), INK) + path(_d([(x, y), (x-9, y+26), (x, y+20)], True), "#ffffff", INK, 1.2)); s.p.T(x - 10, y + 28, 20, "N", 13, INK, 800, "center")
    def scalebar(s, x=None, y=None):
        x, y = x or s.x + 8, y or s.y + s.h - 30; unit = s.s / 111.32
        km = max([n for n in (.1, .25, .5, 1, 2, 5, 10, 20, 50, 100, 200) if n*unit <= s.w*.2] or [.1]); L = km*unit
        s.p.draw(rect(x, y + 16, L/2, 6, INK) + rect(x + L/2, y + 16, L/2, 6, "#ffffff", 0, f"stroke='{INK}' stroke-width='1'"))
        s.p.T(x, y - 4, 0, "0", 12, INK, 700); s.p.T(x + L - 10, y - 4, 0, f"{km:g} km", 12, INK, 700)

def small_multiples(p, src, x, y, w, h, keys, titles, cols=3, value_name="name"):
    """same frame and same class breaks in every panel"""
    d = json.loads(pathlib.Path(src).read_text(encoding="utf-8")); rows = -(-len(keys)//cols); cw, ch = w/cols, h/rows
    allv = sorted(float(f["properties"][k]) for f in d["features"] for k in keys); br = [allv[len(allv)*i//5] for i in range(1, 5)]
    for n, (k, t) in enumerate(zip(keys, titles)):
        cx, cy = x + n % cols*cw, y + n//cols*ch
        m = GeoMap(p, d, cx, cy + 26, cw - 12, ch - 32, value=k, name=value_name); colors = m.ramp(5)
        m._shapes([colors[sum(v >= b for b in br)] for v in m.values], sw=.8); p.T(cx, cy, cw - 12, t, 15, INK, 800, "center")
    return br
