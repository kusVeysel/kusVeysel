#!/usr/bin/env python3
"""
kusVeysel profil README'si icin kareli, parlayan mavi SVG'ler uretir.

Calistirma:
  python scripts/generate.py            # GitHub API'den gercek verilerle
  python scripts/generate.py --demo     # ornek verilerle (token gerekmez)

Gercek veri icin GITHUB_TOKEN ortam degiskeni gerekir (GitHub Actions bunu
otomatik saglar). Portre icin assets/photo.png varsa o kullanilir, yoksa
GitHub profil fotografin indirilir.
"""
import base64
import datetime as dt
import hashlib
import io
import json
import math
import os
import sys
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
    "tagline": "Backend & Database Developer",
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
        ("cs", "C#"), ("dotnet", ".NET"), ("c", "C"), ("cpp", "C++"),
        ("py", "Python"), ("dart", "Dart"), ("js", "JavaScript"), ("ts", "TypeScript"),
        ("html", "HTML5"), ("css", "CSS3"), ("bootstrap", "Bootstrap"), ("react", "React"),
        ("jquery", "jQuery"), ("mysql", "MySQL"), ("postman", "Postman"), ("git", "Git"),
        ("@mvc", "ASP.NET MVC"), ("@webapi", "Web API"), ("@jwt", "JWT"), ("@mssql", "MSSQL"),
        ("@toastr", "Toastr"), ("@yolo", "YOLO"), ("@qiskit", "Qiskit"),
    ],
    "projects": [
        {"name": "ElektronikSatis", "title": "Voltix — Elektronik Satış",
         "desc": "Katmanlı mimari ve SOLID ile e-ticaret: vitrin, JWT korumalı yönetim paneli, REST API.",
         "tags": ["C#", "ASP.NET Core MVC", "Web API", "JWT", "MSSQL"]},
        {"name": "SuStokTakip", "title": "Su Stok Takip",
         "desc": "C# ASP.NET MVC ve MSSQL ile su tüketimi takip web uygulaması.",
         "tags": ["C#", "ASP.NET MVC", "MSSQL", "Toastr"]},
        {"name": "ManavSepeti", "title": "Manav Sepeti",
         "desc": "Temel ve ileri seviye JavaScript konularını içeren uygulamalı proje derlemesi.",
         "tags": ["JavaScript", "HTML5", "CSS3", "Toastr"]},
        {"name": "KuantumProgramlama", "title": "Kuantum Programlama",
         "desc": "Qiskit ile kuantum kapıları; Deutsch-Jozsa, Simon, Grover, QFT, QPE, Shor.",
         "tags": ["Python", "Qiskit"]},
        {"name": "CocGanimetBotu", "title": "CocGanimetBotu",
         "desc": "Görüntü işleme ile otonom ganimet botu: ekran tanıma, OCR, durum makinesi. 400+ saldırı.",
         "tags": ["Python", "OpenCV", "NumPy", "ADB"]},
        {"name": "Otomasyon", "title": "Otomasyon — OtonomSistem",
         "desc": "Local-first, zero-trust iş akışı motoru: webhook, şifreli kasa, LLM ajanları.",
         "tags": ["TypeScript", "Node.js", "PostgreSQL", "Redis", "Docker"]},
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


QUERY = """
query($login:String!){
  user(login:$login){
    avatarUrl(size:256)
    followers{totalCount}
    contributionsCollection{
      totalCommitContributions totalPullRequestContributions
      totalIssueContributions
      contributionCalendar{ totalContributions
        weeks{ contributionDays{ date contributionCount } } }
    }
    repositories(first:100, ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false){
      totalCount
      nodes{ stargazerCount
        languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } } }
    }
  }
}"""


def fetch_real(user):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN yok. Ornek verilerle denemek icin --demo kullan.")
    body = json.dumps({"query": QUERY, "variables": {"login": user}}).encode()
    res = json.loads(http_get("https://api.github.com/graphql", token, body))
    if "errors" in res:
        sys.exit(f"GraphQL hatasi: {res['errors']}")
    u = res["data"]["user"]
    cc = u["contributionsCollection"]
    days = [(dd["date"], dd["contributionCount"])
            for w in cc["contributionCalendar"]["weeks"] for dd in w["contributionDays"]]
    langs, stars = {}, 0
    for r in u["repositories"]["nodes"]:
        stars += r["stargazerCount"]
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {
        "avatar_url": u["avatarUrl"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "repos": u["repositories"]["totalCount"],
        "stars": stars,
        "followers": u["followers"]["totalCount"],
        "total": cc["contributionCalendar"]["totalContributions"],
        "days": days,
        "langs": langs,
    }


def fetch_demo():
    import random
    rnd = random.Random(7)
    today = dt.date.today()
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 52 * 7)
    days = []
    for i in range((today - start).days + 1):
        day = start + dt.timedelta(days=i)
        busy = 0.55 + 0.35 * math.sin(i / 23)
        c = 0 if rnd.random() > busy else rnd.choice([1, 1, 2, 3, 4, 6, 9, 12])
        days.append((day.isoformat(), c))
    return {
        "avatar_url": None, "commits": 412, "prs": 18, "issues": 9,
        "repos": 21, "stars": 14, "followers": 23,
        "total": sum(c for _, c in days), "days": days,
        "langs": {"C#": 420000, "Python": 260000, "TypeScript": 180000, "JavaScript": 120000,
                  "HTML": 60000, "CSS": 40000, "Dart": 25000},
    }


def streaks(days):
    today = dt.date.today().isoformat()
    vals = [c for dte, c in days if dte <= today]
    longest = run = 0
    for c in vals:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    cur, i = 0, len(vals) - 1
    if i >= 0 and vals[i] == 0:  # bugun henuz katki yoksa seri bozulmus sayilmaz
        i -= 1
    while i >= 0 and vals[i] > 0:
        cur += 1
        i -= 1
    return cur, longest


# ---------------------------------------------------------------- portre
def load_portrait(avatar_url, n=46):
    """Fotografi n x n kareye indirip 0..4 seviyeli piksel matrisine cevirir (-1 = bos)."""
    from collections import deque
    from PIL import Image, ImageFilter, ImageOps
    photo = ROOT / "assets" / "photo.png"
    img = None
    if photo.exists():
        img = Image.open(photo)
    elif avatar_url:
        try:
            img = Image.open(io.BytesIO(http_get(avatar_url)))
        except Exception as e:  # noqa
            print("avatar indirilemedi:", e)
    if img is None:
        return None
    img = ImageOps.exif_transpose(img).convert("RGBA")
    s = min(img.size)
    img = img.crop(((img.width - s) // 2, (img.height - s) // 2,
                    (img.width + s) // 2, (img.height + s) // 2))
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
    return [[-1 if ((has_alpha and al[x, y] < 128) or bgmask[y][x])
             else min(4, px[x, y] * 5 // 256) for x in range(n)] for y in range(n)]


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
    out = [svg_open(h), panel(W, h), label(28, 36, "about", "git log --graph --oneline")]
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
    out = [svg_open(h), panel(W, h), label(28, 36, "stack", f"ls ~/stack | wc -l   {len(items)}")]
    x0, y0 = 30, 58
    for i, (key, name) in enumerate(items):
        r, c = divmod(i, cols)
        x, y = x0 + c * cw, y0 + r * ch
        t = 0.3 + i * 0.05
        out.append(f'<rect class="c" x="{x+28}" y="{y}" width="44" height="44" rx="9" fill="{LEVELS[0]}" stroke="{LEVELS[2]}" stroke-width="1"{d(t)}/>')
        uri = icon_data(key)
        if uri:
            out.append(f'<image class="f" href="{uri}" x="{x+33}" y="{y+5}" width="34" height="34"{d(t+.1)}/>')
        else:
            out.append(f'<text class="f glow" x="{x+50}" y="{y+27}" text-anchor="middle" font-size="12" font-weight="700" fill="{HOT}"{d(t+.1)}>{escape(name[:3])}</text>')
        out.append(f'<text class="f" x="{x+50}" y="{y+62}" text-anchor="middle" font-size="10.5" fill="{DIM}"{d(t+.15)}>{escape(name)}</text>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: stats
def build_stats(data):
    h = 280
    out = [svg_open(h), panel(W, h), label(28, 36, "stats", "gh api user --jq '.stats'")]
    bars = [("commits", data["commits"]), ("PRs", data["prs"]), ("issues", data["issues"]),
            ("stars", data["stars"]), ("repos", data["repos"]), ("followers", data["followers"])]
    vmax = max(v for _, v in bars) or 1
    s, g, base, maxrows, x0 = 12, 3, 232, 10, 40
    for bi, (name, v) in enumerate(bars):
        rows = 0 if v <= 0 else max(1, round(math.log1p(v) / math.log1p(vmax) * maxrows))
        x = x0 + bi * 66
        for r in range(rows):
            shade = LEVELS[min(4, 1 + r * 4 // maxrows)]
            for c in range(3):
                out.append(cell(x + c * (s + g), base - (r + 1) * (s + g), s, shade, 0.3 + bi * .1 + r * .06, 1.5))
        out.append(f'<text class="f glow" x="{x+21}" y="{base-rows*(s+g)-10}" text-anchor="middle" font-size="13" font-weight="700" fill="{HOT}"{d(0.4+bi*.1+rows*.06)}>{v:,}</text>'.replace(",", "."))
        out.append(f'<text class="f" x="{x+21}" y="{base+20}" text-anchor="middle" font-size="11" fill="{DIM}"{d(.3)}>{name}</text>')
    # diller: 10x6 kare waffle
    langs = sorted(data["langs"].items(), key=lambda kv: -kv[1])[:6]
    tot = sum(v for _, v in langs) or 1
    pal = [LEVELS[4], LEVELS[3], "#4f8cff", LEVELS[2], "#7aa7d9", LEVELS[1]]
    counts = [round(v / tot * 60) for _, v in langs]
    while counts and sum(counts) > 60:
        counts[counts.index(max(counts))] -= 1
    while counts and sum(counts) < 60:
        counts[0] += 1
    seq = [i for i, k in enumerate(counts) for _ in range(k)]
    wx, wy, ws, wg = 470, 72, 15, 3
    out.append(f'<text class="f" x="{wx}" y="{wy-14}" font-size="12" fill="{DIM}">languages</text>')
    for k, li in enumerate(seq):
        r, c = divmod(k, 10)
        out.append(cell(wx + c * (ws + wg), wy + r * (ws + wg), ws, pal[li], 0.5 + k * 0.018, 2))
    lx = wx + 10 * (ws + wg) + 18
    for i, (name, v) in enumerate(langs):
        y = wy + 8 + i * 19
        out.append(f'<g class="f"{d(.8+i*.08)}><rect x="{lx}" y="{y-8}" width="9" height="9" rx="2" fill="{pal[i]}"/>'
                   f'<text x="{lx+16}" y="{y}" font-size="11.5" fill="{TEXT}">{escape(name)}</text>'
                   f'<text x="{lx+125}" y="{y}" font-size="11.5" fill="{DIM}" text-anchor="end">{v/tot*100:.0f}%</text></g>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: streak
AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def build_streak(data):
    days = data["days"]
    weeks = []
    for dte, c in days:
        dd = dt.date.fromisoformat(dte)
        wd = (dd.weekday() + 1) % 7  # pazar=0 (GitHub gibi)
        if wd == 0 or not weeks:
            weeks.append([None] * 7)
        weeks[-1][wd] = (dd, c)
    weeks = weeks[-53:]
    vmax = max((c for _, c in days), default=1) or 1
    s, g = 10.5, 2.6
    x0, y0 = 62, 78
    h = int(y0 + 7 * (s + g) + 40)
    cur, longest = streaks(days)
    out = [svg_open(h), panel(W, h), label(28, 36, "streak", "git log --since='1 year'")]
    lastm = None
    for wi, wk in enumerate(weeks):
        first = next((v for v in wk if v), None)
        if first and first[0].month != lastm and first[0].day <= 7:
            lastm = first[0].month
            out.append(f'<text class="f" x="{x0+wi*(s+g):.1f}" y="{y0-8}" font-size="10" fill="{DIM}">{AYLAR[lastm-1]}</text>')
        for wd, v in enumerate(wk):
            if not v:
                continue
            col = level(v[1], vmax)
            x, y = x0 + wi * (s + g), y0 + wd * (s + g)
            if col is None:
                out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="2" fill="{EMPTY}"/>')
            else:
                out.append(cell(x, y, s, col, 0.2 + wi * 0.035 + wd * 0.01, 2))
    for wd, nm in ((1, "Pzt"), (3, "Çar"), (5, "Cum")):
        out.append(f'<text x="{x0-8}" y="{y0+wd*(s+g)+s-1:.1f}" text-anchor="end" font-size="9.5" fill="{DIM}">{nm}</text>')
    out.append(f'<text class="f" x="{W-30}" y="36" text-anchor="end" font-size="12" fill="{DIM}"{d(2.2)}>'
               f'<tspan fill="{HOT}" font-weight="700">{data["total"]}</tspan> katkı  ·  '
               f'<tspan fill="{HOT}" font-weight="700">{cur}</tspan> gün seri  ·  '
               f'en uzun <tspan fill="{HOT}" font-weight="700">{longest}</tspan> gün</text>')
    ly = h - 16
    out.append(f'<text x="{W-200}" y="{ly}" font-size="10" fill="{DIM}">az</text>')
    for i, c in enumerate([EMPTY] + LEVELS):
        out.append(f'<rect x="{W-180+i*14}" y="{ly-9}" width="10" height="10" rx="2" fill="{c}"/>')
    out.append(f'<text x="{W-88}" y="{ly}" font-size="10" fill="{DIM}">çok</text>')
    out.append(f'<text x="{x0}" y="{ly}" font-size="10" fill="{DIM}">güncellendi: {dt.date.today().strftime("%d.%m.%Y")}</text>')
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


def build_card(p, idx):
    cw, h = 420, 150
    out = [svg_open(h, cw), panel(cw, h)]
    t = 0.2 + idx * 0.15
    out.append(f'<rect class="c glow" x="18" y="20" width="11" height="11" rx="2" fill="{ACCENT}"{d(t)}/>')
    out.append(f'<text class="f" x="38" y="30" font-size="14" font-weight="700" fill="{HOT}"{d(t)}>{escape(p["title"])}</text>')
    out.append(f'<text class="f" x="{cw-18}" y="30" text-anchor="end" font-size="10" fill="{DIM}"{d(t)}>public</text>')
    for i, ln in enumerate(wrap(p["desc"], 54)[:3]):
        out.append(f'<text class="f" x="18" y="{56+i*17}" font-size="11.5" fill="{TEXT}"{d(t+.1+i*.05)}>{escape(ln)}</text>')
    x = 18
    for j, tag in enumerate(p["tags"]):
        w = len(tag) * 6.6 + 22
        if x + w > cw - 14:
            break
        out.append(f'<g class="f"{d(t+.3+j*.05)}><rect x="{x}" y="{h-34}" width="8" height="8" rx="1.5" fill="{LEVELS[3 - j % 3]}"/>'
                   f'<text x="{x+13}" y="{h-26}" font-size="10.5" fill="{DIM}">{escape(tag)}</text></g>')
        x += w
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: footer
def build_footer(data):
    h = 116
    out = [svg_open(h), panel(W, h)]
    out.append(f'<text class="f" x="30" y="38" font-size="13" fill="{TEXT}"><tspan fill="{ACCENT}" font-weight="700">$</tspan> git push origin main</text>')
    out.append(f'<text class="f" x="30" y="60" font-size="11.5" fill="{DIM}"{d(.3)}>Writing objects: 100% ({data["total"]}/{data["total"]}), done.</text>')
    out.append('<g class="glow">')
    for i in range(60):
        out.append(cell(30 + i * 13.3, 74, 10, LEVELS[2 + (i % 3 == 0) + (i % 7 == 0)], 0.4 + i * 0.03, 1.5))
    out.append("</g>")
    out.append(f'<text class="f" x="30" y="104" font-size="11" fill="{DIM}"{d(2.4)}>github.com/{CONFIG["user"]}</text>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- main
def main():
    demo = "--demo" in sys.argv
    data = fetch_demo() if demo else fetch_real(CONFIG["user"])
    portrait = load_portrait(data["avatar_url"]) or demo_portrait()
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "hero.svg": build_hero(portrait),
        "about.svg": build_about(),
        "stack.svg": build_stack(),
        "stats.svg": build_stats(data),
        "streak.svg": build_streak(data),
        "footer.svg": build_footer(data),
    }
    for i, p in enumerate(CONFIG["projects"]):
        files[f"project-{i+1}.svg"] = build_card(p, i % 2)
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        print(f"{name:16} {len(svg)/1024:6.1f} KB")


if __name__ == "__main__":
    main()
