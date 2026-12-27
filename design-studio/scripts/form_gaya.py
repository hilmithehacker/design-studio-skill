"""Formulir pilihan gaya bergambar: satu berkas HTML tanpa internet.
python3 form_gaya.py -o pilih_gaya.html [--png pratinjau.png]
"""
import argparse, base64, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
a = argparse.ArgumentParser(); a.add_argument("-o", default="pilih_gaya.html"); a.add_argument("--png"); a = a.parse_args()
css = ""
for nama, berkas, bobot in [("PJS", "plusjakartasans-latin-var", "200 800"), ("Fraunces", "fraunces-latin-var", "100 900"),
                            ("Anton", "anton-latin-400-normal", "400"), ("Caveat", "caveat-latin-700-normal", "700"),
                            ("Inter", "inter-latin-700-normal", "700"), ("Poppins", "poppins-latin-700-normal", "700"),
                            ("Mont", "montserrat-latin-700-normal", "700"), ("Grotesk", "space-grotesk-latin-700-normal", "700"),
                            ("DMSans", "dm-sans-latin-700-normal", "700"), ("Outfit", "outfit-latin-700-normal", "700"),
                            ("Sora", "sora-latin-700-normal", "700"), ("Manrope", "manrope-latin-700-normal", "700"),
                            ("Bebas", "bebas-neue-latin-400-normal", "400"), ("Oswald", "oswald-latin-700-normal", "700"),
                            ("Archivo", "archivo-black-latin-400-normal", "400"), ("Playfair", "playfair-display-latin-700-normal", "700"),
                            ("DMSerif", "dm-serif-display-latin-400-normal", "400"), ("Lora", "lora-latin-700-normal", "700")]:
    b = base64.b64encode((R / "assets/fonts" / f"{berkas}.woff2").read_bytes()).decode()
    css += f"@font-face{{font-family:'{nama}';font-weight:{bobot};src:url(data:font/woff2;base64,{b}) format('woff2')}}"
keluar = pathlib.Path(a.o)
keluar.write_text((R / "assets/form/pilih_gaya.html").read_text(encoding="utf-8").replace("/*FONTS*/", css), encoding="utf-8")
print(keluar)
if a.png:  # cadangan untuk AI/aplikasi yang tidak bisa membuka HTML
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try: br = p.chromium.launch(channel="chrome")
        except Exception: br = p.chromium.launch()
        h = br.new_page(viewport={"width": 1280, "height": 900}); err = []
        h.on("pageerror", lambda e: err.append(str(e)))
        h.goto(keluar.resolve().as_uri()); h.wait_for_timeout(800)
        h.add_style_tag(content="aside,nav{position:static;max-height:none}")
        h.screenshot(path=a.png, full_page=True); br.close()
        if err: raise SystemExit("\n".join(err))
