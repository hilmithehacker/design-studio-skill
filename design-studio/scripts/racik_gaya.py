#!/usr/bin/env python3
"""Usulkan resep gaya yang saling berbeda. Pakai: racik_gaya.py [-n 3] [--seed 7] [--kunci warna="netral + satu aksen"]"""
import argparse, random

SUMBU = {
    "komposisi": ["pita mendatar", "dua sisi", "satu visual penuh", "kolom majalah", "alur diagonal", "pusat-orbit"],
    "wadah": ["terbuka", "sebagian kartu", "bidang warna", "panel samping", "bingkai tipis"],
    "warna": ["satu hue terang-gelap", "dua hue berlawanan", "netral + satu aksen", "warna dari foto"],
    "huruf": ["sans modern", "sans padat", "display tebal"],
    "visual": ["peta", "grafik besar", "diagram", "foto", "ilustrasi isometrik", "angka besar"],
    "penghubung": ["panah blok", "garis siku", "chevron", "nomor berurutan", "tanpa penghubung"],
    "aksen": ["polos", "tekstur kontur halus", "geometri dari subjek", "bayangan lembut"],
}

def racik(n=3, seed=None, kunci=None, beda=4):
    """n resep; tiap pasangan berbeda pada minimal `beda` sumbu yang tidak dikunci."""
    rng, kunci, hasil = random.Random(seed), dict(kunci or {}), []
    bebas = [k for k in SUMBU if k not in kunci]
    beda = min(beda, len(bebas))
    for _ in range(5000):
        r = {k: kunci.get(k) or rng.choice(v) for k, v in SUMBU.items()}
        if all(sum(r[k] != h[k] for k in bebas) >= beda for h in hasil):
            hasil.append(r)
            if len(hasil) == n:
                break
    return hasil

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("-n", type=int, default=3)
    p.add_argument("--seed", type=int)
    p.add_argument("--kunci", action="append", default=[], help="sumbu=nilai pilihan pengguna")
    a = p.parse_args()
    kunci = dict(x.split("=", 1) for x in a.kunci if "=" in x)
    salah = set(kunci) - set(SUMBU)
    if salah:
        p.error(f"sumbu tidak dikenal: {', '.join(salah)}; pilihan: {', '.join(SUMBU)}")
    for huruf, r in zip("ABCDEFGH", racik(a.n, a.seed, kunci)):
        print(f"{huruf}: " + " | ".join(f"{k}={v}" for k, v in r.items()))
