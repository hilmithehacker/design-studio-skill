"""Render halaman HTML/CSS ke PNG, dan (opsional) ke PPTX hibrida:
latar berupa gambar kaya efek, teks berupa kotak teks asli yang bisa diedit.

from web_render import render, halaman
render([halaman(isi, 1600, 900), ...], "keluar/", scale=1.5, pptx="deck.pptx")

Elemen teks yang ingin bisa diedit diberi class="t". Teks bergradasi, miring,
atau bagian dari gambar jangan diberi class itu (tetap menjadi gambar).
"""
import base64, html, pathlib, sys

ASET = pathlib.Path(__file__).resolve().parent.parent / "assets" / "fonts"

def _font(nama, berkas, bobot=400):
    f = ASET / berkas
    if not f.exists(): return ""
    b = base64.b64encode(f.read_bytes()).decode()
    return f"@font-face{{font-family:'{nama}';font-weight:{bobot};src:url(data:font/woff2;base64,{b}) format('woff2')}}"

FONTS = (_font("Caveat", "caveat-latin-400-normal.woff2") + _font("Caveat", "caveat-latin-700-normal.woff2", 700)
         + _font("Anton", "anton-latin-400-normal.woff2"))
GRAIN = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'>"
         "<feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/>"
         "<feColorMatrix values='0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 0 0 0 .55 0'/></filter>"
         "<rect width='240' height='240' filter='url(%23n)'/></svg>")
CSS = FONTS + """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Plus Jakarta Sans',sans-serif;color:#12233B;-webkit-font-smoothing:antialiased}
.page{position:relative;overflow:hidden}
.a{position:absolute}
.t{white-space:pre-line}
.serif{font-family:'Fraunces',serif;font-style:italic;font-weight:500} /* opsional; default judul satu sans */
.hand{font-family:'Caveat',cursive;font-weight:700}
.num{font-family:'Anton',sans-serif;font-weight:400;letter-spacing:.01em}
.cover{object-fit:cover;width:100%;height:100%;display:block}
.grain{position:absolute;inset:0;pointer-events:none;mix-blend-mode:overlay;opacity:.35;background-image:url(\"""" + GRAIN + """\")}
"""

def halaman(isi, w, h, bg="#fff", css=""):
    return (f"<!doctype html><meta charset='utf-8'><style>{CSS}{css}</style>"
            f"<body style='width:{w}px;height:{h}px'><div class='page' style='width:{w}px;height:{h}px;background:{bg}'>"
            f"{isi}<div class='grain'></div></div></body>", w, h)

# Ambil teks per baris visual (tepat seperti yang dirender browser)
JS_TEKS = """() => [...document.querySelectorAll('.t')].map(el => {
  const cs = getComputedStyle(el), box = el.getBoundingClientRect(), lines = [];
  const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n, cur = null;
  while ((n = walk.nextNode())) {
    const p = getComputedStyle(n.parentElement), re = /\\S+\\s*|\\s+/g; let m;
    while ((m = re.exec(n.data))) {
      const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].trimEnd().length);
      const b = r.getBoundingClientRect(); if (!b.width) continue;
      const mid = b.top + b.height / 2;
      if (!cur || mid > cur.bottom || mid < cur.top) { cur = {top:b.top,bottom:b.bottom,left:b.left,right:b.right,runs:[]}; lines.push(cur); }
      cur.left = Math.min(cur.left,b.left); cur.right = Math.max(cur.right,b.right);
      cur.top = Math.min(cur.top,b.top); cur.bottom = Math.max(cur.bottom,b.bottom);
      let s = m[0].replace(/\\s+/g,' '); if (p.textTransform === 'uppercase') s = s.toUpperCase();
      cur.runs.push({s, size:parseFloat(p.fontSize), color:p.color, weight:+p.fontWeight,
        italic:p.fontStyle==='italic', font:p.fontFamily.split(',')[0].replace(/['"]/g,''),
        spacing:parseFloat(p.letterSpacing)||0});
    }
  }
  return {x:box.left, y:box.top, w:box.width, h:box.height, align:cs.textAlign, lines,
          text:el.innerText.slice(0,40)};
})"""

def cek(blok, w, h):
    """Teks keluar halaman atau saling menimpa."""
    out, rs = [], []
    for i, b in enumerate(blok):
        for ln in b["lines"]:
            if ln["left"] < -1 or ln["right"] > w + 1 or ln["top"] < -1 or ln["bottom"] > h + 1:
                out.append(f"keluar halaman: {b['text']!r}")
            rs.append((i, ln, b["text"]))
    def padat(r):  # kotak huruf besar punya ruang kosong di atas-bawah
        d = (r["bottom"] - r["top"]) * .14; return {**r, "top": r["top"] + d, "bottom": r["bottom"] - d}
    rs = [(i, padat(r), s) for i, r, s in rs]
    for a, (i, p, s) in enumerate(rs):
        for j, q, u in rs[a + 1:]:
            ox = min(p["right"], q["right"]) - max(p["left"], q["left"])
            oy = min(p["bottom"], q["bottom"]) - max(p["top"], q["top"])
            if i != j and ox > 3 and oy > min(p["bottom"] - p["top"], q["bottom"] - q["top"]) * .35:
                out.append(f"menimpa: {s!r} x {u!r}")
    return sorted(set(out))

def _pptx(bg, teks, ukuran, path):
    from pptx import Presentation
    from pptx.util import Emu, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    w0, h0 = ukuran; lebar_in = 13.333 if w0 > h0 else 10.0
    E = lambda px: Emu(int(px / w0 * lebar_in * 914400))
    pr = Presentation(); pr.slide_width, pr.slide_height = E(w0), E(h0)
    pt = lambda px: px / w0 * lebar_in * 72
    for img, blok in zip(bg, teks):
        s = pr.slides.add_slide(pr.slide_layouts[6])
        s.shapes.add_picture(str(img), 0, 0, pr.slide_width, pr.slide_height)
        for b in blok:
            if not b["lines"]: continue
            al = {"center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT, "end": PP_ALIGN.RIGHT, "justify": PP_ALIGN.DISTRIBUTE}.get(b["align"], PP_ALIGN.LEFT)
            top = b["lines"][0]["top"]; kiri = min(l["left"] for l in b["lines"]); kanan = max(l["right"] for l in b["lines"])
            lebih = (kanan - kiri) * .08 + 8
            if al == PP_ALIGN.CENTER: kiri, kanan = kiri - lebih, kanan + lebih
            elif al == PP_ALIGN.RIGHT: kiri -= lebih * 2
            elif al != PP_ALIGN.DISTRIBUTE: kanan += lebih * 2
            tinggi = b["lines"][-1]["bottom"] - top
            tb = s.shapes.add_textbox(E(kiri), E(top), E(kanan - kiri), E(tinggi)); tf = tb.text_frame
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.word_wrap = True
            jarak = ((b["lines"][1]["top"] - top) if len(b["lines"]) > 1 else None)
            for i, ln in enumerate(b["lines"]):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = al
                if jarak and jarak > 0: p.line_spacing = Pt(pt(jarak))
                for k, r in enumerate(ln["runs"]):
                    run = p.add_run(); run.text = r["s"].rstrip() if k == len(ln["runs"]) - 1 else r["s"]
                    f = run.font; f.size = Pt(round(pt(r["size"]) * 2) / 2); f.name = r["font"]
                    f.bold = r["weight"] >= 600; f.italic = r["italic"]
                    c = [int(float(v)) for v in r["color"][r["color"].find("(") + 1:-1].split(",")[:3]]
                    f.color.rgb = RGBColor(*c)
                    if r["spacing"]: run._r.get_or_add_rPr().set("spc", str(int(pt(r["spacing"]) * 100)))
    pr.save(path)

def render(pages, folder, scale=2, pptx=None, nama="hal"):
    from playwright.sync_api import sync_playwright
    d = pathlib.Path(folder); d.mkdir(parents=True, exist_ok=True)
    png, bg, teks, temuan = [], [], [], []
    with sync_playwright() as p:
        try: br = p.chromium.launch(channel="chrome")
        except Exception: br = p.chromium.launch()
        for i, (h, w, hh) in enumerate(pages, 1):
            pg = br.new_page(viewport={"width": w, "height": hh}, device_scale_factor=scale)
            pg.set_content(h, wait_until="load"); pg.evaluate("document.fonts.ready")
            f = d / f"{nama}-{i}.png"; pg.screenshot(path=str(f)); png.append(f)
            fill = pg.evaluate("(document.getElementById('ttl')||{dataset:{}}).dataset.fill||''")
            if fill and float(fill) > 1.1: print(f"hal {i}: judul perlu diringkas (spasi huruf {fill}px)")
            blok = pg.evaluate(JS_TEKS); temuan += [f"hal {i}: {t}" for t in cek(blok, w, hh)]
            if pptx:
                pg.add_style_tag(content=".t,.t *{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important}")
                g = d / f"{nama}-{i}-latar.jpg"; pg.screenshot(path=str(g), type="jpeg", quality=90); bg.append(g); teks.append(blok)
            pg.close()
        br.close()
    if pptx:
        _pptx(bg, teks, (pages[0][1], pages[0][2]), pptx)
        for g in bg: g.unlink()
    print("\n".join(temuan) if temuan else "Teks: tidak ada yang keluar atau menimpa.")
    return png
