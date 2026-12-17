#!/usr/bin/env python3
"""
kusVeysel profil README'si icin kareli, parlayan mavi SVG'ler uretir.

Calistirma:
  python scripts/generate.py

Portre icin assets/photo.png (veya ben.jpeg) kullanilir, yoksa GitHub profil
fotografin indirilir. Seri ve katki grafigi README'de canli servislerden gelir
(streak-stats ve ghchart), bu script onlari uretmez.
"""
import base64
import hashlib
import io
import math
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "px"

# ---------------------------------------------------------------- ayarlar
CONFIG = {
    "user": "kusVeysel",
    "hero_word": "VEYSEL",
    "full_name": "Veysel Kuş",
    "tagline": "Backend & Veritabanı Geliştiricisi",
    "sub": "Bilgisayar Mühendisliği öğrencisi · C# / .NET · MSSQL · YOLO · Qiskit",
    # git log tarzinda "hakkimda" satirlari (en yeni en ustte)
    "about": [
        "C# / .NET ve MSSQL ile web uygulamaları geliştiriyor",
        "YOLO ile bot tasarımı ve görüntü işleme üzerine çalışıyor",
        "SSB Kuantum Programlama Hackathonu'na Python & Qiskit ile katıldı",
        "ilişkisel modelleme ve SQL optimizasyonu üzerine çalışıyor",
        "temiz, sürdürülebilir ve ölçeklenebilir backend sistemleri kuruyor",
        "init: Bilgisayar Mühendisliği öğrencisi, backend & veritabanı odaklı",
    ],
    "stack": [
        ("@cs", "C#"), ("@dotnet", ".NET"), ("@c", "C"), ("@cpp", "C++"),
        ("@py", "Python"), ("@dart", "Dart"), ("@js", "JavaScript"), ("@ts", "TypeScript"),
        ("@html", "HTML5"), ("@css", "CSS3"), ("@bootstrap", "Bootstrap"), ("@react", "React"),
        ("@jquery", "jQuery"), ("@mysql", "MySQL"), ("@postman", "Postman"), ("@git", "Git"),
        ("@mvc", "ASP.NET MVC"), ("@webapi", "Web API"), ("@jwt", "JWT"), ("@mssql", "MSSQL"),
        ("@toastr", "Toastr"), ("@yolo", "YOLO"), ("@qiskit", "Qiskit"),
    ],
    # eski README'deki projeler, aciklamalar ve etiketler birebir
    "projects": [
        {"name": "ElektronikSatis", "title": "Voltix — Elektronik Satış",
         "desc": "Katmanlı mimari ve SOLID prensipleriyle geliştirilmiş e-ticaret uygulaması: mağaza vitrini, JWT ile korunan yönetim paneli ve REST API.",
         "tags": ["C#", "ASP.NET Core MVC", "Web API", "JWT", "MSSQL", "Toastr"]},
        {"name": "SuStokTakip", "title": "Su Stok Takip",
         "desc": "C# ASP.NET MVC ve MSSQL ile geliştirilmiş su tüketimi takip web uygulaması.",
         "tags": ["C#", "ASP.NET MVC", "MSSQL", "Toastr"]},
        {"name": "ManavSepeti", "title": "Manav Sepeti",
         "desc": "Temel ve ileri seviye JavaScript konularını içeren uygulamalı proje derlemesi.",
         "tags": ["JavaScript", "HTML5", "CSS3", "Toastr"]},
        {"name": "KuantumProgramlama", "title": "Kuantum Programlama",
         "desc": "Python ve Qiskit ile kuantum hesaplama: tek/çok kübitli kapılar ve Deutsch-Jozsa, Bernstein-Vazirani, Simon, Grover, QFT, QPE, Shor algoritmaları.",
         "tags": ["Python", "Qiskit"]},
        {"name": "CocGanimetBotu", "title": "CocGanimetBotu",
         "desc": "Clash of Clans için görüntü işlemeye dayalı otonom ganimet botu: ekran tanıma, OCR ile ganimet okuma, durum makinesiyle rakip arama → saldırı → köye dönüş döngüsü. 400+ canlı saldırı, saatte ~50M altın+iksir.",
         "tags": ["Python", "OpenCV", "NumPy", "ADB", "Pydantic", "Pytest"]},
        {"name": "Otomasyon", "title": "Otomasyon — OtonomSistem",
         "desc": "Local-first ve zero-trust ilkeli, sürükle-bırak iş akışı otomasyon motoru: zamanlayıcı, webhook, şifreli kasa, yalıtılmış kod ortamı, yapay zekâ ajanları (Ollama/LLM), PDF ve görsel anlama.",
         "tags": ["TypeScript", "Node.js", "Fastify", "PostgreSQL", "Redis", "Docker", "Ollama"]},
    ],
}

# ---------------------------------------------------------------- renkler
BG = "#0d1117"
EMPTY = "#111b2a"
LEVELS = ["#0b2a4a", "#0d4f8a", "#1683d6", "#2fb4ff", "#8fe0ff"]  # koyu -> parlak
TEXT = "#c9e9ff"
DIM = "#5b7a99"
ACCENT = "#2fb4ff"
HOT = "#8fe0ff"
FONT = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"

W = 860  # tum SVG'lerin genisligi


def svg_open(h, w=W):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>
text{{font-family:{FONT};}}
.c{{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.2,1.4,.4,1) forwards;}}
.f{{opacity:0;animation:fade .6s ease-out forwards;}}
.glow{{filter:url(#glow);}}
.pulse{{animation:pulse 4s ease-in-out infinite;}}
@keyframes pop{{0%{{opacity:0;transform:scale(.2)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes fade{{from{{opacity:0;transform:translateY(4px)}}to{{opacity:1;transform:none}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.75}}}}
@media (prefers-reduced-motion:reduce){{.c,.f{{animation:none;opacity:1}}.pulse{{animation:none}}}}
</style>
<defs>
<filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
<feGaussianBlur stdDeviation="2.2" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
</defs>
"""


def panel(w, h):
    return f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{BG}" stroke="{LEVELS[0]}" stroke-width="1.2"/>'


def d(t):
    return f' style="animation-delay:{t:.2f}s"'


def cell(x, y, s, color, delay, r=1.5):
    return f'<rect class="c" x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{r}" fill="{color}"{d(delay)}/>'


def label(x, y, title, cmd, delay=0.0):
    """'■ about  git log --graph' tarzi bolum basligi."""
    return (f'<g class="f"{d(delay)}>'
            f'<rect x="{x}" y="{y-9}" width="9" height="9" rx="1.5" fill="{ACCENT}" class="glow"/>'
            f'<text x="{x+16}" y="{y}" font-size="14" font-weight="700" fill="{TEXT}">{escape(title)}</text>'
            f'<text x="{x+16+len(title)*8.6+12}" y="{y}" font-size="12" fill="{DIM}">{escape(cmd)}</text></g>')


def level(v, vmax):
    if v <= 0:
        return None
    q = math.log1p(v) / math.log1p(vmax) if vmax else 0
    return LEVELS[min(4, int(q * 4.999))]


# ---------------------------------------------------------------- 5x7 piksel font
FONT5 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    " ": ["00000"] * 7,
}
TR_MAP = str.maketrans("ÇĞİÖŞÜ", "CGIOSU")

# ---------------------------------------------------------------- veri
def http_get(url, token=None, data=None):
    req = urllib.request.Request(url, data=data)
    req.add_header("User-Agent", "kusVeysel-readme")
    if token:
        req.add_header("Authorization", f"bearer {token}")
    if data:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()



# ---------------------------------------------------------------- portre
def load_portrait(avatar_url, n=46):
    """Fotografi n x n kareye indirip 0..4 seviyeli piksel matrisine cevirir (-1 = bos)."""
    from collections import deque
    from PIL import Image, ImageFilter, ImageOps
    img = None
    for name in ("photo.png", "photo.jpg", "ben.png", "ben.jpeg", "ben.jpg"):
        if (ROOT / "assets" / name).exists():
            img = Image.open(ROOT / "assets" / name)
            break
    if img is None and avatar_url:
        try:
            img = Image.open(io.BytesIO(http_get(avatar_url)))
        except Exception as e:  # noqa
            print("avatar indirilemedi:", e)
    if img is None:
        return None
    img = ImageOps.exif_transpose(img).convert("RGBA")
    box = img.getchannel("A").getbbox()
    if box and box != (0, 0, img.width, img.height):
        img = img.crop(box)  # seffaf PNG: sadece kisiyi al
    # kareye kirp: yatayda ortala, dikeyde ustten (bas kesilmesin)
    s = min(img.size)
    left = (img.width - s) // 2
    top = 0 if img.height > img.width else (img.height - s) // 2
    img = img.crop((left, top, left + s, top + s))
    small = img.resize((n, n), Image.LANCZOS)
    al = small.getchannel("A").load()
    rgb = small.convert("RGB")
    cp = rgb.load()
    px = ImageOps.autocontrast(rgb.convert("L"), cutoff=2).filter(ImageFilter.SHARPEN).load()
    has_alpha = min(al[x, y] for x in range(n) for y in range(n)) < 250
    bgmask = [[False] * n for _ in range(n)]
    if not has_alpha:
        # seffaf degilse: kenardan baslayip arka plan rengine benzeyen bolgeyi sil
        border = [cp[x, y] for x in range(n) for y in (0, n - 1)] + \
                 [cp[x, y] for y in range(n) for x in (0, n - 1)]
        br = sorted(border, key=sum)[len(border) // 2]
        q = deque([(x, y) for x in range(n) for y in (0, n - 1)] +
                  [(x, y) for y in range(n) for x in (0, n - 1)])
        while q:
            x, y = q.popleft()
            if bgmask[y][x] or sum(abs(a - b) for a, b in zip(cp[x, y], br)) >= 70:
                continue
            bgmask[y][x] = True
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < n and 0 <= y + dy < n:
                    q.append((x + dx, y + dy))
    keep = [[not ((has_alpha and al[x, y] < 128) or bgmask[y][x]) for x in range(n)] for y in range(n)]
    # kisinin piksellerinde parlakligi sirasina gore 5 seviyeye esit dagit (yuz detaylari belirginlesir)
    vals = sorted(px[x, y] for y in range(n) for x in range(n) if keep[y][x])
    if not vals:
        return None
    cuts = [vals[min(len(vals) - 1, len(vals) * k // 5)] for k in range(1, 5)]
    def lv(v):
        return sum(v >= c for c in cuts)
    return [[lv(px[x, y]) if keep[y][x] else -1 for x in range(n)] for y in range(n)]


def demo_portrait(n=46):
    """Foto yoksa: basit bir siluet (onizleme icin)."""
    g = []
    for y in range(n):
        row = []
        for x in range(n):
            cx, cy = x - n / 2, y - n * 0.42
            head = (cx / (n * 0.24)) ** 2 + (cy / (n * 0.3)) ** 2
            body = y > n * 0.72 and abs(cx) < (y - n * 0.6) * 1.1
            if head < 1:
                row.append(max(0, min(4, int(4.6 - head * 3 + 0.6 * math.sin(x * .7 + y * .3)))))
            elif body:
                row.append(1 + (x + y) % 2)
            else:
                row.append(-1)
        g.append(row)
    return g


# ---------------------------------------------------------------- SVG: hero
def build_hero(portrait):
    h = 300
    out = [svg_open(h), panel(W, h)]
    n = len(portrait)
    s, gap = 5.0, 0.9
    px0, py0 = 32, (h - n * (s + gap)) / 2
    out.append('<g class="glow pulse">')
    for y, row in enumerate(portrait):
        for x, v in enumerate(row):
            if v >= 0:
                out.append(cell(px0 + x * (s + gap), py0 + y * (s + gap), s, LEVELS[v], 0.15 + (x + y) * 0.012, 1))
    out.append("</g>")
    word = CONFIG["hero_word"].upper().translate(TR_MAP)
    bs, bg = 10.5, 2.0
    tx0, ty0 = 340, 58
    letter_w = 5 * (bs + bg) + 12
    total = len(word) * letter_w
    if tx0 + total > W - 20:
        k = (W - 20 - tx0) / total
        bs, bg, letter_w = bs * k, bg * k, letter_w * k
    out.append('<g class="glow">')
    for li, ch in enumerate(word):
        for gy, line in enumerate(FONT5.get(ch, FONT5[" "])):
            for gx, bit in enumerate(line):
                x = tx0 + li * letter_w + gx * (bs + bg)
                y = ty0 + gy * (bs + bg)
                if bit == "1":
                    shade = LEVELS[4] if (gx + gy + li) % 5 else LEVELS[3]
                    out.append(cell(x, y, bs, shade, 0.9 + li * 0.12 + gx * 0.03 + gy * 0.02, 1.5))
                else:
                    out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bs:.1f}" height="{bs:.1f}" rx="1.5" fill="{EMPTY}" opacity=".55"/>')
    out.append("</g>")
    yb = ty0 + 7 * (bs + bg) + 36
    out.append(f'<text class="f" x="{tx0}" y="{yb}" font-size="17" font-weight="700" fill="{HOT}"{d(1.9)}>{escape(CONFIG["tagline"])}</text>')
    out.append(f'<text class="f" x="{tx0}" y="{yb+24}" font-size="11.5" fill="{DIM}"{d(2.1)}>{escape(CONFIG["sub"])}</text>')
    out.append(f'<text class="f" x="{tx0}" y="{yb+48}" font-size="12" fill="{ACCENT}"{d(2.3)}>@{CONFIG["user"]}  ·  {escape(CONFIG["full_name"])}</text>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: about (git log)
def build_about():
    lines = CONFIG["about"]
    h = 70 + len(lines) * 30
    out = [svg_open(h), panel(W, h), label(28, 36, "hakkımda", "git log --graph --oneline")]
    x0, y0 = 40, 70
    for i, text in enumerate(lines):
        y = y0 + i * 30
        t = 0.3 + i * 0.22
        if i < len(lines) - 1:
            out.append(f'<rect class="f" x="{x0+3}" y="{y+5}" width="3" height="22" fill="{LEVELS[1]}"{d(t)}/>')
        out.append(f'<rect class="c glow" x="{x0-1}" y="{y-8}" width="11" height="11" rx="2" fill="{HOT if i == 0 else LEVELS[3]}"{d(t)}/>')
        h7 = hashlib.sha1(text.encode()).hexdigest()[:7]
        head = f'<tspan fill="{ACCENT}" font-weight="700">(HEAD → main) </tspan>' if i == 0 else ""
        out.append(f'<text class="f" x="{x0+24}" y="{y+2}" font-size="13" fill="{TEXT}"{d(t+.05)}>'
                   f'<tspan fill="{DIM}">{h7}</tspan>  {head}{escape(text)}</text>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: stack
def icon_data(key):
    """Ikonu data URI olarak gom (README'deki SVG icinden dis baglanti yuklenmez)."""
    try:
        if key.startswith("@"):
            raw = (ROOT / "assets" / "icons" / f"{key[1:]}.svg").read_bytes()
        else:
            raw = http_get(f"https://skillicons.dev/icons?i={key}")
            if not raw.lstrip().startswith(b"<svg"):
                return None
        return "data:image/svg+xml;base64," + base64.b64encode(raw).decode()
    except Exception:
        return None


def build_stack():
    items = CONFIG["stack"]
    cols = 8
    rows = math.ceil(len(items) / cols)
    cw, ch = 100, 80
    h = 66 + rows * ch + 6
    out = [svg_open(h), panel(W, h), label(28, 36, "teknolojiler", f"ls ~/teknolojiler | wc -l   {len(items)}")]
    x0, y0 = 30, 58
    for i, (key, name) in enumerate(items):
        r, c = divmod(i, cols)
        x, y = x0 + c * cw, y0 + r * ch
        t = 0.3 + i * 0.05
        out.append(f'<rect class="c" x="{x+28}" y="{y}" width="44" height="44" rx="9" fill="#14263c" stroke="{LEVELS[2]}" stroke-width="1"{d(t)}/>')
        uri = icon_data(key)
        if uri:
            out.append(f'<image class="f" href="{uri}" x="{x+33}" y="{y+5}" width="34" height="34"{d(t+.1)}/>')
        else:
            out.append(f'<text class="f glow" x="{x+50}" y="{y+27}" text-anchor="middle" font-size="12" font-weight="700" fill="{HOT}"{d(t+.1)}>{escape(name[:3])}</text>')
        out.append(f'<text class="f" x="{x+50}" y="{y+62}" text-anchor="middle" font-size="10.5" fill="{DIM}"{d(t+.15)}>{escape(name)}</text>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: proje kartlari
def wrap(text, n):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def card_height(p):
    return 80 + 17 * len(wrap(p["desc"], 54)) + 20 * len(tag_rows(p["tags"]))


def tag_rows(tags, cw=420):
    rows, x, row = [], 18, []
    for tag in tags:
        w = len(tag) * 6.6 + 22
        if row and x + w > cw - 14:
            rows.append(row)
            row, x = [], 18
        row.append((x, tag))
        x += w
    if row:
        rows.append(row)
    return rows


def build_card(p, idx, h):
    cw = 420
    out = [svg_open(h, cw), panel(cw, h)]
    t = 0.2 + idx * 0.15
    out.append(f'<rect class="c glow" x="18" y="20" width="11" height="11" rx="2" fill="{ACCENT}"{d(t)}/>')
    out.append(f'<text class="f" x="38" y="30" font-size="14" font-weight="700" fill="{HOT}"{d(t)}>{escape(p["title"])}</text>')
    out.append(f'<text class="f" x="{cw-18}" y="30" text-anchor="end" font-size="10" fill="{DIM}"{d(t)}>herkese açık</text>')
    lines = wrap(p["desc"], 54)
    for i, ln in enumerate(lines):
        out.append(f'<text class="f" x="18" y="{58+i*17}" font-size="11.5" fill="{TEXT}"{d(t+.1+i*.05)}>{escape(ln)}</text>')
    ty = 58 + len(lines) * 17 + 18
    j = 0
    for r, row in enumerate(tag_rows(p["tags"])):
        for x, tag in row:
            y = ty + r * 20
            out.append(f'<g class="f"{d(t+.3+j*.05)}><rect x="{x}" y="{y-8}" width="8" height="8" rx="1.5" fill="{LEVELS[3 - j % 3]}"/>'
                       f'<text x="{x+13}" y="{y}" font-size="10.5" fill="{DIM}">{escape(tag)}</text></g>')
            j += 1
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: bolum basliklari
def build_title(title, cmd):
    h = 52
    out = [svg_open(h), label(28, 32, title, cmd), "</svg>"]
    return "".join(out)


# ---------------------------------------------------------------- main
def main():
    portrait = load_portrait(f"https://github.com/{CONFIG['user']}.png?size=256") or demo_portrait()
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "hero.svg": build_hero(portrait),
        "about.svg": build_about(),
        "stack.svg": build_stack(),
        "title-streak.svg": build_title("katkılar", "git log --since='1 yıl'"),
        "title-projects.svg": build_title("projeler", "gh repo list --pinned"),
    }
    projects = CONFIG["projects"]
    for i in range(0, len(projects), 2):  # yan yana kartlar ayni yukseklikte
        pair = projects[i:i + 2]
        h = max(card_height(p) for p in pair)
        for k, p in enumerate(pair):
            files[f"project-{i+k+1}.svg"] = build_card(p, k, h)
    for name in list(OUT.glob("*.svg")):
        if name.name not in files:
            name.unlink()  # eski/kullanilmayan SVG'leri temizle
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        print(f"{name:20} {len(svg)/1024:6.1f} KB")


if __name__ == "__main__":
    main()
