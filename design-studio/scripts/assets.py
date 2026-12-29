#!/usr/bin/env python3
"""Ambil aset open source (perlu internet). Setiap unduhan dicatat di CREDITS.md di folder tujuan.
  python assets.py icon tabler:bus mdi:home-flood        ikon Iconify -> dipakai blok ({icon: tabler-bus})
  python assets.py photo "mangrove coast" -n 6 -d foto   foto CC0/CC-BY dari Openverse
  python assets.py commons "Semarang harbor" -d foto     Wikimedia Commons
  python assets.py boundary IDN ADM2 -d geo              batas administrasi geoBoundaries (GeoJSON)
  python assets.py osm "building" -6.97,110.40,-6.95,110.43 -d geo   fitur OSM (bbox S,W,N,E)
  python assets.py sources                               daftar sumber & lisensi"""
import argparse, io, json, re, sys, tarfile, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ICONS = Path(__file__).resolve().parent.parent / "assets" / "icons.json"
UA = {"User-Agent": "design-studio/1.0 (riset & desain non-komersial)"}

def get(url, data=None):
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=60) as r: return r.read()

def credit(d, line):
    with open(Path(d) / "CREDITS.md", "a", encoding="utf-8") as f: f.write("- " + line + "\n")

def slug(s): return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()[:50] or "aset"

def svg_to_lines(svg):
    """SVG -> polyline pada kanvas 24×24 (perlu: pip install svgelements)"""
    try: import svgelements as se
    except ImportError: sys.exit("butuh: pip install svgelements")
    head = re.search(r"<svg[^>]*>", svg).group(0)
    vb = re.search(r'viewBox="([^"]+)"', head); size = max(float(v) for v in vb.group(1).split()[2:]) if vb else 24
    body = svg[svg.index(head) + len(head):]   # buang width/height "1em" dari akar
    clean = f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">{body}'
    doc = se.SVG.parse(io.StringIO(clean.replace("currentColor", "#000000")), reify=True)
    out = []
    for el in doc.elements():
        if not isinstance(el, se.Shape): continue
        for sub in se.Path(el).as_subpaths():
            path = se.Path(sub); pts = []
            for seg in path:
                if isinstance(seg, se.Move): pts.append((seg.end.x, seg.end.y))
                elif isinstance(seg, (se.Line, se.Close)): pts.append((seg.end.x, seg.end.y))
                else: pts += [(seg.point(i / 8).x, seg.point(i / 8).y) for i in range(1, 9)]
            if len(pts) > 1: out.append([[round(x * 24 / size, 2), round(y * 24 / size, 2)] for x, y in pts])
    return out

def icon_svg(prefix, name):
    try: return get(f"https://api.iconify.design/{prefix}/{name}.svg").decode()
    except Exception:  # cadangan: paket npm @iconify-json/<set>
        meta = json.loads(get(f"https://registry.npmjs.org/@iconify-json/{prefix}/latest"))
        tar = tarfile.open(fileobj=io.BytesIO(get(meta["dist"]["tarball"])), mode="r:gz")
        data = json.load(tar.extractfile("package/icons.json"))
        ic = data["icons"].get(name)
        if not ic: sys.exit(f"ikon {prefix}:{name} tidak ada")
        w, h = ic.get("width", data.get("width", 16)), ic.get("height", data.get("height", 16))
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{ic["body"]}</svg>'

def cmd_icon(a):
    store = json.loads(ICONS.read_text(encoding="utf-8")); table = store.get("icons", store)
    for ref in a.query:
        prefix, name = ref.split(":"); lines = svg_to_lines(icon_svg(prefix, name))
        table[f"{prefix}-{name}"] = lines
        print(f"ikon ditambahkan: {prefix}-{name}  (periksa lisensi set '{prefix}' di icon-sets.iconify.design)")
    ICONS.write_text(json.dumps(store, separators=(",", ":")), encoding="utf-8")

def save(d, name, url, line):
    Path(d).mkdir(parents=True, exist_ok=True); p = Path(d) / name; p.write_bytes(get(url)); credit(d, f"{name} — {line}"); print(p)

def cmd_photo(a):
    q = urllib.parse.urlencode({"q": a.query[0], "license": "cc0,pdm,by", "page_size": a.n, "aspect_ratio": "wide"})
    for i, r in enumerate(json.loads(get(f"https://api.openverse.org/v1/images/?{q}"))["results"]):
        try: save(a.dir, f"{slug(a.query[0])}-{i + 1}.jpg", r["url"], f"\"{r.get('title')}\" oleh {r.get('creator')}, {r.get('license', '').upper()} {r.get('license_version') or ''}, {r.get('foreign_landing_url')} (verifikasi lisensi di halaman sumber)")
        except Exception as e: print("lewati:", e)

def cmd_commons(a):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": a.query[0] + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": a.n, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 2400})
    pages = json.loads(get(f"https://commons.wikimedia.org/w/api.php?{q}")).get("query", {}).get("pages", {})
    for i, pg in enumerate(pages.values()):
        ii = pg["imageinfo"][0]; md = ii.get("extmetadata", {}); v = lambda k: re.sub("<[^>]+>", "", md.get(k, {}).get("value", "")).strip()
        url = ii.get("thumburl") or ii["url"]
        save(a.dir, f"{slug(a.query[0])}-{i + 1}{Path(urllib.parse.urlparse(url).path).suffix.lower()}", url, f"{pg['title']} oleh {v('Artist')}, {v('LicenseShortName')}, {ii.get('descriptionurl')}")

def cmd_boundary(a):
    iso, adm = a.query[0].upper(), a.query[1].upper()
    m = json.loads(get(f"https://www.geoboundaries.org/api/current/gbOpen/{iso}/{adm}/"))
    save(a.dir, f"{iso}_{adm}.geojson", m.get("simplifiedGeometryGeoJSON") or m["gjDownloadURL"], f"geoBoundaries {iso} {adm}, tahun {m.get('boundaryYearRepresented')}, lisensi {m.get('boundaryLicense')}, sumber {m.get('boundarySource')}. Bukan batas resmi BIG.")

def cmd_osm(a):
    key, bbox = a.query[0], a.query[1]
    sel = f'["{key.split("=")[0]}"="{key.split("=")[1]}"]' if "=" in key else f'["{key}"]'
    q = f"[out:json][timeout:60];(way{sel}({bbox});node{sel}({bbox}););out geom;"
    els = json.loads(get("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode()))["elements"]
    fs = []
    for e in els:
        if e["type"] == "node": g = {"type": "Point", "coordinates": [e["lon"], e["lat"]]}
        else:
            co = [[p["lon"], p["lat"]] for p in e.get("geometry", [])]
            if len(co) < 2: continue
            g = {"type": "Polygon", "coordinates": [co]} if co[0] == co[-1] and len(co) > 3 else {"type": "LineString", "coordinates": co}
        fs.append({"type": "Feature", "geometry": g, "properties": e.get("tags", {})})
    Path(a.dir).mkdir(parents=True, exist_ok=True); p = Path(a.dir) / f"osm-{slug(key)}.geojson"
    p.write_text(json.dumps({"type": "FeatureCollection", "features": fs}), encoding="utf-8")
    credit(a.dir, f"{p.name} — © OpenStreetMap contributors, ODbL, via Overpass API"); print(p, len(fs), "fitur")

def cmd_sources(a):
    print((ICONS.parent.parent / "references" / "16_asset_sources.md").read_text(encoding="utf-8"))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["icon", "photo", "commons", "boundary", "osm", "sources"]); ap.add_argument("query", nargs="*")
    ap.add_argument("-d", "--dir", default="aset"); ap.add_argument("-n", type=int, default=4)
    a = ap.parse_args()
    try: globals()["cmd_" + a.cmd](a)
    except urllib.error.URLError as e: sys.exit(f"gagal mengunduh ({e}). Cek internet / tunggu bila 429, atau unduh manual (assets.py sources).")

if __name__ == "__main__": main()
