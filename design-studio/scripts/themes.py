"""Muat tema dan cek kontras WCAG.  python themes.py            -> daftar + audit
python themes.py --check my_theme.json  -> audit tema buatan sendiri"""
import json, sys
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "assets" / "themes.json"

def load(name, overrides=None):
    themes = json.loads(PATH.read_text(encoding="utf-8"))
    if name not in themes:
        sys.exit(f"Tema '{name}' tidak ada. Pilihan: {', '.join(themes)}")
    t = dict(themes[name]); t.update(overrides or {}); t["id"] = name
    t["on_dark"] = best_on(t["dark"]); t["on_accent"] = best_on(t["accent"])
    return t

def _lum(h):
    c = [int(h.lstrip("#")[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def ratio(a, b):
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)

def best_on(bg):
    return max(("#FFFFFF", "#0B1120"), key=lambda c: ratio(c, bg))

RULES = [("ink", "bg", 7), ("ink", "surface", 7), ("muted", "bg", 4.5), ("muted", "surface", 4.5),
         ("accent", "bg", 4.5), ("accent2", "bg", 3)]

def audit(t):
    return [f"{f} di atas {b}: {ratio(t[f], t[b]):.2f} < {m}" for f, b, m in RULES if ratio(t[f], t[b]) < m]

if __name__ == "__main__":
    if "--check" in sys.argv:
        t = json.loads(Path(sys.argv[-1]).read_text(encoding="utf-8"))
        print("\n".join(audit(t)) or "LOLOS"); sys.exit(bool(audit(t)))
    bad = 0
    for name, t in json.loads(PATH.read_text(encoding="utf-8")).items():
        p = audit(t); bad += bool(p)
        print(f"{name:22} {t['head']} + {t['body']:20} | {t['use']}  {'OK' if not p else p}")
    sys.exit(bad)
