"""Jembatan ke mesin konsultan klasik (build_deck.py): halaman {layout: klasik, slide: {layout: matrix, ...}}."""
import build_deck as bd

def render(c, p, doc):
    if abs(c.W - 13.333) > .1: raise SystemExit("layout klasik hanya untuk ukuran 16:9")
    d = p["slide"]
    if d.get("layout") not in bd.LAYOUTS: raise SystemExit(f"klasik: layout '{d.get('layout')}' tidak dikenal. Pilihan: {', '.join(bd.LAYOUTS)}")
    deck = bd.Deck(dict(c.t), {"footer": doc.get("org", "")}, p.get("seed", 3 + c.page))
    deck.p, deck.no = c.prs, c.page
    getattr(deck, d["layout"])(d)
    if d.get('takeaway') and d['layout'] == 'matrix':
        deck.takeaway(deck.p.slides[-1], 664, 316, 248, 146, d['takeaway'])
    c.page = deck.no; c.slide = c.prs.slides[-1]; c.sh = c.slide.shapes
