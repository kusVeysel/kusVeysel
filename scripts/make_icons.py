"""
Teknoloji ikonlarini 3 boyutlu, hacimli karolara cevirir.

Kaynak: assets/icons/*.svg
  - 128x128 duz logolar (devicon) -> koyu, notr bir karonun ustune yerlesir
  - 256x256, kendi renkli zemini olan ikonlar (mvc, jwt, ...) -> zemin rengi karonun rengi olur
Cikti: assets/tech/<ad>.svg

Calistirma:  python scripts/make_icons.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "icons"
OUT = ROOT / "assets" / "tech"

NEUTRAL = "#2b2f36"  # duz logolarin karo rengi (notr koyu gri)

W, H = 128, 148          # karo SVG boyutu
X, Y, S, R = 8, 6, 112, 26  # ust yuzey: konum, kenar, kose yaricapi
DEPTH = 14               # karonun kalinligi


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(h, k):
    """k > 0 aclar, k < 0 koyulastirir."""
    r, g, b = hex_rgb(h)
    if k >= 0:
        r, g, b = (c + (255 - c) * k for c in (r, g, b))
    else:
        r, g, b = (c * (1 + k) for c in (r, g, b))
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, round(c))) for c in (r, g, b)))


def load(name):
    txt = (SRC / f"{name}.svg").read_text(encoding="utf-8")
    txt = re.sub(r"<metadata>.*?</metadata>", "", txt, flags=re.S)
    txt = re.sub(r"<c2pa:manifest>.*?</c2pa:manifest>", "", txt, flags=re.S)
    m = re.search(r"<svg([^>]*)>(.*)</svg>", txt, flags=re.S)
    attrs, body = m.group(1), m.group(2).strip()
    vb = re.search(r'viewBox="([^"]+)"', attrs).group(1)
    size = float(vb.split()[2])
    # Ids'leri ikon adina gore onekle (ayni dosyada cakisma olmasin)
    body = re.sub(r'id="([^"]+)"', lambda g: f'id="{name}-{g.group(1)}"', body)
    body = re.sub(r"url\(#([^)]+)\)", lambda g: f"url(#{name}-{g.group(1)})", body)
    body = re.sub(r'href="#([^"]+)"', lambda g: f'href="#{name}-{g.group(1)}"', body)

    if size >= 256:
        # Kendi zemini olan ikon: ilk rect'i zemin rengi olarak al ve cikar
        rm = re.match(r'<rect[^>]*fill="(#[0-9A-Fa-f]{3,6})"[^>]*/>', body)
        color = rm.group(1)
        body = body[rm.end():]
        logo = f'<svg x="{X}" y="{Y}" width="{S}" height="{S}" viewBox="0 0 256 256">{body}</svg>'
    else:
        color = NEUTRAL
        pad = 22
        logo = (f'<svg x="{X + pad}" y="{Y + pad}" width="{S - 2 * pad}" height="{S - 2 * pad}" '
                f'viewBox="{vb}">{body}</svg>')
    return color, logo


def tile(name):
    base, logo = load(name)
    top_hi, top_lo = shade(base, .16), shade(base, -.06)
    side_hi, side_lo = shade(base, -.30), shade(base, -.58)
    bottom = Y + S + DEPTH
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="t-face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top_hi}"/><stop offset="1" stop-color="{top_lo}"/></linearGradient>
<linearGradient id="t-side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{side_hi}"/><stop offset="1" stop-color="{side_lo}"/></linearGradient>
<linearGradient id="t-gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".30"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="t-rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset=".5" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></linearGradient>
<clipPath id="t-clip"><rect x="{X}" y="{Y}" width="{S}" height="{S}" rx="{R}"/></clipPath>
<filter id="t-blur" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3.2"/></filter>
<filter id="t-drop" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="2.5" stdDeviation="2" flood-color="#000" flood-opacity=".35"/></filter>
</defs>
<ellipse cx="{W / 2}" cy="{bottom + 2}" rx="{S / 2 - 4}" ry="6" fill="#000" opacity=".35" filter="url(#t-blur)"/>
<rect x="{X}" y="{Y + DEPTH}" width="{S}" height="{S}" rx="{R}" fill="url(#t-side)"/>
<rect x="{X}" y="{Y}" width="{S}" height="{S}" rx="{R}" fill="url(#t-face)"/>
<g clip-path="url(#t-clip)"><ellipse cx="{W / 2}" cy="{Y - 10}" rx="{S * .78}" ry="{S * .48}" fill="url(#t-gloss)"/></g>
<rect x="{X + .75}" y="{Y + .75}" width="{S - 1.5}" height="{S - 1.5}" rx="{R - .75}" fill="none" stroke="url(#t-rim)" stroke-width="1.5"/>
<g filter="url(#t-drop)">{logo}</g>
</svg>
'''


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = sorted(p.stem for p in SRC.glob("*.svg"))
    for n in names:
        (OUT / f"{n}.svg").write_text(tile(n), encoding="utf-8")
    print(f"{len(names)} karo uretildi -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
