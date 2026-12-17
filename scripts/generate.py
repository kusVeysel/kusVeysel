#!/usr/bin/env python3
"""
kusVeysel profil README'si icin animasyonlu, 3D gorunumlu SVG'ler uretir.

Calistirma:
  python scripts/generate.py

Her gorsel iki temada uretilir:
  assets/px/light/*.svg  -> GitHub acik tema (varsayilan)
  assets/px/dark/*.svg   -> GitHub koyu tema (README'de <picture> ile secilir)

Renkler: ana renk mavi, yaninda mor ve altin sarisi. Arka plan siyah degil;
acik temada beyaza yakin pastel gecis, koyu temada lacivert-mor gecis.

Portre icin assets/photo.png (veya ben.jpeg) kullanilir, yoksa GitHub profil
fotografi indirilir. Katki sehri (3D) GitHub'in herkese acik katki
takviminden gelir; olmazsa GITHUB_TOKEN ile GraphQL denenir, o da olmazsa
ornek veri kullanilir.
"""
import base64
import datetime as dt
import io
import itertools
import json
import math
import os
import re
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
    "sub": "Bilgisayar Mühendisliği 2. sınıf öğrencisi",
    # git log tarzinda "hakkimda" satirlari (en yeni en ustte)
    "about": [
        "C# / .NET ve MSSQL ile web uygulamaları geliştiriyor",
        "YOLO ile bot tasarımı ve görüntü işleme üzerine çalışıyor",
        "SSB Kuantum Programlama Hackathonu'na Python & Qiskit ile katıldı",
        "ilişkisel modelleme ve SQL optimizasyonu üzerine çalışıyor",
        "temiz, sürdürülebilir ve ölçeklenebilir backend sistemleri kuruyor",
        "init: Bilgisayar Mühendisliği 2. sınıf öğrencisi, backend & veritabanı odaklı",
    ],
    # ayni aileden olanlar yan yana; her satir bir grup
    "stack": [
        [("@cs", "C#"), ("@dotnet", ".NET"), ("@mvc", "ASP.NET MVC"), ("@webapi", "Web API"), ("@jwt", "JWT"),
         ("@mssql", "MSSQL"), ("@mysql", "MySQL"), ("@postgresql", "PostgreSQL"), ("@postman", "Postman")],
        [("@c", "C"), ("@cpp", "C++"), ("@py", "Python"), ("@yolo", "YOLO"), ("@qiskit", "Qiskit"),
         ("@dart", "Dart"), ("@flutter", "Flutter"), ("@git", "Git")],
        [("@js", "JavaScript"), ("@ts", "TypeScript"), ("@react", "React"), ("@jquery", "jQuery"),
         ("@html", "HTML5"), ("@css", "CSS3"), ("@bootstrap", "Bootstrap"), ("@toastr", "Toastr")],
    ],
    "projects": [
        {"name": "ElektronikSatis", "icon": "cart", "title": "Voltix — Elektronik Satış",
         "desc": "Katmanlı mimari ve SOLID prensipleriyle geliştirilmiş e-ticaret uygulaması: mağaza vitrini, JWT ile korunan yönetim paneli ve REST API.",
         "tags": ["C#", "ASP.NET Core MVC", "Web API", "JWT", "MSSQL", "Toastr"]},
        {"name": "SuStokTakip", "icon": "drop", "title": "Su Stok Takip",
         "desc": "C# ASP.NET MVC ve MSSQL ile geliştirilmiş su tüketimi takip web uygulaması.",
         "tags": ["C#", "ASP.NET MVC", "MSSQL", "Toastr"]},
        {"name": "ManavSepeti", "icon": "apple", "title": "Manav Sepeti",
         "desc": "Temel ve ileri seviye JavaScript konularını içeren uygulamalı proje derlemesi.",
         "tags": ["JavaScript", "HTML5", "CSS3", "Toastr"]},
        {"name": "KuantumProgramlama", "icon": "atom", "title": "Kuantum Programlama",
         "desc": "Python ve Qiskit ile kuantum hesaplama: tek/çok kübitli kapılar ve Deutsch-Jozsa, Bernstein-Vazirani, Simon, Grover, QFT, QPE, Shor algoritmaları.",
         "tags": ["Python", "Qiskit"]},
        {"name": "CocGanimetBotu", "icon": "bot", "title": "CocGanimetBotu",
         "desc": "Clash of Clans için görüntü işlemeye dayalı otonom ganimet botu: ekran tanıma, OCR ile ganimet okuma, durum makinesiyle rakip arama → saldırı → köye dönüş döngüsü. 400+ canlı saldırı, saatte ~50M altın+iksir.",
         "tags": ["Python", "OpenCV", "NumPy", "ADB", "Pydantic", "Pytest"]},
        {"name": "Otomasyon", "icon": "flow", "title": "Otomasyon — OtonomSistem",
         "desc": "Local-first ve zero-trust ilkeli, sürükle-bırak iş akışı otomasyon motoru: zamanlayıcı, webhook, şifreli kasa, yalıtılmış kod ortamı, yapay zekâ ajanları (Ollama/LLM), PDF ve görsel anlama.",
         "tags": ["TypeScript", "Node.js", "Fastify", "PostgreSQL", "Redis", "Docker", "Ollama"]},
    ],
}

# ---------------------------------------------------------------- temalar
THEMES = {
    "light": {
        "bg1": "#f2f7ff", "bg2": "#eaf2ff", "bg3": "#f6faff",
        "text": "#16213e", "dim": "#5e6b8a",
        "blue": "#2f6bff", "sky": "#4aa3ff", "purple": "#4aa3ff", "gold": "#8cc8ff",
        "blue_t": "#1f4fd1", "purple_t": "#1f5fd1", "gold_t": "#2a62c9",
        "tile": "#ffffff", "empty": "#dfe6f5", "ext": "#1c3aa8",
        "face1": "#ffffff", "face2": "#e9f0ff", "side": .45, "gloss": .55, "card_side": (-.15, .5),
        "rim": .95, "wm": .07, "sweep": .6, "tipbg": "#0e1b40", "tiptx": "#ffffff",
        "blob": .26, "edge": .5, "shadow": "#1d3b9a", "shadow_op": .22,
        # portre: golge -> isik
        "levels": ["#14246b", "#1f45c4", "#2f6bff", "#6f9bff", "#b9cdff"],
        # katki sehri: bos, 1..4
        "sky0": "#dbe5f8", "bars": ["#a3c2ff", "#5e92ff", "#2f6bff", "#1238a8"],
        "plate": "#f7faff", "stroke": "#0b2a7a",
    },
    "dark": {
        "bg1": "#0e1b40", "bg2": "#0c2150", "bg3": "#10284f",
        "text": "#e8edff", "dim": "#9aa6cf",
        "blue": "#4f86ff", "sky": "#6cc0ff", "purple": "#6cc0ff", "gold": "#a8d4ff",
        "blue_t": "#8fb2ff", "purple_t": "#9fd2ff", "gold_t": "#b5dcff",
        "tile": "#1a2552", "empty": "#25305e", "ext": "#1a2c86",
        "face1": "#26346e", "face2": "#18224d", "side": .6, "gloss": .07, "card_side": (-.6, -.3),
        "rim": .35, "wm": .09, "sweep": .14, "tipbg": "#eaf2ff", "tiptx": "#0e1b40",
        "blob": .36, "edge": .55, "shadow": "#000020", "shadow_op": .45,
        "levels": ["#1c2c78", "#2f5fe0", "#4f86ff", "#8fb0ff", "#d6e2ff"],
        "sky0": "#22305f", "bars": ["#2d55c8", "#4a80ff", "#7fa9ff", "#c2d8ff"],
        "plate": "#16224f", "stroke": "#050d2e",
    },
}
T = THEMES["light"]  # main() temayi degistirir

SANS = "'Segoe UI',Inter,-apple-system,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
W = 860  # tum SVG'lerin genisligi


def acc(i=0):
    """Vurgu rengi: her yerde mavi (mor ve sari yalnizca arka planda ve ufak detaylarda)."""
    return T["blue"]


def acc_t(i=0):
    """Vurgu renginin yazi icin okunakli tonu."""
    return T["blue_t"]


def shade(hex_color, k):
    """k<0 koyulastirir, k>0 acar."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if k < 0:
        r, g, b = (int(c * (1 + k)) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * k) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


# ---------------------------------------------------------------- ortak SVG parcalari
CSS = """
text{font-family:%(sans)s;}
.m{font-family:%(mono)s;}
.c{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .5s cubic-bezier(.2,1.4,.4,1) forwards;}
.f{opacity:0;animation:fade .7s ease-out forwards;}
.dr{opacity:0;animation:drop .75s cubic-bezier(.2,1.3,.4,1) forwards;}
.r{transform-box:fill-box;transform-origin:50%% 100%%;transform:scaleY(0);animation:rise .9s cubic-bezier(.2,1.25,.4,1) forwards;}
.g{transform-box:fill-box;transform-origin:0 50%%;transform:scaleX(0);animation:grow 1.4s cubic-bezier(.3,.9,.3,1) forwards;}
.gv{transform-box:fill-box;transform-origin:50%% 0;transform:scaleY(0);animation:growv 1.6s cubic-bezier(.3,.9,.3,1) forwards;}
.bob{animation:bob 3.4s ease-in-out infinite;}
.pulse{animation:pulse 2.6s ease-in-out infinite;}
.blink{animation:blink 1.1s steps(1) infinite;}
.b1,.b2,.b3{transform-box:fill-box;transform-origin:center;}
.b1{animation:d1 14s ease-in-out infinite alternate;}
.b2{animation:d2 18s ease-in-out infinite alternate;}
.b3{animation:d3 11s ease-in-out infinite alternate;}
.sd{transform-box:fill-box;transform-origin:center;animation:sd 3.4s ease-in-out infinite;}
@keyframes pop{0%%{opacity:0;transform:scale(.2)}100%%{opacity:1;transform:scale(1)}}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@keyframes drop{0%%{opacity:0;transform:translateY(-28px)}100%%{opacity:1;transform:none}}
@keyframes rise{to{transform:scaleY(1)}}
@keyframes grow{to{transform:scaleX(1)}}
@keyframes growv{to{transform:scaleY(1)}}
@keyframes bob{0%%,100%%{transform:translateY(0)}50%%{transform:translateY(-6px)}}
@keyframes pulse{0%%,100%%{opacity:1}50%%{opacity:.5}}
@keyframes blink{0%%{opacity:1}50%%{opacity:0}}
@keyframes d1{to{transform:translate(70px,30px) scale(1.18)}}
@keyframes d2{to{transform:translate(-80px,25px) scale(.88)}}
@keyframes d3{to{transform:translate(50px,-40px) scale(1.22)}}
@keyframes sd{0%%,100%%{transform:scale(1)}50%%{transform:scale(.78);opacity:.45}}
.hov{animation:hov 9s ease-in-out infinite;}
.hsd{transform-box:fill-box;transform-origin:center;animation:hsd 9s ease-in-out infinite;}
.sweep{animation:sweep 9s ease-in-out infinite;}
.glowb{opacity:0;animation:glowb 9s ease-in-out infinite;}
.tour{opacity:0;}
@keyframes hov{0%%,34%%,100%%{transform:translateY(0)}7%%,26%%{transform:translateY(-8px)}}
@keyframes hsd{0%%,34%%,100%%{transform:scale(1)}7%%,26%%{transform:scale(.84);opacity:.45}}
@keyframes sweep{0%%,5%%{transform:translateX(0)}28%%,100%%{transform:translateX(720px)}}
@keyframes glowb{0%%,34%%,100%%{opacity:0}9%%,24%%{opacity:.6}}
@media (prefers-reduced-motion:reduce){
.c,.f,.dr,.r,.g,.gv{animation:none;opacity:1;transform:none}
.bob,.pulse,.blink,.b1,.b2,.b3,.sd,.hov,.hsd,.sweep,.glowb,.tour{animation:none}
.tour0{opacity:1}}
"""


def svg_open(h, w=W, clip=None):
    t = T
    cw_, ch_ = clip or (w, h)
    tgw = round(w * 0.7)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>{CSS % {"sans": SANS, "mono": MONO}}</style>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['bg1']}"/><stop offset=".55" stop-color="{t['bg2']}"/><stop offset="1" stop-color="{t['bg3']}"/></linearGradient>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['blue']}"/><stop offset=".6" stop-color="{t['blue']}"/><stop offset=".85" stop-color="{t['purple']}"/><stop offset="1" stop-color="{t['gold']}"/></linearGradient>
<linearGradient id="bdv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['purple']}"/><stop offset=".4" stop-color="{t['blue']}"/><stop offset="1" stop-color="{t['blue']}"/></linearGradient>
<linearGradient id="bdg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['sky']}"/><stop offset="1" stop-color="{t['blue']}"/></linearGradient>
<linearGradient id="sw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset=".5" stop-color="#ffffff" stop-opacity="{t['sweep']}"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['face1']}"/><stop offset="1" stop-color="{t['face2']}"/></linearGradient>
<linearGradient id="tg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{tgw}" y2="0" spreadMethod="repeat">
<stop offset="0" stop-color="{t['blue']}"/><stop offset=".3" stop-color="{t['sky']}"/><stop offset=".55" stop-color="{t['blue']}"/><stop offset=".8" stop-color="{t['purple']}"/><stop offset="1" stop-color="{t['blue']}"/>
<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="{tgw} 0" dur="8s" repeatCount="indefinite"/>
</linearGradient>
<radialGradient id="rb"><stop offset="0" stop-color="{t['blue']}" stop-opacity="{t['blob']}"/><stop offset="1" stop-color="{t['blue']}" stop-opacity="0"/></radialGradient>
<radialGradient id="rp"><stop offset="0" stop-color="{t['purple']}" stop-opacity="{t['blob']}"/><stop offset="1" stop-color="{t['purple']}" stop-opacity="0"/></radialGradient>
<radialGradient id="ry"><stop offset="0" stop-color="{t['gold']}" stop-opacity="{t['blob'] * .6:.2f}"/><stop offset="1" stop-color="{t['gold']}" stop-opacity="0"/></radialGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="{t['shadow']}" flood-opacity="{t['shadow_op']}"/></filter>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="clip"><rect x="1" y="1" width="{cw_ - 2}" height="{ch_ - 2}" rx="16"/></clipPath>
</defs>
"""


def panel(w, h, blobs=True):
    """Pastel gecisli, hareketli renk lekeli, gradyan kenarli kart."""
    out = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="url(#bg)"/>']
    if blobs:
        r = max(110, min(220, h * .75))
        out.append('<g clip-path="url(#clip)">'
                   f'<circle class="b1" cx="{w * .12:.0f}" cy="{h * .15:.0f}" r="{r:.0f}" fill="url(#rb)"/>'
                   f'<circle class="b2" cx="{w * .88:.0f}" cy="{h * .3:.0f}" r="{r * 1.1:.0f}" fill="url(#rp)"/>'
                   f'<circle class="b3" cx="{w * .55:.0f}" cy="{h * .95:.0f}" r="{r * .9:.0f}" fill="url(#ry)"/>'
                   '</g>')
    out.append(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="none" stroke="url(#bd)" stroke-width="1.6" stroke-opacity="{T["edge"]}"/>')
    return "".join(out)


def d(t):
    return f' style="animation-delay:{t:.2f}s"'


def iso_cube(cx, cy, r, color):
    """Izometrik kup: ust acik, sol ana renk, sag koyu."""
    k = .866 * r
    top = f"{cx:.1f},{cy - r:.1f} {cx + k:.1f},{cy - r / 2:.1f} {cx:.1f},{cy:.1f} {cx - k:.1f},{cy - r / 2:.1f}"
    left = f"{cx - k:.1f},{cy - r / 2:.1f} {cx:.1f},{cy:.1f} {cx:.1f},{cy + r:.1f} {cx - k:.1f},{cy + r / 2:.1f}"
    right = f"{cx:.1f},{cy:.1f} {cx + k:.1f},{cy - r / 2:.1f} {cx + k:.1f},{cy + r / 2:.1f} {cx:.1f},{cy + r:.1f}"
    return (f'<polygon points="{top}" fill="{shade(color, .35)}"/>'
            f'<polygon points="{left}" fill="{color}"/>'
            f'<polygon points="{right}" fill="{shade(color, -.3)}"/>')


ICONS = {
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21v-1a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v1"/>',
    "code": '<path d="M8 6 2 12l6 6M16 6l6 6-6 6M14 4l-4 16"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M8 17v-5M13 17V8M18 17v-9"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.6 11.2a1.5 1.5 0 0 0 1.5 1.2h8.7a1.5 1.5 0 0 0 1.5-1.2L21 7H6"/>',
    "drop": '<path d="M12 2.5S5 10 5 14.5a7 7 0 0 0 14 0C19 10 12 2.5 12 2.5z"/><path d="M9 15a3 3 0 0 0 3 3"/>',
    "apple": '<path d="M12 7.5c-1.6-1.3-5.2-1.6-6.6 1.4S5 17 8 20c1.2 1.2 2.5 1 4 .3 1.5.7 2.8.9 4-.3 3-3 3.6-8.1 2.6-11.1S13.6 6.2 12 7.5z"/><path d="M12 7.5c0-2 1-3.6 3-4.5"/>',
    "atom": '<circle cx="12" cy="12" r="1.6"/><ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(120 12 12)"/>',
    "bot": '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 8V4.5M2 13v3M22 13v3"/><circle cx="12" cy="3.5" r="1"/><circle cx="9" cy="14" r="1.2"/><circle cx="15" cy="14" r="1.2"/>',
    "flow": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><path d="M10 6.5h4a3 3 0 0 1 3 3V14"/>',
    "db": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
}


def icon(name, cx, cy, size, color=None, halo=True):
    """24x24 cizgi ikonu (cx, cy) merkezli cizer; arkasinda yumusak mavi hale."""
    color = color or T["blue"]
    k = size / 24
    out = []
    if halo:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{size * .78:.1f}" fill="{color}" fill-opacity=".12"/>')
    out.append(f'<g transform="translate({cx - size / 2:.1f} {cy - size / 2:.1f}) scale({k:.3f})" fill="none" stroke="{color}" '
               f'stroke-width="{2 / max(k, .6):.2f}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')
    return "".join(out)


def label(x, y, title, ic="code", delay=0.0, size=17):
    """Ikonlu, akan gradyanli bolum basligi."""
    return (f'<g class="f"{d(delay)}>'
            f'<g class="bob">{icon(ic, x + 9, y - 6, 17)}</g>'
            f'<text x="{x + 28}" y="{y}" font-size="{size}" font-weight="800" fill="url(#tg)">{escape(title)}</text></g>')


def pill(x, y, text, i, h=22, fs=11):
    w = len(text) * fs * .6 + 20
    a = acc(i)
    return (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{a}" fill-opacity=".12" stroke="{a}" stroke-opacity=".45"/>'
            f'<text class="m" x="{x + w / 2:.1f}" y="{y + h / 2 + fs * .36:.1f}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{acc_t(i)}">{escape(text)}</text>'), w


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
    req.add_header("User-Agent", "readme-generator")
    if token:
        req.add_header("Authorization", f"bearer {token}")
    if data:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def _attrs(tag):
    return dict(re.findall(r'([\w-]+)="([^"]*)"', tag))


def contrib_from_html(user):
    """GitHub'in herkese acik katki takvimi (token gerekmez)."""
    html = http_get(f"https://github.com/users/{user}/contributions").decode("utf-8", "replace")
    tips = {}
    for tag, txt in re.findall(r"<tool-tip([^>]*)>([^<]*)</tool-tip>", html):
        tips[_attrs(tag).get("for", "")] = txt
    days = []
    for tag in re.findall(r"<td[^>]*data-date[^>]*>", html):
        a = _attrs(tag)
        m = re.match(r"contribution-day-component-(\d+)-(\d+)", a.get("id", ""))
        if not m:
            continue
        n = re.match(r"(\d+) contribution", tips.get(a["id"], "").replace(",", ""))
        days.append({"date": a["data-date"], "dow": int(m.group(1)), "week": int(m.group(2)),
                     "level": int(a.get("data-level", 0)), "count": int(n.group(1)) if n else 0})
    return days


def contrib_from_graphql(user, token):
    q = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
      weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}"""
    res = json.loads(http_get("https://api.github.com/graphql", token,
                              json.dumps({"query": q, "variables": {"login": user}}).encode()))
    lv = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [{"date": x["date"], "dow": x["weekday"], "week": wi, "level": lv.get(x["contributionLevel"], 0),
             "count": x["contributionCount"]} for wi, w in enumerate(weeks) for x in w["contributionDays"]]


def contrib_demo():
    start = dt.date.today() - dt.timedelta(days=364)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)  # pazar
    days = []
    for i in range((dt.date.today() - start).days + 1):
        day = start + dt.timedelta(days=i)
        v = max(0, int(6 * math.sin(i * .09) + 4 * math.sin(i * .41) + (i * 7919 % 13) - 6))
        days.append({"date": day.isoformat(), "dow": i % 7, "week": i // 7, "count": v,
                     "level": 0 if v == 0 else min(4, 1 + v // 3)})
    return days


def fetch_contrib(user):
    try:
        days = contrib_from_html(user)
        if len(days) > 300:
            return days
    except Exception as e:  # noqa
        print("katki takvimi okunamadi:", e)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        try:
            return contrib_from_graphql(user, token)
        except Exception as e:  # noqa
            print("GraphQL hatasi:", e)
    print("UYARI: ornek katki verisi kullaniliyor")
    return contrib_demo()


AY_TAM = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUN_TAM = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def contrib_stats(days):
    days = sorted(days, key=lambda x: x["date"])
    counts = [x["count"] for x in days]
    total = sum(counts)
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    cur, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1  # bugun henuz katki yoksa seri bozulmus sayilmaz
    while i >= 0 and counts[i] > 0:
        cur += 1
        i -= 1
    best = max(days, key=lambda x: x["count"]) if days else None
    best_txt = "—"
    if best and best["count"]:
        y, m, dd = map(int, best["date"].split("-"))
        best_txt = f"{dd} {AYLAR[m - 1]}"
    return {"total": total, "current": cur, "longest": longest,
            "best": best["count"] if best else 0, "best_day": best_txt}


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


# ---------------------------------------------------------------- 4D: donen tesserakt
def tesseract(cx, cy, radius, frames=36, dur=14):
    """Hiperkupu XW ve YZ duzlemlerinde dondurup 2D'ye izdusurur (SMIL ile canlandirilir)."""
    verts = list(itertools.product((-1, 1), repeat=4))
    edges = [(i, j) for i in range(16) for j in range(i + 1, 16)
             if sum(a != b for a, b in zip(verts[i], verts[j])) == 1]
    ty, tx = math.radians(32), math.radians(-22)

    def proj(v, th):
        x, y, z, w = v
        c, s = math.cos(th), math.sin(th)
        x, w = x * c - w * s, x * s + w * c
        y, z = y * c - z * s, y * s + z * c
        k = 1.8 / (3.2 - w)
        x, y, z = x * k, y * k, z * k
        x, z = x * math.cos(ty) + z * math.sin(ty), -x * math.sin(ty) + z * math.cos(ty)
        y, z = y * math.cos(tx) - z * math.sin(tx), y * math.sin(tx) + z * math.cos(tx)
        p = 3.5 / (5 - z)
        return x * p, y * p

    # 90 derece donus hiperkupu kendine esler: son kare ilk kareyle ayni, dongu kesintisiz
    raw = [[proj(v, math.pi / 2 * f / frames) for v in verts] for f in range(frames + 1)]
    m = max(math.hypot(x, y) for fr in raw for x, y in fr)
    pts = [[(cx + x / m * radius, cy + y / m * radius) for x, y in fr] for fr in raw]
    ds = ["".join(f"M{fr[i][0]:.1f} {fr[i][1]:.1f}L{fr[j][0]:.1f} {fr[j][1]:.1f}" for i, j in edges) for fr in pts]
    out = [f'<path d="{ds[0]}" fill="none" stroke="url(#tg)" stroke-width="1.6" stroke-linecap="round" stroke-opacity=".9">'
           f'<animate attributeName="d" values="{";".join(ds)}" dur="{dur}s" repeatCount="indefinite"/></path>']
    for vi in range(16):
        xs = ";".join(f"{fr[vi][0]:.1f}" for fr in pts)
        ys = ";".join(f"{fr[vi][1]:.1f}" for fr in pts)
        out.append(f'<circle r="2.6" fill="{acc(vi)}" cx="{pts[0][vi][0]:.1f}" cy="{pts[0][vi][1]:.1f}">'
                   f'<animate attributeName="cx" values="{xs}" dur="{dur}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="cy" values="{ys}" dur="{dur}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


# ---------------------------------------------------------------- SVG: hero
def build_hero(portrait):
    h = 320
    out = [svg_open(h), panel(W, h)]
    # portre (golgeli, kare kare acilir)
    n = len(portrait)
    s, gap = 5.0, 0.9
    px0, py0 = 36, (h - n * (s + gap)) / 2
    out.append('<g filter="url(#sh)">')
    for y, row in enumerate(portrait):
        for x, v in enumerate(row):
            if v >= 0:
                out.append(f'<rect class="c" x="{px0 + x * (s + gap):.1f}" y="{py0 + y * (s + gap):.1f}" width="{s}" height="{s}" rx="1" '
                           f'fill="{T["levels"][v]}"{d(0.15 + (x + y) * 0.012)}/>')
    out.append("</g>")
    # 3D piksel harfler
    word = CONFIG["hero_word"].upper().translate(TR_MAP)
    bs, bg = 10.0, 2.0
    tx0, ty0 = 340, 44
    letter_w = 5 * (bs + bg) + 14
    total = len(word) * letter_w
    if tx0 + total > W - 60:
        k = (W - 60 - tx0) / total
        bs, bg, letter_w = bs * k, bg * k, letter_w * k
    e = bs * .45
    dots, cells = [], []
    for li, ch in enumerate(word):
        for gy, line in enumerate(FONT5.get(ch, FONT5[" "])):
            for gx, bit in enumerate(line):
                x = tx0 + li * letter_w + gx * (bs + bg)
                y = ty0 + gy * (bs + bg)
                if bit == "1":
                    cells.append((x + y, x, y, 0.7 + li * 0.11 + gx * 0.025 + gy * 0.03))
                else:
                    dots.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bs:.1f}" height="{bs:.1f}" rx="2" fill="{T["empty"]}" opacity=".5"/>')
    out.append("".join(dots))
    for _, x, y, t in sorted(cells):
        ext = (f"{x + bs:.1f},{y:.1f} {x + bs + e:.1f},{y + e:.1f} {x + bs + e:.1f},{y + bs + e:.1f} "
               f"{x + e:.1f},{y + bs + e:.1f} {x:.1f},{y + bs:.1f}")
        out.append(f'<g class="dr"{d(t)}><polygon points="{ext}" fill="{T["ext"]}"/>'
                   f'<rect x="{x:.1f}" y="{y:.1f}" width="{bs:.1f}" height="{bs:.1f}" rx="2" fill="url(#tg)"/></g>')
    # yazilar
    out.append(f'<text class="f" x="{tx0}" y="170" font-size="22" font-weight="800" fill="url(#tg)"{d(1.6)}>{escape(CONFIG["tagline"])}</text>')
    out.append(f'<text class="f" x="{tx0}" y="196" font-size="14" fill="{T["dim"]}"{d(1.8)}>{escape(CONFIG["sub"])}</text>')
    out.append(f'<text class="f m" x="{tx0}" y="232" font-size="12.5" fill="{T["blue_t"]}"{d(2.1)}>'
               f'@{CONFIG["user"]}<tspan fill="{T["dim"]}">  ·  {escape(CONFIG["full_name"])}  </tspan>'
               f'<tspan class="blink" fill="{T["blue_t"]}">▍</tspan></text>')
    # donen 4D kup
    out.append(f'<g class="f"{d(1.2)}>{tesseract(772, 258, 50)}</g>')
    # yuzen kupler
    for i, (ic, cx, cy, sz) in enumerate((("db", 820, 40, 18), ("code", 690, 292, 16), ("atom", 316, 292, 15))):
        out.append(f'<g class="f"{d(2 + i * .2)}><g class="bob" style="animation-delay:-{i * 1.1:.1f}s">{icon(ic, cx, cy, sz)}</g></g>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: about (git log)
def build_about():
    lines = CONFIG["about"]
    h = 76 + len(lines) * 32
    out = [svg_open(h), panel(W, h), label(28, 40, "hakkımda", "user")]
    x0, y0 = 42, 76
    out.append(f'<rect class="gv" x="{x0 - 1.5}" y="{y0}" width="3" height="{(len(lines) - 1) * 32}" rx="1.5" fill="url(#bdv)"{d(.3)}/>')
    for i, text in enumerate(lines):
        y = y0 + i * 32
        t = 0.4 + i * 0.2
        a = T["purple"] if i == 0 else T["blue"]
        if i == 0:
            out.append(f'<circle cx="{x0}" cy="{y}" r="7" fill="none" stroke="{a}" stroke-width="2">'
                       '<animate attributeName="r" values="7;15" dur="2s" repeatCount="indefinite"/>'
                       '<animate attributeName="stroke-opacity" values=".8;0" dur="2s" repeatCount="indefinite"/></circle>')
        out.append(f'<circle class="c" cx="{x0}" cy="{y}" r="7" fill="{a if i == 0 else T["tile"]}" stroke="{a}" stroke-width="2.5"{d(t)}/>')
        text = re.sub(r"^init:\s*", "", text)
        out.append(f'<text class="f" x="{x0 + 24}" y="{y + 5}" font-size="14" fill="{T["text"]}"{d(t + .05)}>{escape(text)}</text>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: stack
_ICONS = {}


def icon_data(key):
    """Ikonu data URI olarak gom (README'deki SVG icinden dis baglanti yuklenmez)."""
    if key in _ICONS:
        return _ICONS[key]
    uri = None
    try:
        if key.startswith("@"):
            raw = (ROOT / "assets" / "icons" / f"{key[1:]}.svg").read_bytes()
        else:
            raw = http_get(f"https://skillicons.dev/icons?i={key}")
            if not raw.lstrip().startswith(b"<svg"):
                raw = None
        if raw:
            uri = "data:image/svg+xml;base64," + base64.b64encode(raw).decode()
    except Exception:
        pass
    _ICONS[key] = uri
    return uri


def block3d(x, y, size, depth, inner):
    """Hacimli 3D blok: one bakan yuz + asagi-saga uzanan katmanli govde + parlama."""
    out = []
    for k in range(depth, 0, -1):  # arkadan one, giderek acilan katmanlar
        col = shade(T["blue"], -T["side"] + (T["side"] - .08) * (depth - k) / depth)
        out.append(f'<rect x="{x + k * .55:.1f}" y="{y + k:.1f}" width="{size}" height="{size}" rx="13" fill="{col}"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="13" fill="url(#face)" stroke="{T["blue"]}" stroke-opacity=".55" stroke-width="1.2"/>')
    out.append(f'<rect x="{x + 5}" y="{y + 4}" width="{size - 10}" height="{size * .38:.1f}" rx="9" fill="#ffffff" opacity="{T["gloss"]}"/>')
    out.append(inner)
    return "".join(out)


def build_stack():
    groups = CONFIG["stack"]
    cw, ch = 92, 106
    S, depth = 52, 9
    h = 72 + len(groups) * ch + 4
    out = [svg_open(h), panel(W, h), label(28, 40, "teknolojiler", "code")]
    y0 = 66
    cells = [(r, c, len(row), item) for r, row in enumerate(groups) for c, item in enumerate(row)]
    for i, (r, c, n, (key, name)) in enumerate(cells):
        x, y = (W - n * cw) / 2 + c * cw, y0 + r * ch
        bx = x + (cw - S) / 2 - 3
        t = 0.3 + i * 0.05
        delay = c * .35 + r * .2
        uri = icon_data(key)
        if uri:
            inner = f'<image href="{uri}" x="{bx + 9}" y="{y + 9}" width="{S - 18}" height="{S - 18}"/>'
        else:
            inner = f'<text x="{bx + S / 2}" y="{y + S / 2 + 4}" text-anchor="middle" font-size="12" font-weight="700" fill="{acc_t()}">{escape(name[:3])}</text>'
        # zemindeki golge: blok yukselince kuculur
        out.append(f'<g class="f"{d(t)}><ellipse class="sd" cx="{bx + S / 2 + 3}" cy="{y + S + depth + 7}" rx="{S * .45:.0f}" ry="4.5" '
                   f'fill="{T["shadow"]}" opacity="{T["shadow_op"] * .9:.2f}" style="animation-delay:-{delay:.2f}s"/></g>')
        out.append(f'<g class="c"{d(t)}><g class="bob" style="animation-delay:-{delay:.2f}s">{block3d(bx, y, S, depth, inner)}</g></g>')
        out.append(f'<text class="f" x="{bx + S / 2 + 2:.0f}" y="{y + S + depth + 27}" text-anchor="middle" font-size="11.5" font-weight="600" fill="{T["dim"]}"{d(t + .15)}>{escape(name)}</text>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: 3D katki sehri
GUNLER = {1: "Pzt", 3: "Çar", 5: "Cum"}


def build_skyline(days):
    st = contrib_stats(days)
    weeks = max(x["week"] for x in days) + 1
    # hafif egim: 3D hissi kalsin ama tarih eksenleri rahat okunsun
    ux, uy, vx, vy = 13.0 * 53 / max(weeks, 53), 0.7, -3.0, 12.0
    ox, oy = 96, 216
    th = 9
    h = round(oy + weeks * uy + 7.5 * vy + th + 34)
    out = [svg_open(h), panel(W, h), label(28, 40, "katkılar", "chart")]

    def P(w, dd, z=0.0):
        return ox + w * ux + dd * vx, oy + w * uy + dd * vy - z

    def poly(pts, fill, extra=""):
        return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}"{extra}/>'

    # zemin plakasi
    a0, a1, b0, b1 = -.5, weeks + .5, -.5, 7.5
    out.append(f'<g class="f"{d(.1)}>')
    out.append(poly([P(a0, b1), P(a1, b1), P(a1, b1, -th), P(a0, b1, -th)], shade(T["blue"], -.1), ' opacity=".35"'))
    out.append(poly([P(a1, b0), P(a1, b1), P(a1, b1, -th), P(a1, b0, -th)], shade(T["blue"], -.3), ' opacity=".5"'))
    out.append(poly([P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)], T["plate"], ' stroke="url(#bd)" stroke-opacity=".45"'))
    out.append("</g>")
    # gun ve ay etiketleri
    lab = [f'<g class="f"{d(.5)}>']
    for dd, name in GUNLER.items():
        x, y = P(a0, dd + .5)
        lab.append(f'<text x="{x - 8:.1f}" y="{y + 4:.1f}" text-anchor="end" font-size="10.5" fill="{T["dim"]}">{name}</text>')
    last = -9
    for x_ in sorted(days, key=lambda q: q["date"]):
        yy, mm, dday = map(int, x_["date"].split("-"))
        if dday != 1 or x_["week"] - last < 3:
            continue
        last = x_["week"]
        x, y = P(x_["week"], b1)
        txt = AYLAR[mm - 1] + (f" {yy}" if mm == 1 else "")
        lab.append(f'<text x="{x:.1f}" y="{y + th + 15:.1f}" font-size="11" font-weight="{700 if mm == 1 else 500}" '
                   f'fill="{T["text"] if mm == 1 else T["dim"]}">{txt}</text>')
    lab.append("</g>")
    cmax = max([x["count"] for x in days] + [1])
    g = .12
    for x in sorted(days, key=lambda q: (q["week"] + q["dow"], q["week"])):
        w, dd, c, lv = x["week"], x["dow"], x["count"], x["level"]
        if c > 0 and lv == 0:
            lv = 1
        A, B, C, D = P(w + g, dd + g), P(w + 1 - g, dd + g), P(w + 1 - g, dd + 1 - g), P(w + g, dd + 1 - g)
        t = 0.4 + w * 0.025 + dd * 0.04
        if lv == 0:
            out.append(f'<g class="f"{d(t)}>{poly([A, B, C, D], T["sky0"], f' stroke="{T["stroke"]}" stroke-opacity=".08" stroke-width=".6"')}</g>')
            continue
        z = 5 + 25 * math.log1p(c) / math.log1p(cmax)
        col = T["bars"][lv - 1]
        up = lambda p: (p[0], p[1] - z)  # noqa: E731
        edge = f' stroke="{T["stroke"]}" stroke-opacity=".35" stroke-width=".6" stroke-linejoin="round"'
        top = poly([up(A), up(B), up(C), up(D)], shade(col, .22), edge)
        front = poly([up(D), up(C), C, D], col, edge)
        right = poly([up(B), up(C), C, B], shade(col, -.32), edge)
        out.append(f'<g class="r"{d(t)}>{front}{right}{top}</g>')
    out.extend(lab)
    # en yogun gunleri sirayla gosteren balonlar (README'de gercek hover olmadigi icin)
    picks = sorted(sorted((x for x in days if x["count"] > 0), key=lambda q: -q["count"])[:5], key=lambda q: q["date"])
    n, slot = len(picks), 3.0
    if n:
        sp = 100 / n
        out.append(f"<style>.tour{{animation:tour {n * slot:.0f}s linear infinite}}"
                   f"@keyframes tour{{0%{{opacity:0;transform:translateY(8px)}}{sp * .1:.2f}%{{opacity:1;transform:none}}"
                   f"{sp * .85:.2f}%{{opacity:1;transform:none}}{sp * .95:.2f}%{{opacity:0}}100%{{opacity:0}}}}</style>")
    for i, x in enumerate(picks):
        w, dd, c = x["week"], x["dow"], x["count"]
        z = 5 + 25 * math.log1p(c) / math.log1p(cmax)
        A, B, C, D = P(w + g, dd + g, z), P(w + 1 - g, dd + g, z), P(w + 1 - g, dd + 1 - g, z), P(w + g, dd + 1 - g, z)
        A0, B0, C0, D0 = P(w + g, dd + g), P(w + 1 - g, dd + g), P(w + 1 - g, dd + 1 - g), P(w + g, dd + 1 - g)
        cx_ = (A[0] + C[0]) / 2
        ty_ = min(A[1], B[1])
        yy, mm, dday = map(int, x["date"].split("-"))
        when = f"{dday} {AY_TAM[mm - 1]} {yy} {GUN_TAM[dt.date(yy, mm, dday).weekday()]}"
        bw, bh = max(150, len(when) * 6.4 + 24), 44
        bx = min(max(cx_ - bw / 2, 20), W - 20 - bw)
        by = ty_ - bh - 16
        hl = f' fill="#ffffff" fill-opacity=".35" stroke="#ffffff" stroke-width="1.6" stroke-linejoin="round"'
        out.append(f'<g class="tour{" tour0" if i == 0 else ""}" style="animation-delay:{2.4 + i * slot:.1f}s">'
                   + poly([A, B, C, D], "#ffffff", hl[16:] if False else hl.replace(' fill="#ffffff"', ""))
                   + poly([D, C, C0, D0], "none", ' stroke="#ffffff" stroke-width="1.4" stroke-opacity=".8"')
                   + poly([B, C, C0, B0], "none", ' stroke="#ffffff" stroke-width="1.4" stroke-opacity=".8"')
                   + f'<g filter="url(#sh)"><rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.0f}" height="{bh}" rx="11" fill="{T["tipbg"]}"/>'
                   + f'<polygon points="{cx_ - 7:.1f},{by + bh - .5:.1f} {cx_ + 7:.1f},{by + bh - .5:.1f} {cx_:.1f},{by + bh + 8:.1f}" fill="{T["tipbg"]}"/></g>'
                   + f'<text x="{bx + 12:.1f}" y="{by + 19:.1f}" font-size="15" font-weight="800" fill="{T["tiptx"]}">{c}'
                   + f'<tspan font-size="12" font-weight="500"> katkı</tspan></text>'
                   + f'<text x="{bx + 12:.1f}" y="{by + 35:.1f}" font-size="11.5" fill="{T["tiptx"]}" fill-opacity=".8">{when}</text></g>')
    # istatistik kartlari (tek sira)
    chips = [(f"{st['total']}", "toplam katkı · son 1 yıl"),
             (f"{st['current']} gün", "güncel seri"),
             (f"{st['longest']} gün", "en uzun seri"),
             (f"{st['best']}", f"en yoğun gün · {st['best_day']}")]
    for i, (num, txt) in enumerate(chips):
        cx_, cy_ = 34 + i * 200, 62
        out.append(f'<g class="c"{d(1.2 + i * .12)}>'
                   f'<rect x="{cx_}" y="{cy_}" width="192" height="50" rx="12" fill="{T["tile"]}" fill-opacity=".72" stroke="{T["blue"]}" stroke-opacity=".4"/>'
                   f'<rect x="{cx_ + 11}" y="{cy_ + 13}" width="4" height="24" rx="2" fill="{T["purple"] if i == 0 else T["blue"]}"/>'
                   f'<text x="{cx_ + 26}" y="{cy_ + 25}" font-size="18" font-weight="800" fill="{acc_t()}">{escape(num)}</text>'
                   f'<text x="{cx_ + 26}" y="{cy_ + 41}" font-size="10.5" fill="{T["dim"]}">{escape(txt)}</text></g>')
    # lejant (sag ust)
    lx = W - 168
    out.append(f'<g class="f"{d(1.8)}><text x="{lx}" y="40" font-size="11" fill="{T["dim"]}">az</text>')
    for i, col in enumerate([T["sky0"]] + T["bars"]):
        out.append(iso_cube(lx + 30 + i * 20, 36, 7, col))
    out.append(f'<text x="{lx + 30 + 5 * 20 - 2}" y="40" font-size="11" fill="{T["dim"]}">çok</text></g>')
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


DESC_WRAP = 58
TAG_FS = 10.5


def tag_rows(tags, cw=420):
    rows, x, row = [], 20, []
    for tag in tags:
        w = len(tag) * TAG_FS * .6 + 20
        if row and x + w > cw - 20:
            rows.append(row)
            row, x = [], 20
        row.append((x, tag))
        x += w + 6
    if row:
        rows.append(row)
    return rows


def card_height(p):
    return 108 + 18 * len(wrap(p["desc"], DESC_WRAP)) + 28 * len(tag_rows(p["tags"]))


CARD_DEPTH = 10  # kartin kalinligi
LIFT = 10        # yukselme payi


def build_card(p, idx, col, h):
    """Kalin govdeli 3D kart; sirayla yukselir, kenari parlar ve uzerinden isik gecer."""
    pw = 412
    lo, hi = T["card_side"]
    ic = p.get("icon", "folder")
    out = [svg_open(LIFT + h + CARD_DEPTH + 18, 420, clip=(pw, h)), f'<g transform="translate(0 {LIFT})">']
    st = f' style="animation-delay:{1.4 + idx * 1.5:.1f}s"'
    out.append(f'<ellipse class="hsd" cx="{pw / 2 + 4:.0f}" cy="{h + CARD_DEPTH + 5}" rx="{pw * .45:.0f}" ry="7" '
               f'fill="{T["shadow"]}" opacity="{T["shadow_op"] * .9:.2f}"{st}/>')
    out.append(f'<g class="hov"{st}>')
    for k in range(CARD_DEPTH, 0, -1):  # govde katmanlari
        col_ = shade(T["blue"], lo + (hi - lo) * (CARD_DEPTH - k) / CARD_DEPTH)
        out.append(f'<rect x="{1 + k * .6:.1f}" y="{1 + k}" width="{pw - 2}" height="{h - 2}" rx="16" fill="{col_}"/>')
    out.append(panel(pw, h))
    out.append(f'<rect x="26" y="1.3" width="{pw - 52}" height="1.4" rx=".7" fill="#ffffff" opacity="{T["rim"]}"/>')
    # buyuk, egik filigran ikon
    out.append(f'<g clip-path="url(#clip)"><g transform="rotate(-14 {pw - 64} {h - 46})" opacity="{T["wm"]}">'
               f'{icon(ic, pw - 64, h - 46, 118, halo=False)}</g></g>')
    # isik suzulmesi ve parlayan kenar
    out.append(f'<g clip-path="url(#clip)"><polygon class="sweep" points="-150,0 -80,0 -150,{h} -220,{h}" fill="url(#sw)"{st}/></g>')
    out.append(f'<rect class="glowb" x="1.5" y="1.5" width="{pw - 3}" height="{h - 3}" rx="16" fill="none" stroke="{T["sky"]}" stroke-width="2.4"{st}/>')
    t = 0.2 + col * 0.15
    # 3D rozet
    bx, by, br = 40, 42, 19
    badge = [f'<circle cx="{bx}" cy="{by + k}" r="{br}" fill="{shade(T["blue"], -.5 + .07 * (5 - k))}"/>' for k in range(5, 0, -1)]
    badge.append(f'<circle cx="{bx}" cy="{by}" r="{br}" fill="url(#bdg)"/>')
    badge.append(f'<ellipse cx="{bx}" cy="{by - 9}" rx="{br * .62:.1f}" ry="{br * .3:.1f}" fill="#ffffff" opacity=".28"/>')
    badge.append(icon(ic, bx, by, 19, color="#ffffff", halo=False))
    out.append(f'<g class="c"{d(t)}>{"".join(badge)}</g>')
    out.append(f'<text class="f" x="70" y="48" font-size="16" font-weight="800" fill="{T["text"]}"{d(t)}>{escape(p["title"])}</text>')
    # 3D "repo" dugmesi
    rw, rx_, ry_ = 66, pw - 20 - 66, 30
    out.append(f'<g class="f"{d(t + .1)}><rect x="{rx_}" y="{ry_ + 3}" width="{rw}" height="24" rx="12" fill="{shade(T["blue"], -.4)}"/>'
               f'<rect x="{rx_}" y="{ry_}" width="{rw}" height="24" rx="12" fill="url(#bdg)"/>'
               f'<text class="m" x="{rx_ + rw / 2}" y="{ry_ + 16}" text-anchor="middle" font-size="11" font-weight="700" fill="#ffffff">repo ↗</text></g>')
    lines = wrap(p["desc"], DESC_WRAP)
    for i, ln in enumerate(lines):
        out.append(f'<text class="f" x="22" y="{88 + i * 18}" font-size="12.5" fill="{T["text"]}" fill-opacity=".85"{d(t + .1 + i * .05)}>{escape(ln)}</text>')
    ty = 88 + len(lines) * 18 + 10
    j = 0
    for r, row in enumerate(tag_rows(p["tags"])):
        for x, tag in row:
            pp, _ = pill(x + 2, ty + r * 28, tag, j, h=22, fs=TAG_FS)
            out.append(f'<g class="f"{d(t + .3 + j * .05)}>{pp}</g>')
            j += 1
    out.append("</g></g></svg>")
    return "".join(out)


# ---------------------------------------------------------------- SVG: bolum basligi
def build_title(title):
    h = 64
    return "".join([svg_open(h), label(30, 34, title, "folder", size=20),
                    f'<rect class="g" x="30" y="50" width="260" height="3" rx="1.5" fill="url(#bd)"{d(.3)}/>', "</svg>"])


# ---------------------------------------------------------------- main
def main():
    global T
    portrait = load_portrait(f"https://github.com/{CONFIG['user']}.png?size=256") or demo_portrait()
    days = fetch_contrib(CONFIG["user"])
    projects = CONFIG["projects"]
    for name, theme in THEMES.items():
        T = theme
        out_dir = OUT / name
        out_dir.mkdir(parents=True, exist_ok=True)
        files = {
            "hero.svg": build_hero(portrait),
            "about.svg": build_about(),
            "stack.svg": build_stack(),
            "skyline.svg": build_skyline(days),
            "title-projects.svg": build_title("projeler"),
        }
        for i in range(0, len(projects), 2):  # yan yana kartlar ayni yukseklikte
            pair = projects[i:i + 2]
            hh = max(card_height(p) for p in pair)
            for k, p in enumerate(pair):
                files[f"project-{i + k + 1}.svg"] = build_card(p, i + k, k, hh)
        for f in out_dir.glob("*.svg"):
            if f.name not in files:
                f.unlink()  # eski/kullanilmayan SVG'leri temizle
        for fname, svg in files.items():
            (out_dir / fname).write_text(svg, encoding="utf-8")
            print(f"{name}/{fname:20} {len(svg) / 1024:6.1f} KB")
    for f in OUT.glob("*.svg"):
        f.unlink()  # eski tek temali surum


if __name__ == "__main__":
    main()
