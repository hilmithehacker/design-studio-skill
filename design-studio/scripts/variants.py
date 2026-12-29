#!/usr/bin/env python3
"""Satu isi, banyak rupa: python variants.py spec.yaml -o varian/ -n 6 [--themes a,b] [--seed 1]
Menggabungkan tema × gaya × cermin × gaya cover; membuat lembar pratinjau bila soffice + pdftoppm ada."""
import argparse, json, random, shutil, subprocess, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("-o", "--out", default="varian"); ap.add_argument("-n", type=int, default=6)
    ap.add_argument("--themes"); ap.add_argument("--seed", type=int, default=1); a = ap.parse_args()
    rng = random.Random(a.seed); src = Path(a.spec).resolve(); out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    th = json.loads((HERE.parent / "assets/themes.json").read_text(encoding="utf-8"))
    names = a.themes.split(",") if a.themes else rng.sample([k for k, v in th.items() if "grad" in v], a.n)
    sys.path.insert(0, str(HERE)); import gaya
    styles = rng.sample(gaya.CYCLE, len(gaya.CYCLE)); covers = ["center", "mosaic", "right", "typo", "band", "glass", "masthead", "year", "mapart", "notch"]; rng.shuffle(covers)
    doc = yaml.safe_load(src.read_text(encoding="utf-8")); made = []
    for i in range(a.n):
        d = json.loads(json.dumps(doc, default=str)); d["theme"] = names[i % len(names)]; g = styles[i % len(styles)]; d["gaya"] = g; d.pop("look", None)
        for p in d.get("pages", []):
            if p.get("layout") == "cover": p["style"] = covers[i % len(covers)]
            elif p.get("template") or p.get("blocks"): p.pop("gaya", None); p["mirror"] = ["", "x", "y", "xy"][i % 4]
        tmp = src.parent / f"_varian{i + 1}.yaml"; tmp.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
        dst = out / f"v{i + 1}_{d['theme']}_{g}.pptx"
        r = subprocess.run([sys.executable, str(HERE / ("build_dense.py" if "pages" in d else "build_deck.py")), str(tmp), "-o", str(dst)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        tmp.unlink()
        if r.returncode: print(r.stderr[-800:]); sys.exit(1)
        made.append(dst); print(dst.name)
    so, pp = shutil.which("soffice"), shutil.which("pdftoppm")
    if so and pp:
        from PIL import Image
        rows = []
        for f in made:
            subprocess.run([so, "--headless", "--convert-to", "pdf", "--outdir", str(out), str(f)], capture_output=True)
            subprocess.run([pp, "-r", "40", "-png", "-f", "3", "-l", "6", str(f.with_suffix(".pdf")), str(f.with_suffix(""))], capture_output=True)
            pg = sorted(out.glob(f.stem + "-*.png")); ims = [Image.open(p).convert("RGB") for p in pg]
            row = Image.new("RGB", (sum(x.width + 8 for x in ims), max(x.height for x in ims)), "#777777")
            px = 0
            for x in ims: row.paste(x, (px, 0)); px += x.width + 8
            rows.append(row)
            for p in pg: p.unlink()
        sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height + 8 for r in rows)), "#777777"); y = 0
        for r_ in rows: sheet.paste(r_, (0, y)); y += r_.height + 8
        sheet.save(out / "pratinjau.jpg", quality=86); print("pratinjau:", out / "pratinjau.jpg")

if __name__ == "__main__": main()
