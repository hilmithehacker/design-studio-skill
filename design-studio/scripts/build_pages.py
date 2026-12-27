"""Laporan / cover / poster -> PDF (HTML+CSS). Angka chart digambar sebagai SVG.
  python build_pages.py spec.yaml -o laporan.pdf [--theme cobalt-civic] [--seed 4] [--html-only]
Butuh: pip install pyyaml playwright && playwright install chromium
Tanpa playwright: pakai --html-only lalu cetak dari Chrome (margin: None, Background graphics: on).
"""
import argparse, base64, html, math, mimetypes, random
from pathlib import Path
import themes
from build_deck import load_spec, mix

SIZES = {"A4": (210, 297), "A3": (297, 420), "A4L": (297, 210)}
e = lambda s: html.escape(str(s))

def img_uri(p):
    p = Path(p)
    if not p.is_file(): raise SystemExit(f"Gambar tidak ditemukan: {p}")
    return f"data:{mimetypes.guess_type(p)[0] or 'image/jpeg'};base64,{base64.b64encode(p.read_bytes()).decode()}"

def motif(t, rng, color, W=400, H=400, cls="motif"):
    k, o = t["motif"], []
    if k == "contour":
        ph = [rng.uniform(0, 6.28) for _ in range(3)]
        for n in range(1, 14):
            r0, pts = n * 17, []
            for i in range(121):
                a = i / 120 * 6.2832
                r = r0 * (1 + .16*math.sin(2*a+ph[0]+n*.18) + .09*math.sin(3*a+ph[1]-n*.14) + .05*math.sin(5*a+ph[2]))
                pts.append(f"{W*.58 + r*math.cos(a)*1.1:.1f},{H*.45 + r*math.sin(a)*.9:.1f}")
            o.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="{1.6 if n%5==0 else .7}" opacity=".55"/>')
    elif k == "arc":
        o += [f'<circle cx="{W}" cy="0" r="{W*.82}" fill="{color}" opacity=".22"/>', f'<circle cx="{W}" cy="0" r="{W*.55}" fill="{color}" opacity=".5"/>',
              f'<circle cx="{W*.24+rng.uniform(-15,15)}" cy="{H*.5}" r="{W*.11}" fill="{t["highlight"]}"/>']
    elif k == "blocks":
        c = W/4
        for i in range(4):
            for j in range(4):
                x, y, col = i*c, j*c, rng.choice([color, t["highlight"], t["accent2"]])
                if rng.random() < .65:
                    o.append(rng.choice([f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="{col}"/>',
                        f'<circle cx="{x+c/2}" cy="{y+c/2}" r="{c/2}" fill="{col}"/>',
                        f'<path d="M{x} {y}v{c}h{c}z" fill="{col}"/>', f'<path d="M{x} {y}h{c}a{c} {c} 0 0 1-{c} {c}z" fill="{col}"/>']))
    elif k == "dots":
        for i in range(0, W, 14):
            for j in range(0, H, 14):
                r = .6 + 3.6*max(0, 1 - math.hypot(i-W*.7, j-H*.35)/(W*.7))
                o.append(f'<circle cx="{i}" cy="{j}" r="{r:.1f}" fill="{color}" opacity=".6"/>')
    else:
        y = 20.0
        for i in range(16):
            th = 1 + i*1.6 if k in ("stripes", "bar") else 1
            o.append(f'<rect x="{rng.uniform(0,W*.2):.0f}" y="{y:.0f}" width="{W}" height="{th}" fill="{t["highlight"] if i==5 else color}" opacity=".6"/>')
            y += th + 14
    return f'<svg class="{cls}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">{"".join(o)}</svg>'

def bars(t, d):
    cats, vals = d["categories"], d["values"]; top = max(vals) or 1
    rows = []
    for c, v in zip(cats, vals):
        on = c == d.get("highlight")
        lab = d.get("labels", {}).get(c) or f"{v:,}".translate(str.maketrans(",.", ".,"))
        rows.append(f'<div class="bar"><span>{e(c)}</span><i><b style="width:{100*v/top:.1f}%;background:{t["accent"] if on else mix(t["accent2"],t["bg"],.5)}"></b></i><em>{e(lab)}</em></div>')
    return f'<figure><figcaption>{e(d.get("caption",""))}</figcaption>{"".join(rows)}</figure>'

def table(d):
    for i, row in enumerate(d["rows"], 1):
        if len(row) != len(d["columns"]):
            raise SystemExit(f"Tabel baris {i}: {len(row)} sel, seharusnya {len(d['columns'])} (kutip teks yang memuat koma)")
    h = "".join(f"<th>{e(c)}</th>" for c in d["columns"])
    r = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in row) + "</tr>" for row in d["rows"])
    return f'<table><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table>'

def kpis(k):
    return '<div class="kpis">' + "".join(f'<div><strong>{e(x["value"])}</strong><span>{e(x["label"])}</span></div>' for x in k) + '</div>'

def paras(x): return "".join(f"<p>{e(p)}</p>" for p in (x if isinstance(x, list) else [x]))

def page(t, rng, d, meta, no):
    ty = d["type"]
    src = f'<div class="src">{"Source: " + e(d["source"]) if d.get("source") else ""}</div>'
    foot = f'<footer><span>{e(meta.get("footer",""))}</span><span>{no}</span></footer>'
    kick = f'<div class="kicker">{e(d["kicker"])}</div>' if d.get("kicker") else ""
    sub = f'<div class="sub">{e(d["subtitle"])}</div>' if d.get("subtitle") else ""
    if ty == "cover":
        v = d.get("variant") or ("foto" if d.get("image") else rng.choice(["field", "split", "type"]))
        art = f'<div class="art" style="background-image:url({img_uri(d["image"])})"></div>' if v == "foto" else \
              f'<div class="art">{motif(t, rng, t["highlight"] if v=="split" else t["accent"])}</div>'
        stamp = f'<div class="stamp">{e(d["year"])}</div>' if d.get("year") else ""
        return f'<section class="page cover {v}">{art}<div class="txt">{kick}<h1>{e(d["title"])}</h1>{sub}<div class="meta">{e(d.get("meta",""))}</div></div>{stamp}</section>'
    if ty == "toc":
        li = "".join(f'<li><b>{i:02d}</b><span>{e(x["title"])}<small>{e(x.get("note",""))}</small></span><em>{e(x.get("page",""))}</em></li>' for i, x in enumerate(d["items"], 1))
        return f'<section class="page">{kick}<h2>{e(d.get("title","Contents"))}</h2><ol class="toc">{li}</ol>{foot}</section>'
    if ty == "chapter":
        return f'<section class="page chapter">{motif(t, rng, t["highlight"])}<div class="num">{e(d.get("number",""))}</div><h1>{e(d["title"])}</h1>{sub}</section>'
    if ty == "content":
        parts = [kick, f'<h2>{e(d["title"])}</h2>']
        if d.get("lead"): parts.append(f'<div class="lead">{e(d["lead"])}</div>')
        if d.get("kpis"): parts.append(kpis(d["kpis"]))
        if d.get("body"): parts.append(f'<div class="cols">{paras(d["body"])}</div>')
        if d.get("image"): parts.append(f'<img class="photo" src="{img_uri(d["image"])}" alt="{e(d.get("alt",""))}">')
        if d.get("chart"): parts.append(bars(t, d["chart"]))
        if d.get("table"): parts.append(table(d["table"]))
        if d.get("callout"): parts.append(f'<blockquote>{e(d["callout"])}</blockquote>')
        return f'<section class="page">{"".join(parts)}{src}{foot}</section>'
    if ty == "poster":
        art = f'<div class="art" style="background-image:url({img_uri(d["image"])})"></div>' if d.get("image") else f'<div class="art">{motif(t, rng, t["highlight"])}</div>'
        return f'<section class="page poster">{art}<div class="txt">{kick}<h1>{e(d["title"])}</h1>{sub}{kpis(d["kpis"]) if d.get("kpis") else ""}<div class="meta">{e(d.get("meta",""))}</div></div></section>'
    if ty == "back":
        return f'<section class="page chapter back">{motif(t, rng, t["highlight"])}<h1>{e(d["title"])}</h1>{sub}<div class="meta">{e(d.get("meta",""))}</div></section>'
    raise SystemExit(f"type '{ty}' tidak dikenal (cover, toc, chapter, content, poster, back)")

def css(t, w, h):
    s = w / 210   # skala tipografi mengikuti lebar kertas
    pt = lambda n: f"{n*s:.1f}pt"
    fb = "Georgia, serif" if any(k in t["head"] for k in ("Serif", "Fraunces", "Garamond", "Newsreader")) else "system-ui, sans-serif"
    return f"""@page{{size:{w}mm {h}mm;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'{t['body']}',system-ui,sans-serif;color:{t['ink']};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:{w}mm;height:{h}mm;position:relative;overflow:hidden;background:{t['bg']};padding:18mm 17mm 20mm;page-break-after:always}}
h1,h2,strong,.num,.stamp,.toc b,blockquote,.lead{{font-family:'{t['head']}',{fb}}}
h1{{font-size:{pt(42)};line-height:1.04;letter-spacing:-.015em;text-wrap:balance}}
h2{{font-size:{pt(26)};line-height:1.1;margin-bottom:6mm;text-wrap:balance;max-width:92%}}
p{{font-size:{pt(10)};line-height:1.55;margin-bottom:3mm;hyphens:auto}}
.kicker{{font-size:{pt(8)};font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:{t['accent']};margin-bottom:5mm}}
.sub{{font-size:{pt(13)};line-height:1.45;margin-top:6mm;color:{t['muted']};max-width:125mm}}
.meta{{font-size:{pt(9)};color:{t['muted']}}}
.lead{{font-size:{pt(15)};line-height:1.35;margin-bottom:7mm;color:{t['accent']}}}
.cols{{columns:2;column-gap:8mm;margin-bottom:6mm}}
blockquote{{font-size:{pt(16)};line-height:1.35;border-left:4px solid {t['accent']};padding-left:5mm;margin-top:6mm}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(36mm,1fr));gap:3mm;margin:0 0 7mm}}
.kpis div{{background:{t['surface']};padding:5mm 4mm}}
.kpis strong{{display:block;font-size:{pt(26)};line-height:1.1;font-variant-numeric:tabular-nums}}
.kpis span{{font-size:{pt(8.5)};line-height:1.4;color:{t['muted']};display:block;margin-top:2mm}}
figure{{margin:2mm 0 6mm}}figcaption{{font-size:{pt(10)};font-weight:700;margin-bottom:3mm}}
.bar{{display:grid;grid-template-columns:38mm 1fr 18mm;gap:3mm;align-items:center;font-size:{pt(9)};margin-bottom:2.2mm}}
.bar i{{height:6mm;display:block}}.bar b{{display:block;height:100%}}.bar em{{font-style:normal;font-weight:700;font-variant-numeric:tabular-nums}}
table{{width:100%;border-collapse:collapse;font-size:{pt(9)};margin-bottom:6mm}}
th{{background:{t['dark']};color:{t['on_dark']};text-align:left;padding:2.6mm 3mm}}td{{padding:2.4mm 3mm;vertical-align:top}}
tbody tr:nth-child(even){{background:{t['surface']}}}
.photo{{width:100%;height:80mm;object-fit:cover;margin-bottom:5mm}}
.src{{position:absolute;left:17mm;right:17mm;bottom:14mm;font-size:{pt(7)};color:{t['muted']}}}
footer{{position:absolute;left:17mm;right:17mm;bottom:8mm;display:flex;justify-content:space-between;font-size:{pt(7.5)};color:{t['muted']}}}
.toc{{list-style:none;margin-top:8mm}}.toc li{{display:grid;grid-template-columns:20mm 1fr 14mm;padding:5mm 0;align-items:baseline}}
.toc b{{font-size:{pt(22)};color:{t['accent']}}}.toc span{{font-size:{pt(14)}}}.toc small{{display:block;font-size:{pt(9)};color:{t['muted']};margin-top:1mm}}.toc em{{font-style:normal;text-align:right;font-size:{pt(10)}}}
svg.motif{{position:absolute;inset:0;width:100%;height:100%}}
.cover,.poster{{padding:0}}.art{{position:absolute;overflow:hidden;background-size:cover;background-position:center}}
.cover h1{{font-size:{pt(48)}}}
.cover .txt{{position:absolute;z-index:2}}.cover .meta{{margin-top:10mm}}
.cover.field,.cover.foto{{background:{t['dark']};color:{t['on_dark']}}}
.cover.field .art{{inset:0}}.cover.field .txt{{left:17mm;right:30mm;bottom:22mm}}
.cover.foto .art{{left:0;right:0;top:0;height:58%}}.cover.foto .txt{{left:17mm;right:17mm;top:63%}}.cover.foto h1{{font-size:{pt(34)}}}
.cover.field .sub,.cover.field .meta,.cover.foto .sub,.cover.foto .meta{{color:{mix(t['on_dark'],t['dark'],.22)}}}
.cover.field .kicker,.cover.foto .kicker{{color:{t['highlight']}}}
.cover.split .art{{left:0;right:0;bottom:0;height:46%;background:{t['dark']}}}.cover.split .txt{{left:17mm;right:24mm;top:24mm}}
.cover.type{{background:{t['surface']}}}.cover.type .art{{right:0;top:0;width:45%;height:30%}}.cover.type .txt{{left:17mm;right:17mm;bottom:22mm}}.cover.type h1{{font-size:{pt(58)}}}
.stamp{{position:absolute;right:14mm;bottom:12mm;z-index:2;font-size:{pt(54)};font-weight:700;color:{t['highlight']};line-height:1}}
.cover.field .stamp,.cover.type .stamp{{top:14mm;bottom:auto}}.cover.field .art svg{{opacity:.8}}
.chapter{{background:{t['dark']};color:{t['on_dark']};display:flex;flex-direction:column;justify-content:flex-end}}
.chapter>*:not(svg){{position:relative}}.chapter .num{{font-size:{pt(80)};color:{t['highlight']};line-height:1}}
.chapter .sub,.chapter .meta{{color:{mix(t['on_dark'],t['dark'],.22)}}}.chapter .meta{{margin-top:12mm}}
.poster .art{{left:0;right:0;top:0;height:46%;background-color:{t['dark']}}}.poster .txt{{position:absolute;left:17mm;right:17mm;top:49%;bottom:12mm}}
.poster h1{{font-size:{pt(48)}}}.poster .kpis{{margin-top:8mm}}.poster .meta{{position:absolute;bottom:0}}
"""

def build(spec, out, theme=None, seed=None, html_only=False):
    t = themes.load(theme or spec.get("theme", "cobalt-civic"), spec.get("theme_overrides"))
    meta = spec.get("meta", {}); w, h = SIZES[spec.get("size", "A4")]
    rng = random.Random(seed if seed is not None else meta.get("seed", meta.get("footer", "1")))
    fams = "&".join("family=" + f.replace(" ", "+") + ":wght@400;700" for f in {t["head"], t["body"]})
    doc = (f'<!doctype html><html lang="{meta.get("lang","id")}"><meta charset="utf-8"><title>{e(meta.get("title","Document"))}</title>'
           f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fams}&display=swap"><style>{css(t,w,h)}</style><body>'
           + "".join(page(t, rng, d, meta, i) for i, d in enumerate(spec["pages"], 1)) + "</body></html>")
    out = Path(out); hp = out.with_suffix(".html"); hp.write_text(doc, encoding="utf-8")
    if html_only: print("OK", hp); return
    try: from playwright.sync_api import sync_playwright
    except ImportError: raise SystemExit(f"playwright belum ada. HTML tersimpan di {hp}; cetak dari Chrome, atau pip install playwright")
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": int(w*3.7795), "height": int(h*3.7795)})
        pg.goto(hp.resolve().as_uri(), wait_until="load"); pg.evaluate("document.fonts.ready")
        over = pg.evaluate("""()=>[...document.querySelectorAll('.page')].flatMap((p,i)=>{const r=p.getBoundingClientRect();
          const f=p.querySelector('footer');const lim=f?f.getBoundingClientRect().top-18:r.bottom;
          return [...p.querySelectorAll('h1,h2,p,table,figure,blockquote,.kpis,.meta,.sub,.photo,ol')].some(x=>{const b=x.getBoundingClientRect();return b.bottom>lim+1||b.right>r.right+1})?[i+1]:[]})""")
        pg.pdf(path=str(out), prefer_css_page_size=True, print_background=True); b.close()
    print(f"OK {out}: {len(spec['pages'])} halaman, tema {t['id']}")
    if over: print("WARNING content overflows on pages:", over, "-> shorten the text or split the page")

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("spec"); a.add_argument("-o", "--out", default="dokumen.pdf")
    a.add_argument("--theme"); a.add_argument("--seed"); a.add_argument("--html-only", action="store_true"); x = a.parse_args()
    build(load_spec(x.spec), x.out, x.theme, x.seed, x.html_only)
