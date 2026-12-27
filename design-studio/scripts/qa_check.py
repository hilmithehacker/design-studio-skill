"""Pemeriksa otomatis deck .pptx + lembar kontak PNG untuk dilihat mata.
  python qa_check.py deck.pptx [--sheet qa.png]
ERROR = wajib diperbaiki. CEK = periksa manual (heuristik bisa salah).
"""
import argparse, glob, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from pptx import Presentation
from pptx.util import Emu
from build_deck import lines_needed as _estimate
from canvas import wrap, font_file

def lines_needed(tx, fam, size, bold, width_pt):
    """pakai metrik font asli bila terpasang, kalau tidak pakai perkiraan"""
    if font_file(fam, bold): return len(wrap(tx, fam, size, bold, width_pt / 72 * 1.01))
    return _estimate(tx, fam, size, bold, width_pt)

SLOP = ["di era digital", "di era modern", "tidak dapat dipungkiri", "seiring berjalannya waktu", "solusi inovatif",
        "solusi holistik", "sinergi", "game changer", "revolusioner", "mari kita", "lebih dari sekadar", "dalam rangka untuk",
        "unlock", "seamless", "cutting-edge", "leverage", "delve", "tapestry", "in today's"]
DEFAULT_FONTS = {"calibri", "arial", "times new roman", "segoe ui"}
TOPIC = re.compile(r"^(analisis|gambaran|tinjauan|latar belakang|pendahuluan|kondisi|data|hasil|pembahasan|profil|overview|introduction)\b", re.I)

def check(path):
    prs = Presentation(path); W, H = prs.slide_width, prs.slide_height; out = []
    for i, s in enumerate(prs.slides, 1):
        def add(level, msg): out.append(f"{level:5} slide {i}: {msg}")
        texts, has_chart, has_source = [], False, False
        for sh in s.shapes:
            if sh.has_chart or sh.has_table: has_chart = True
            if sh.has_text_frame and sh.text_frame.text.strip() and sh.left is not None and not sh.rotation and (sh.left < -12700 or sh.top < -12700 or sh.left+sh.width > W+12700 or sh.top+sh.height > H+12700):
                add("ERROR", f"objek keluar kanvas ({sh.name})")
            if not sh.has_text_frame or not sh.text_frame.text.strip(): continue
            tx = sh.text_frame.text; texts.append(tx)
            if tx.startswith(("Source", "Sumber")): has_source = True
            runs = [r for p in sh.text_frame.paragraphs for r in p.runs if r.font.size]
            if not runs: continue
            r = runs[0]; size = r.font.size.pt; fam = r.font.name or ""
            if fam.lower() in DEFAULT_FONTS: add("CEK", f"font bawaan {fam}")
            if size < 9 and not tx.startswith(("Source", "Sumber")) and not re.search(r"(·\s*)?\d+$", tx): add("CEK", f"teks {size:g} pt terlalu kecil: '{tx[:40]}'")
            need = lines_needed(tx, fam, size, bool(r.font.bold), Emu(sh.width).pt) * size * 1.15
            if not sh.rotation and need > Emu(sh.height).pt * 1.12 and need - Emu(sh.height).pt > size*.6:
                add("ERROR", f"teks meluap: '{tx[:50]}'")
            if sh.name == "Judul":
                if TOPIC.match(tx.strip()) and i > 1: add("CEK", f"judul topik, ubah jadi kalimat kesimpulan: '{tx}'")
                if len(tx.split()) > 18: add("CEK", f"judul {len(tx.split())} kata, ringkas")
        full = " ".join(texts)
        for w in SLOP:
            if re.search(r"\b" + re.escape(w), full, re.I): add("CEK", f"frasa klise: '{w}'")
        if re.search(r"\[[^\]]{2,}\]|lorem ipsum|\bTBD\b|\bXX+\b", full, re.I): add("ERROR", "placeholder belum diisi")
        if re.search(r"\b\d+\.\d{1,2}\s?%", full): add("CEK", "desimal bergaya Inggris (di teks Indonesia pakai koma: 14,2%)")
        if has_chart and not has_source: add("CEK", "chart/tabel tanpa baris Sumber")
    return out

def sheet(path, png):
    from PIL import Image
    if not (shutil.which("soffice") and shutil.which("pdftoppm")):
        print("Lewati lembar kontak (butuh LibreOffice + poppler). Buka file dan periksa manual."); return
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", d, str(path)], capture_output=True, check=True)
        subprocess.run(["pdftoppm", "-r", "55", "-png", glob.glob(d + "/*.pdf")[0], d + "/s"], check=True)
        ims = [Image.open(x).convert("RGB") for x in sorted(glob.glob(d + "/s-*.png"))]
        w, h = ims[0].size; out = Image.new("RGB", ((w+10)*2, (h+10)*((len(ims)+1)//2)), "#888888")
        for i, im in enumerate(ims): out.paste(im, ((i % 2)*(w+10), (i//2)*(h+10)))
        out.save(png); print("Lembar kontak:", png, "-> LIHAT gambar ini sebelum menyerahkan hasil")

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("pptx"); a.add_argument("--sheet"); x = a.parse_args()
    sys.stdout.reconfigure(errors="replace")
    res = check(x.pptx); print("\n".join(res) if res else "Tidak ada temuan otomatis.")
    if x.sheet: sheet(Path(x.pptx), x.sheet)
    sys.exit(any(r.startswith("ERROR") for r in res))
