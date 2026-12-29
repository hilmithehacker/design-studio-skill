"""Composable parts for consulting-style 16:9 pages (1600x900). Not a template:
pick the parts that match the content and arrange them yourself.

    from consult_kit import *
    pal = Palette("#1F3A5F", "#1F6F6B", "#5C6570", "#B7873B")
    p = Page(pal, mode="dense", title="...", nav=[("Context", "flag")], n=3, source="...")
    p.T(48, 200, 600, "Text stays editable in PPTX", 18)
    p.chevrons(48, 260, 1504, 96, [("Step 1", "Scope"), ("Step 2", "Build")])
    save([p], "out/", pptx="out/deck.pptx")

See references/28_consulting_craft.md for when to use which part.
"""
from viz import mix, box, text, svg, path, circle, rect, icon
from web_render import render, halaman, _font

W, H, M = 1600, 900, 48
INK, MUTE, WHITE = "#1C1618", "#6B6669", "#ffffff"
FONT = _font("Plus Jakarta Sans", "plusjakartasans-latin-var.woff2", "200 800")

class Palette:
    """Fixed roles: primary (main thread and conclusions), secondary, neutral, accent (rare)."""
    def __init__(s, primary, secondary, neutral, accent):
        s.a, s.b, s.g, s.x = primary, secondary, neutral, accent
    def tint(s, c, t): return mix(WHITE, c, t)
    def cycle(s, i): return (s.a, s.b, s.g)[i % 3]
    def grad(s, c, deg=135): return f"linear-gradient({deg}deg,{mix(c, '#000000', .12)},{mix(c, WHITE, .08)})"

def _pts(pts): return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"

class Page:
    def __init__(s, pal, mode="clean", title="", nav=(), active=0, n=None, source="", note="", running=""):
        s.p, s.mode, s.parts, s.shapes = pal, mode, [], []
        s.title, s.nav, s.active, s.n, s.source, s.note, s.running = title, nav, active, n, source, note, running

    # ---------- basics ----------
    def add(s, html): s.parts.append(html)
    def draw(s, shape): s.shapes.append(shape); s.parts.append(svg(shape))
    def T(s, x, y, w, t, size=18, color=INK, weight=500, align="left", lh=1.3):
        if not w: s.add(f"<div class='a t' style='left:{x}px;top:{y}px;font-size:{size}px;color:{color};font-weight:{weight};line-height:{lh};white-space:nowrap'>{t}</div>")
        else: s.add(text(x, y, w, t, size, color, weight, align, lh=lh))
    def fill(s, x, y, w, h, c, r=2, deg=135, shadow=False):
        sh = "box-shadow:0 7px 18px rgba(30,15,20,.18);" if shadow else ""
        s.add(box(x, y, w, h, f"background:{s.p.grad(c, deg)};border-radius:{r}px;{sh}"))
    def soft(s, x, y, w, h, c, t=.07, r=2):
        s.add(box(x, y, w, h, f"background:linear-gradient(90deg,{s.p.tint(c, t)},{s.p.tint(c, t * .35)});border-radius:{r}px"))
    def outline(s, x, y, w, h, c=None, r=2, lift=False):
        sh = "box-shadow:0 5px 16px rgba(30,15,20,.08);" if lift else ""
        s.add(box(x, y, w, h, f"background:#fff;border:1.6px solid {s.p.tint(c or s.p.g, .3)};border-radius:{r}px;box-sizing:border-box;{sh}"))
    def rule(s, x1, y1, x2, y2, c=None, sw=1.2, dash=""):
        s.draw(path(f"M{x1},{y1} L{x2},{y2}", stroke=c or s.p.tint(s.p.g, .28), sw=sw, extra=f"stroke-dasharray='{dash}'" if dash else ""))
    def icon(s, name, x, y, size=28, color=None): s.draw(icon(name, x, y, size, color or s.p.a, 2.1))
    def badge(s, name_or_text, cx, cy, r=22, c=None, fg=WHITE):
        """icon (by name) or short text/number inside a circle"""
        from viz import ICONS
        s.draw(circle(cx, cy, r, c or s.p.a))
        if name_or_text in ICONS: s.draw(icon(name_or_text, cx - r * .6, cy - r * .6, r * 1.2, fg, 2.1))
        else: s.T(cx - r, cy - r * .62, 2 * r, str(name_or_text), r * .9, fg, 800, "center", 1.25)

    # ---------- arrows and shapes (filled, sharp, no dot ends) ----------
    def block_arrow(s, cx, cy, direction="right", c=None, L=30, wd=40):
        """short thick arrow for a simple step-to-step flow"""
        k, a, b = L * .52, wd / 2, wd * .2
        q = [(-L/2, -b), (L/2-k, -b), (L/2-k, -a), (L/2, 0), (L/2-k, a), (L/2-k, b), (-L/2, b)]
        f = {"right": lambda u, v: (u, v), "left": lambda u, v: (-u, v), "down": lambda u, v: (v, u), "up": lambda u, v: (v, -u)}[direction]
        s.draw(path(_pts([(cx + x, cy + y) for x, y in (f(u, v) for u, v in q)]), fill=c or s.p.a))
    def wedge(s, cx, cy, span=180, depth=18, direction="down", c=None, t=1.0):
        """wide flat triangle: 'this column leads to that one' without a connector line"""
        a, d = span / 2, depth / 2
        pts = {"down": [(cx-a, cy-d), (cx+a, cy-d), (cx, cy+d)], "up": [(cx-a, cy+d), (cx+a, cy+d), (cx, cy-d)],
               "right": [(cx-d, cy-a), (cx+d, cy), (cx-d, cy+a)], "left": [(cx+d, cy-a), (cx-d, cy), (cx+d, cy+a)]}[direction]
        s.draw(path(_pts(pts), fill=s.p.tint(c or s.p.a, t)))
    def chevrons(s, x, y, w, h, items, head=None, colors=None):
        """interlocking chevron band; items = [(kicker, title)]"""
        n = len(items); d = head or h * .36; step = w / n
        for i, (k, t) in enumerate(items):
            c = colors[i] if colors else s.p.cycle(i); x0 = x + i * step; x1 = x0 + step - 4
            pts = [(x0, y), (x1-d if i < n-1 else x1-d, y), (x1, y+h/2), (x1-d, y+h), (x0, y+h)] + ([(x0+d, y+h/2)] if i else [])
            s.draw(path(_pts(pts), fill=c))
            tx = x0 + (d + 16 if i else 20); tw = step - d - (d + 20 if i else 30)
            if k: s.T(tx, y + h * .14, tw, k, min(18, h * .2), WHITE, 600)
            s.T(tx, y + h * (.46 if k else .3), tw, t, min(27, h * .28), WHITE, 800)
    def elbow(s, pts, c=None, sw=2.2, r=8, head=True, dash=""):
        """thin orthogonal connector for real process diagrams; pts must be axis aligned"""
        c = c or s.p.tint(s.p.g, .8); d = f"M{pts[0][0]},{pts[0][1]}"
        for (px, py), (cx, cy), (nx, ny) in zip(pts, pts[1:], pts[2:]):
            def toward(ax, ay):
                L = ((ax-cx)**2 + (ay-cy)**2) ** .5 or 1; q = min(r, L/2); return cx + (ax-cx)*q/L, cy + (ay-cy)*q/L
            a, b = toward(px, py), toward(nx, ny); d += f" L{a[0]:.1f},{a[1]:.1f} Q{cx},{cy} {b[0]:.1f},{b[1]:.1f}"
        (ax, ay), (bx, by) = pts[-2], pts[-1]; L = ((bx-ax)**2 + (by-ay)**2) ** .5; ux, uy = (bx-ax)/L, (by-ay)/L
        ex, ey = (bx - ux*7, by - uy*7) if head else (bx, by)
        s.draw(path(d + f" L{ex:.1f},{ey:.1f}", stroke=c, sw=sw, extra=f"stroke-dasharray='{dash}'" if dash else ""))
        if head: s.draw(path(_pts([(bx, by), (bx-ux*10-uy*5.5, by-uy*10+ux*5.5), (bx-ux*10+uy*5.5, by-uy*10-ux*5.5)]), fill=c))
    def ribbons(s, x0, ys, x1, y_mid, width=52, gap=22, colors=None):
        """several inputs that fade in and merge into one result"""
        n = len(ys); y_top = y_mid - n * gap / 2
        for i, y in enumerate(ys):
            c = colors[i] if colors else s.p.cycle(i); a0, a1 = y - width/2, y + width/2; b0 = y_top + i*gap; b1 = b0 + gap
            mx = (x0 + x1) / 2; gid = f"rb{i}{int(x0)}{int(y)}"
            s.draw(f"<defs><linearGradient id='{gid}' x1='{x0}' x2='{x1}' y1='0' y2='0' gradientUnits='userSpaceOnUse'><stop offset='0' stop-color='{c}' stop-opacity='.15'/><stop offset='1' stop-color='{c}'/></linearGradient></defs>"
                   f"<path d='M{x0},{a0} C{mx+10},{a0} {mx-10},{b0} {x1},{b0} L{x1},{b1} C{mx-10},{b1} {mx+10},{a1} {x0},{a1} Z' fill='url(#{gid})'/>")
    def diamond(s, cx, cy, w, h, t, size=15, c=None):
        s.draw(path(_pts([(cx, cy-h/2), (cx+w/2, cy), (cx, cy+h/2), (cx-w/2, cy)]), fill=WHITE, stroke=c or s.p.a, sw=1.8))
        s.T(cx - w/2, cy - size * 1.25, w, t, size, INK, 700, "center", 1.25)
    def node(s, x, y, w, h, t, sub="", kind="outline", c=None, size=16):
        """flow node: outline (step), end (rounded terminal), check (dashed test)"""
        c = c or s.p.a
        if kind == "end": s.add(box(x, y, w, h, f"background:{s.p.grad(c)};border-radius:{h/2}px"))
        else: s.add(box(x, y, w, h, f"background:#fff;border:1.6px {'dashed' if kind == 'check' else 'solid'} {s.p.tint(c, .55)};border-radius:2px;box-sizing:border-box"))
        fg = WHITE if kind == "end" else INK; top = y + (h - size*1.3 - (size*1.1 if sub else 0)) / 2
        s.T(x, top, w, t, size, fg, 800, "center")
        if sub: s.T(x, top + size*1.35, w, sub, size - 3, fg if kind == "end" else MUTE, 500, "center")

    # ---------- evidence ----------
    def heading(s, x, y, w, t, unit="", style="text", c=None):
        """exhibit heading: 'text' (clean) or 'tab' (dense, filled label with rule)"""
        c = c or s.p.a; u = f"<span class='t' style='font-size:14px;color:{MUTE};font-weight:600'>{unit}</span>" if unit else ""
        lab = (f"<div style='background:{s.p.grad(c)};border-radius:2px;padding:5px 14px'><span class='t' style='font-size:15px;font-weight:800;color:#fff'>{t}</span></div>"
               if style == "tab" else f"<span class='t' style='font-size:20px;font-weight:800;color:{c}'>{t}</span>")
        s.add(f"<div class='a' style='left:{x}px;top:{y}px;display:flex;align-items:center;gap:12px;white-space:nowrap'>{lab}{u}</div>")
        if style == "tab": s.rule(x, y + 33, x + w, y + 33)
    def table(s, x, y, widths, head, rows, rh=34, size=15, highlight=()):
        W_ = sum(widths); xs = [x + sum(widths[:i]) for i in range(len(widths))]
        s.fill(x, y, W_, rh, s.p.g)
        for i, h in enumerate(head): s.T(xs[i] + 10, y + (rh - size*1.3)/2, widths[i] - 20, h, size - 1, WHITE, 800, "left" if i == 0 else "right")
        for j, row in enumerate(rows):
            yy = y + rh * (j + 1)
            s.add(box(x, yy, W_, rh, f"background:{s.p.tint(s.p.a, .1) if j in highlight else (s.p.tint(s.p.g, .06) if j % 2 else '#fff')}"))
            s.rule(x, yy + rh, x + W_, yy + rh, sw=.8)
            for i, v in enumerate(row): s.T(xs[i] + 10, yy + (rh - size*1.3)/2, widths[i] - 20, str(v), size, INK, 800 if i == 0 else 500, "left" if i == 0 else "right")
    def columns(s, x, y, w, h, labels, values, c=None, fmt=str):
        """column chart with values and labels; y = baseline"""
        g = w / len(values); mx = max(values)
        for i, (l, v) in enumerate(zip(labels, values)):
            bh = v / mx * h; s.fill(x + i*g + g*.16, y - bh, g*.68, bh, c or s.p.a, 3, 180)
            s.T(x + i*g, y - bh - 26, g, fmt(v), 16, INK, 800, "center"); s.T(x + i*g, y + 6, g, l, 14, MUTE, 700, "center")
    def bar(s, x, y, w, h, frac, c, label="", value=""):
        s.fill(x, y, max(w * frac, 3), h, c, 2, 90)
        if label: s.T(x - 92, y + h/2 - 11, 84, label, 15, MUTE, 700, "right")
        if value: s.T(x + w*frac + 10, y + h/2 - 12, 0, value, 16, INK, 800)
    def kpi(s, x, y, value, caption, c=None, size=44, w=200):
        s.T(x, y, 0, value, size, c or s.p.a, 800, lh=1.15); s.T(x, y + size*1.2, w, caption, 14, MUTE, 500, lh=1.35)
    def gantt(s, x, y, label_w, months, rows, col_w, now=None, rh=34):
        """rows = [(task, start, end, colour)] in month units"""
        for i, m in enumerate(months):
            xx = x + label_w + i*col_w
            if i == now: s.fill(xx + 2, y, col_w - 4, 30, s.p.a)
            else: s.soft(xx + 2, y, col_w - 4, 30, s.p.g, .1)
            s.T(xx, y + 5, col_w, m, 14, WHITE if i == now else INK, 800, "center")
        for j, (t, a, b, c) in enumerate(rows):
            yy = y + 44 + j*rh; s.T(x, yy - 1, label_w - 12, t, 15, INK, 700)
            x0, x1 = x + label_w + a*col_w, x + label_w + b*col_w
            s.draw(path(_pts([(x0, yy), (x1-9, yy), (x1, yy+8), (x1-9, yy+16), (x0, yy+16)]), fill=c))
            s.rule(x, yy + rh - 9, x + label_w + len(months)*col_w, yy + rh - 9, sw=.6)

    # ---------- frame ----------
    def html(s):
        p = s.p; head = box(0, 0, W, H, f"background:linear-gradient(158deg,#fff 55%,{p.tint(p.g, .06)})")
        x = M
        for i, (label, ic) in enumerate(s.nav):
            on = i == s.active
            if s.mode == "dense":
                head += svg(rect(x, 24, len(label)*7.6 + 26, 4, p.a if on else p.tint(p.g, .15), 2) + icon(ic, x, 36, 16, p.a if on else p.tint(p.g, .6), 2))
                head += text(x + 23, 36, 0, label, 13, p.a if on else MUTE, 800 if on else 600); x += len(label)*7.6 + 40
            else:
                head += text(x, 30, 0, label, 14, p.a if on else p.tint(p.g, .55), 800 if on else 600)
                if on: head += box(x, 52, len(label)*7.8, 3, f"background:{p.a}")
                x += len(label)*7.8 + 30
        if s.running: head += text(W - M - 500, 32, 500, s.running, 13, MUTE, 600, "right")
        size = 29 if s.mode == "dense" else 33
        head += f"<div class='a t' style='left:{M}px;top:{70 if s.mode == 'dense' else 78}px;width:{W - 2*M}px;font-size:{size}px;font-weight:800;line-height:1.22;letter-spacing:-.5px;color:{INK}'>{s.title}</div>"
        foot = ""
        if s.note: foot += text(M, H - 58, 1400, s.note, 12, MUTE, 500)
        if s.source: foot += text(M, H - 40, 1400, "Source: " + s.source, 12, MUTE, 500)
        if s.n is not None:
            foot += svg(circle(W - M - 17, H - 40, 17, p.a)) + text(W - M - 34, H - 49, 34, str(s.n), 14, WHITE, 800, "center")
        foot += box(0, H - 11, W, 11, f"background:{p.a}")
        return head + "".join(s.parts) + foot

def save(pages, folder, pptx=None, scale=1.5):
    """pages: Page objects or raw HTML strings (for covers)"""
    css = FONT
    return render([halaman(x.html() if isinstance(x, Page) else x, W, H, css=css) for x in pages], folder, scale=scale, pptx=pptx, nama="p")
