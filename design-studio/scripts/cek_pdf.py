"""Pemeriksa visual untuk PDF dari alat apa pun.  python cek_pdf.py deck.pdf
Temuan bersifat petunjuk; tetap lihat lembar kontak (pdftoppm + montage)."""
import sys, pdfplumber

def main(path):
    fonts, total, flat = set(), 0, []
    with pdfplumber.open(path) as pdf:
        for n, pg in enumerate(pdf.pages, 1):
            W, H = float(pg.width), float(pg.height); k = H / 540; out = []
            ch = [c for c in pg.chars if c["text"].strip()]
            fonts |= {c["fontname"].split("+")[-1].split("-")[0] for c in ch}
            photo = [i for i in pg.images if not i["stream"].attrs.get("SMask") and i["width"] > 60]  # ber-SMask = bayangan
            if any(i["width"] > W * .95 and i["height"] > H * .95 for i in photo) and not pg.rects and not pg.curves:
                flat.append(n); continue
            small = sum(c["size"] < 9 * k for c in ch)
            if ch and small / len(ch) > .2: out.append(f"teks kecil (<9 pt) {small/len(ch):.0%}")
            lines = pg.extract_text_lines(return_chars=False)
            hit = [(a["text"][:20], b["text"][:20]) for i, a in enumerate(lines) for b in lines[i+1:]
                   if min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]) > 4 and min(a["bottom"], b["bottom"]) - max(a["top"], b["top"]) > .45 * (a["bottom"] - a["top"])]
            if hit: out.append(f"teks bertabrakan: {hit[0][0]!r} / {hit[0][1]!r}")
            boxes = [r for r in pg.rects + pg.curves if 90 < r["x1"] - r["x0"] < W * .8 and 30 < r["bottom"] - r["top"] < H * .7]
            for t in pg.extract_words():
                cy = (t["top"] + t["bottom"]) / 2
                if any(r["top"] < cy < r["bottom"] and (t["x0"] + 3 < r[e] < t["x1"] - 3) for r in boxes for e in ("x0", "x1")):
                    out.append(f"teks memotong tepi kotak: {t['text'][:30]!r}"); break
            img = sum(max(0, min(i["x1"], W) - max(i["x0"], 0)) * max(0, min(i["bottom"], H) - max(i["top"], 0)) for i in photo) / (W * H)
            if img > .15: out.append(f"gambar tempel {img:.0%} halaman: pastikan relevan, tajam, dan segaya")
            bot = [t["bottom"] for t in lines if t["bottom"] < H * .92] + [o["bottom"] for o in pg.rects + pg.curves + pg.images if o["bottom"] < H * .92]
            if n > 1 and bot and max(bot) < H * .7: out.append(f"sepertiga bawah kosong (isi berhenti di {max(bot)/H:.0%})")
            for m in out: print(f"hal {n}: {m}")
            total += len(out)
    if len(fonts) > 3: print(f"seluruh deck: {len(fonts)} keluarga font ({', '.join(sorted(fonts))})"); total += 1
    if flat: print(f"{len(flat)} halaman berupa gambar utuh: tata letak tidak bisa diperiksa otomatis, teks tidak bisa diedit rapi. Periksa lembar kontak."); total += 1
    print(f"{total} temuan")

if __name__ == "__main__": main(sys.argv[1])
