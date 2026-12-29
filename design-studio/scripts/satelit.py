"""Ambil citra Sentinel-2 warna asli (10 m) untuk latar/peta: sumber terbuka, tanpa akun.
python satelit.py --bbox LON_MIN LAT_MIN LON_MAX LAT_MAX -o citra.png [--mulai 2025-01-01] [--awan 8]
Butuh: pip install rasterio. Kredit wajib: 'Contains modified Copernicus Sentinel data <tahun>'.
Bila TLS gagal di balik proxy, set CURL_CA_BUNDLE dan GDAL_CURL_CA_BUNDLE ke berkas CA yang dipakai sistem.
Berkas .json di samping PNG menyimpan CRS dan transform untuk menumpuk data vektor (lihat ke_piksel)."""
import argparse, json, datetime as dt, urllib.request
from pathlib import Path

def ambil(bbox, keluar, mulai="2024-01-01", awan=8):
    import numpy as np, rasterio
    from rasterio.warp import transform_bounds
    from rasterio.windows import from_bounds
    from PIL import Image
    q = {"collections": ["sentinel-2-c1-l2a"], "bbox": bbox, "limit": 100, "query": {"eo:cloud_cover": {"lt": awan}},
         "datetime": f"{mulai}T00:00:00Z/{dt.date.today()}T23:59:59Z"}
    req = urllib.request.Request("https://earth-search.aws.element84.com/v1/search", json.dumps(q).encode(),
                                 {"Content-Type": "application/json"})
    f = json.load(urllib.request.urlopen(req, timeout=60))["features"]
    if not f: raise SystemExit("Tidak ada citra; longgarkan --awan atau --mulai")
    for s in sorted(f, key=lambda x: x["properties"]["eo:cloud_cover"]):  # skip scenes that only cover part of the bbox
        with rasterio.open(s["assets"]["visual"]["href"]) as d:
            jendela = from_bounds(*transform_bounds("EPSG:4326", d.crs, *bbox), d.transform)
            a = d.read(window=jendela, boundless=True)
        if (a.max(axis=0) == 0).mean() < .01: break
    else: raise SystemExit("No scene covers the whole bbox; shrink it or relax --awan")
    if True:
        meta = {"id": s["id"], "tanggal": s["properties"]["datetime"][:10], "awan": s["properties"]["eo:cloud_cover"],
                "crs": str(d.crs), "transform": list(d.window_transform(jendela))[:6]}
    im = np.clip(np.moveaxis(a, 0, 2) / 255.0, 0, 1) ** .85
    Image.fromarray((im * 255).astype("uint8")).save(keluar)
    Path(keluar).with_suffix(".json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return meta

def ke_piksel(lons, lats, meta):
    """koordinat lon/lat -> piksel pada PNG hasil ambil()"""
    from rasterio.warp import transform
    from rasterio import Affine
    X, Y = transform("EPSG:4326", meta["crs"], list(lons), list(lats)); inv = ~Affine(*meta["transform"])
    return [inv * (x, y) for x, y in zip(X, Y)]

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--bbox", nargs=4, type=float, required=True)
    p.add_argument("-o", default="citra.png"); p.add_argument("--mulai", default="2024-01-01"); p.add_argument("--awan", type=float, default=8)
    a = p.parse_args(); print(ambil(a.bbox, a.o, a.mulai, a.awan))
