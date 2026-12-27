"""Pemeriksa ciri AI slop pada .pptx, .docx, .md, atau .txt.
  python slop_check.py berkas
Semua temuan heuristik: baca, lalu putuskan. Nol temuan tidak berarti desainnya bagus."""
import collections, colorsys, re, statistics, sys
from pathlib import Path

PHRASES = {
 "basa-basi": r"di era (digital|modern|globalisasi)|seiring (berjalannya waktu|dengan perkembangan)|tidak dapat dipungkiri|perlu diketahui bahwa|in today's",
 "membesarkan arti": r"(peran|hal) (yang )?(sangat )?(krusial|vital)|tonggak (penting|sejarah)|memainkan peran|pivotal|testament",
 "bahasa iklan": r"inovatif|holistik|sinergi|revolusioner|memukau|seamless|cutting-edge|game.changer|delve|tapestry|leverage",
 "kata gemuk": r"dalam rangka untuk|merupakan sebuah|adalah merupakan|melakukan (analisis|identifikasi|pemetaan)",
 "atribusi kabur": r"para (ahli|pakar) (menilai|berpendapat|sepakat)|banyak (studi|penelitian) (menunjukkan|membuktikan)|experts (say|argue)",
 "bukan sekadar X": r"bukan (hanya|sekadar)[^.]{0,80}(melainkan|tetapi juga|tapi juga)|not (just|only)[^.]{0,80}but",
 "penutup motivasional": r"mari (kita|bersama)|wujudkan masa depan",
 "sisa obrolan": r"semoga (ini )?membantu|tentu saja!|great question",
}
LINK = r"\b(selain itu|oleh karena itu|dengan demikian|hal ini menunjukkan|lebih lanjut|di sisi lain|moreover|furthermore)\b"

def text_checks(blocks, add):
    full = "\n".join(blocks)
    for name, rx in PHRASES.items():
        hit = [m.group(0) for m in re.finditer(rx, full, re.I)]
        if hit: add(f"tulisan: {name} x{len(hit)}, mis. '{hit[0][:60]}'")
    words = max(1, len(full.split()))
    n = len(re.findall(LINK, full, re.I))
    if n >= 3 and n / words * 1000 > 4: add(f"tulisan: penghubung beruntun {n} kali dalam {words} kata")
    if full.count("\u2014") >= 3: add(f"tulisan: tanda pisah panjang {full.count(chr(8212))} kali")
    lens = [len(s.split()) for b in blocks for s in re.split(r"(?<=[.!?])\s+", b) if len(s.split()) > 4]
    if len(lens) >= 12 and statistics.pstdev(lens) / statistics.mean(lens) < .28:
        add(f"tulisan: panjang kalimat seragam (rata-rata {statistics.mean(lens):.0f} kata)")
    if re.search(r"[\U0001F300-\U0001FAFF]", full): add("desain: emoji dipakai")

def hue_families(cols):
    hs = []
    for c in cols:
        h, l, s = colorsys.rgb_to_hls(*(int(c[i:i+2], 16) / 255 for i in (0, 2, 4)))
        if s > .35 and .15 < l < .85: hs.append(int(h * 12 + .5) % 12)
    k = collections.Counter(hs); tot = sum(k.values()) or 1
    return [x for x, v in k.items() if v / tot > .04]

def pptx_checks(path, add):
    from pptx import Presentation
    from pptx.oxml.ns import qn
    p = Presentation(path); W, H = p.slide_width, p.slide_height; n = len(p.slides)
    blocks, cols, titles = [], [], []
    multi = gtext = bar = banner = cards = caps = 0
    for s in p.slides:
        root = s._element
        cols += [x.get("val").upper() for x in root.iter(qn("a:srgbClr"))]
        for g in root.iter(qn("a:gradFill")):
            if len(hue_families([x.get("val").upper() for x in g.iter(qn("a:srgbClr"))])) > 1: multi += 1
            if g.getparent().tag == qn("a:rPr"): gtext += 1
        sizes = collections.Counter(); b1 = b2 = False; heads = []
        for sh in s.shapes:
            if sh.left is None: continue
            w, h, x, y = sh.width / W, sh.height / H, sh.left / W, sh.top / H
            tx = sh.text_frame.text.strip() if sh.has_text_frame else ""
            if tx:
                blocks.append(tx)
                sz = max((r.font.size.pt for q in sh.text_frame.paragraphs for r in q.runs if r.font.size), default=0)
                if y < .2 and sz >= 20: heads.append(tx)
                if tx.isupper() and len(tx) > 8 and sz <= 12: caps += 1
            else:
                if w < .012 and h > .06 and x < .08 and y < .2: b1 = True
                if w > .8 and .05 < h < .15 and y > .72: b2 = True
                if .1 < w < .45 and .12 < h < .7: sizes[(round(w, 2), round(h, 2))] += 1
        bar += b1; banner += b2; titles += heads[:1]
        cards += any(v >= 3 for v in sizes.values())
    fam = hue_families(cols)
    if len(fam) > 3: add(f"desain: {len(fam)} keluarga warna (usahakan 3 atau kurang; harmonize.py)")
    if multi: add(f"desain: {multi} gradien lintas warna")
    if gtext: add(f"desain: {gtext} teks bergradien")
    for val, label in ((bar, "garis aksen di samping judul"), (banner, "kotak/pita penutup di bawah"), (cards, "tiga atau lebih kartu seukuran")):
        if n >= 5 and val / n > .4: add(f"desain: {label} di {val} dari {n} slide")
    if caps > n * .5: add(f"desain: {caps} label huruf kapital kecil")
    pat = [t for t in titles if re.match(r"^[^,:?]{6,40}, [^,]{6,50}$", t)]
    if len(pat) >= 3: add(f"tulisan: {len(pat)} judul berpola 'X, Y', mis. '{pat[0]}'")
    return blocks

def main(path):
    out = []; ext = Path(path).suffix.lower()
    if ext == ".pptx": blocks = pptx_checks(path, out.append)
    elif ext == ".docx":
        import docx; blocks = [q.text for q in docx.Document(path).paragraphs if q.text.strip()]
    else: blocks = [b for b in Path(path).read_text(encoding="utf-8").split("\n") if b.strip()]
    text_checks(blocks, out.append)
    print("\n".join("CEK  " + x for x in out) if out else "Tidak ada ciri yang terdeteksi otomatis.")
    return out

if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace"); main(sys.argv[1])
