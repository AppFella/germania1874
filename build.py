#!/usr/bin/env python3
"""Baut die Germania-Website nach dist/. Nur Python-Standardbibliothek.

Aufruf:  python3 build.py
Netlify führt das bei jedem Push automatisch aus (siehe netlify.toml).
"""
import html, json, os, shutil, base64
from pathlib import Path
import content as C

ROOT = Path(__file__).parent
PUB = ROOT / "public"
DIST = ROOT / "dist"
ILL = PUB / "img" / "illustrationen"
SITE = "https://www.germania1874.de"

e = lambda s: html.escape(s, quote=True)


def ill(name):
    """Pfad einer Illustration, falls vorhanden – sonst None."""
    for ext in (".webp", ".png", ".jpg", ".jpeg"):
        if (ILL / (name + ext)).exists():
            return f"/img/illustrationen/{name}{ext}"
    return None


def foto(name, alt="", cls="", loading="lazy", extra=""):
    return f'<img src="/img/fotos/{name}.webp" alt="{e(alt)}" loading="{loading}" decoding="async"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{extra}>'


ARR = '<span class="arr" aria-hidden="true">→</span>'

ICONS = {
    "tour": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0C18.5 15.4 12 21 12 21z"/><circle cx="12" cy="10" r="2.4"/></svg>',
    "krone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"><path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 10H5z"/><path d="M5 21h14"/></svg>',
    "lieder": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M9 18V5l11-2v13"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/></svg>',
    "essen": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"><path d="M5 8h11v11a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2z"/><path d="M16 10h2a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2h-2"/><path d="M5 8c0-2.5 1.5-4 4-4 .8-1.2 2-1.8 3.5-1.5 1.8.3 3 1.8 3 3.5V8"/></svg>',
    "wordle": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="3" y="3" width="8" height="8" rx="1.5"/><rect x="13" y="3" width="8" height="8" rx="1.5"/><rect x="3" y="13" width="8" height="8" rx="1.5"/><rect x="13" y="13" width="8" height="8" rx="1.5"/></svg>',
    "buch": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"><path d="M12 6c-2-1.5-5-2-8-1.5v14c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5v-14c-3-.5-6 0-8 1.5z"/><path d="M12 6v14"/></svg>',
    "store": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"><path d="M5 8h14l-1 12H6z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>',
    "schloss": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>',
    "sonne": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" width="15" height="15"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    "mond": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" width="15" height="15"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>',
    "regler": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></svg>',
    "download": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>',
}
KRONE_SVG = '<svg class="krone" viewBox="0 0 48 30" aria-hidden="true"><path fill="currentColor" d="M2 8l10 9 12-15 12 15 10-9-4 20H6z"/><circle cx="24" cy="3" r="3" fill="currentColor"/></svg>'

def _vogel_svg():
    """Holzvogel (erzeugt mit GPT Image 2.6 als SVG), mit Stange und trennbaren Teilen."""
    import re
    src = (ROOT / "assets" / "vogel-gpt-image-2.svg").read_text(encoding="utf-8")
    inner = src[src.index("<defs"):src.rindex("</svg>")] if "<defs" in src else src[src.index(">", src.index("<svg")) + 1:src.rindex("</svg>")]
    inner = re.sub(r"<title>.*?</title>|<desc>.*?</desc>", "", inner, flags=re.S)
    # Krone sitzt fest auf dem Kopf: in die Kopf-Gruppe verschieben
    m = re.search(r'<g id="krone"[^>]*>.*?</g>', inner, flags=re.S)
    if m:
        krone = m.group(0).replace('<g id="krone"', '<g class="krone"')
        inner = inner.replace(m.group(0), "")
        k = re.search(r'<g id="kopf"[^>]*>.*?</g>', inner, flags=re.S)
        inner = inner[:k.end() - 4] + krone.replace("</g>", "</gk>") + inner[k.end() - 4:]
    hp = {"kopf": 3, "fluegel-l": 4, "fluegel-r": 4, "schwanz": 3, "rumpf": 8}
    origin = {"krone": "511px 132px", "kopf": "530px 382px", "fluegel-l": "350px 500px", "fluegel-r": "674px 500px", "schwanz": "512px 752px", "rumpf": "511px 575px"}
    inner = inner.replace("</g>", "</g></g></g>").replace("</gk>", "</g>")
    inner = re.sub(r'<g id="([a-z-]+)"', lambda m: f'<g class="teil" data-teil="{m.group(1)}" data-hp="{hp.get(m.group(1), 3)}" style="transform-origin:{origin.get(m.group(1), "center")}"><g class="wack"><g', inner)
    inner = inner.replace('id="wood-grad"', 'id="v-wood"').replace("url(#wood-grad)", "url(#v-wood)")
    for g in ("green", "white", "gold"):
        inner = inner.replace(f'id="{g}-grad"', f'id="v-{g}"').replace(f"url(#{g}-grad)", f"url(#v-{g})")
    pole = ('<defs><linearGradient id="v-stange" x1="0" x2="1"><stop offset="0" stop-color="#4a311c"/><stop offset=".45" stop-color="#8a5e38"/><stop offset="1" stop-color="#3e2914"/></linearGradient></defs>'
            '<rect x="492" y="640" width="40" height="940" rx="6" fill="url(#v-stange)"/><rect x="478" y="640" width="68" height="26" rx="6" fill="#5b3d24"/>')
    return f'<svg class="vogel-svg" viewBox="0 -20 1024 1600" role="img" aria-label="Holzvogel auf der Vogelstange"><g class="vogel-holes"></g>{pole}{inner}</svg>'



RESSORTS = [
    ("On Tour", "/reisen/", "tour", "ressort-tour"),
    ("Könige", "/koenige/", "krone", "ressort-koenige"),
    ("Lieder", "/lieder/", "lieder", "ressort-lieder"),
    ("Essen", "/essen/", "essen", "ressort-essen"),
    ("Wordle", "/wordle/", "wordle", "ressort-wordle"),
    ("Wörterbuch", "/woerterbuch/", "buch", "ressort-woerterbuch"),
]

MENU_POST1 = [("Start", "/"), ("Aktuelles", "/aktuelles/"), ("Historie", "/historie/"), ("Wie alles begann", "/historie/wie-alles-begann/"), ("Könige", "/koenige/"), ("On Tour", "/reisen/")]
MENU_POST2 = [("Lieder", "/lieder/"), ("Essen", "/essen/"), ("Wordle", "/wordle/"), ("Wörterbuch", "/woerterbuch/"), ("Kontakt", "/kontakt/"), ("Mitglieder", "/mitglieder/")]
MENU = [
    ("Der Zug", [("Start", "/"), ("Aktuelles", "/aktuelles/"), ("Historie", "/historie/"), ("Wie alles begann", "/historie/wie-alles-begann/"), ("Könige", "/koenige/")]),
    ("Ressorts", [("On Tour", "/reisen/"), ("Lieder", "/lieder/"), ("Essen", "/essen/"), ("Wordle", "/wordle/"), ("Wörterbuch", "/woerterbuch/")]),
    ("Mitmachen", [("Kontakt", "/kontakt/"), ("Werde Germane", "/kontakt/#formular"), ("Mitglieder", "/mitglieder/")]),
]


def page(path, title, body, desc="Jägerzug Germania 1874 – der letzte Jägerzug des Regiments der St. Sebastianus Schützenbruderschaft Hemmerden.", extra_js="", noindex=False):
    cur = path
    def plank(t, u, i, side, cls=""):
        r = [-2.2, 1.6, -1.2, 2.0, -1.8, 1.2][i % 6]
        return f'<a class="menu-plank {side} {cls}" style="--r:{r}deg;animation-delay:{.15 + i*.07:.2f}s" href="{u}"{" aria-current=page" if u == cur else ""}><span>{e(t)}</span></a>'
    post1 = "".join(plank(t, u, i, "links" if i % 2 else "", ) for i, (t, u) in enumerate(MENU_POST1))
    post2 = "".join(plank(t, u, i, "links" if i % 2 == 0 else "", "mitglieder" if u == "/mitglieder/" else "") for i, (t, u) in enumerate(MENU_POST2))
    scene = ill("menu-szene")
    scene_html = f'<img src="{scene}" alt="">' if scene else '<div class="lay l1"></div><div class="lay l2"></div><div class="lay l3"></div>'
    tier = ill("menu-fuchs")
    tier_html = f'<img class="menu-tier" src="{tier}" alt="">' if tier else ""
    foot_art = ill("footer-vordergrund")
    foot_art_html = f'<div class="foot-art"><img src="{foot_art}" alt="" loading="lazy"></div>' if foot_art else '<div class="lay l3" data-parallax="-0.06"></div><div class="lay l4"></div>'
    foot_tier = ill("footer-hirsch")
    foot_tier_html = f'<img class="foot-tier" src="{foot_tier}" alt="" loading="lazy">' if foot_tier else ""
    ambient = "/audio/hintergrund-klavier.mp3" if (PUB / "audio" / "hintergrund-klavier.mp3").exists() else "/audio/ambiente.mp3" if (PUB / "audio" / "ambiente.mp3").exists() else ("/audio/die-alten-germanen-chor.mp3" if (PUB / "audio" / "die-alten-germanen-chor.mp3").exists() else "/audio/die-alten-germanen.mp3")
    doc = f"""<!DOCTYPE html>
<html lang="de" data-theme="tag">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex,nofollow">' if noindex else f'<link rel="canonical" href="{SITE}{path}">'}
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/img/fotos/see-bogenschiessen.webp">
<meta name="theme-color" content="#1f5a3a">
<link rel="icon" href="/favicon.png">
<link rel="preload" href="/fonts/anton-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/germania.css?v={VERSION}">
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('germania-theme')||'tag';if(localStorage.getItem('germania-motion')==='aus'||matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.classList.add('no-motion')}}catch(e){{}}</script>
</head>
<body>
<a class="sr" href="#inhalt">Zum Inhalt springen</a>
<header class="top">
  <a class="crest" href="/" aria-label="Germania 1874 – Startseite"><img src="/img/logo.png" alt="" width="40" height="40"><span>Germania 1874</span></a>
  <div class="ctrls">
    <div class="ctrl-row">
      <div class="pill" role="group" aria-label="Tag oder Nacht">
        <button type="button" data-theme-btn="tag" aria-pressed="true">{ICONS['sonne']}<span>Tag</span></button>
        <button type="button" data-theme-btn="nacht" aria-pressed="false">{ICONS['mond']}<span>Nacht</span></button>
      </div>
      <div class="pill"><button type="button" class="menu-btn" data-menu-open aria-expanded="false" aria-controls="menu"><i></i>Menü</button></div>
    </div>
    <div class="ctrl-row small">
      <a class="round" href="/mitglieder/" aria-label="Mitgliederbereich" title="Mitgliederbereich">{ICONS['schloss']}</a>
      <div class="round" title="Ton"><button type="button" data-ton aria-pressed="false" aria-label="Ton an oder aus"><svg class="lautsprecher" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"/><g class="an"><path class="welle" d="M15.5 9.2a4 4 0 0 1 0 5.6"/><path class="welle welle2" d="M18.3 6.6a7.6 7.6 0 0 1 0 10.8"/></g><g class="aus"><path d="M15.5 9.2a4 4 0 0 1 0 5.6" opacity=".45"/><path d="M3 3l18 18" stroke="var(--paper,#f2e6c9)" stroke-width="4.5"/><path d="M3 3l18 18"/></g></svg></button></div>
      <div class="round" title="Einstellungen"><button type="button" data-set-open aria-expanded="false" aria-controls="set-panel" aria-label="Einstellungen">{ICONS['regler']}</button></div>
    </div>
    <div class="set-panel" id="set-panel">
      <h4>Einstellungen</h4>
      <label class="sw">Ton &amp; Musik <input type="checkbox" data-set="ton"></label>
      <label class="sw">Bewegung &amp; Parallax <input type="checkbox" data-set="motion" checked></label>
      <label class="sw">Nachtmodus <input type="checkbox" data-set="nacht"></label>
    </div>
  </div>
  <audio id="ambiente" src="{ambient}" preload="none" loop></audio>
</header>
<nav class="menu" id="menu" aria-label="Hauptmenü" inert>
  <div class="menu-scene" aria-hidden="true">{scene_html}</div>
  <div class="menu-head"><span></span><button class="menu-close" type="button" data-menu-close>Schließen ✕</button></div>
  <div class="posts">
    <div class="post"><span class="post-title">Der Zug</span>{post1}</div>
    <div class="post"><span class="post-title">Ressorts &amp; Mitmachen</span>{post2}</div>
  </div>
  {tier_html}
</nav>
<main id="inhalt">
{body}
</main>
<footer class="foot">
  <div class="wrap foot-links">
    <div><h4>Der Zug</h4><ul><li><a href="/aktuelles/">Aktuelles</a></li><li><a href="/historie/">Historie</a></li><li><a href="/koenige/">Könige</a></li><li><a href="/historie/wie-alles-begann/">Wie alles begann</a></li></ul></div>
    <div><h4>Ressorts</h4><ul><li><a href="/reisen/">Reisen</a></li><li><a href="/essen/">Essen</a></li><li><a href="/lieder/">Lieder</a></li><li><a href="/wordle/">Wordle</a></li><li><a href="/woerterbuch/">Wörterbuch</a></li></ul></div>
    <div><h4>Navigation</h4><ul><li><a href="/">Home</a></li><li><a href="/kontakt/">Kontakt</a></li><li><a href="/mitglieder/">Mitgliederbereich</a></li></ul></div>
  </div>
  <div class="foot-mark"><div class="lay l1" data-parallax="0.10"></div><div class="lay l2" data-parallax="0.05"></div><div class="foot-word" aria-hidden="true">Germania</div>{foot_tier_html}{foot_art_html}{faehnchen(9, "foot-faehnchen", seed=21)}</div>
  <div class="foot-base"><div class="wrap" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:1rem"><span>© {YEAR} by Germania 1874. All rights reserved.</span><span>Jägerzug Germania · St. Sebastianus Schützenbruderschaft Hemmerden</span></div></div>
</footer>
<script src="/js/germania.js?v={VERSION}" defer></script>
{extra_js}
</body>
</html>"""
    out = DIST / path.strip("/") / "index.html" if path != "/" else DIST / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")


def blocks_html(blocks):
    out = []
    for b in blocks:
        if b[0] == "p":
            out.append(f"<p>{e(b[1])}</p>")
        elif b[0] == "h2":
            out.append(f'<h2 class="rv">{e(b[1])}</h2>')
        elif b[0] == "img":
            cap = f'<figcaption class="cap">{e(b[2])}</figcaption>' if b[2] else ""
            out.append(f'<figure class="rv">{foto(b[1], b[2])}{cap}</figure>')
    return "\n".join(out)


def page_hero(eyebrow, title, lead="", extra="", farbe=None):
    farbe = farbe or ("rot-weiss", "blau-weiss", "gruen-weiss")[len(eyebrow) % 3]
    return f"""<section class="page-hero mit-wimpel">{wimpel(farbe, "page-wimpel", sag=36, parallax="0.15", n=30, seed=len(eyebrow))}<div class="wrap grid">
  <div><p class="eyebrow rv">{e(eyebrow)}</p><h1 class="d1 rv dl1">{title}</h1></div>
  <div class="rv dl2">{f'<p class="lead">{e(lead)}</p>' if lead else ''}{extra}</div>
</div></section>"""


# ---------------------------------------------------------------- Wimpelketten & Fähnchen
# Immer mit Weiß: Rot-Weiß, Blau-Weiß, Grün-Weiß
WIMPEL_FARBEN = {
    "rot-weiss": ("#c8452b", "#f4efe2"),
    "blau-weiss": ("#2f5d8a", "#f4efe2"),
    "gruen-weiss": ("#1f5a3a", "#f4efe2"),
}


def wimpel(farbe="rot-weiss", cls="", sag=46, parallax=None, n=30, seed=1):
    """Wimpelkette als SVG: durchhängende Schnur mit dreieckigen Wimpeln."""
    import math, random
    rnd = random.Random(seed)
    W, H = 1200, sag + 70
    cols = WIMPEL_FARBEN.get(farbe, WIMPEL_FARBEN["rot-weiss"])
    y0 = 8
    pts = lambda t: ((1 - t) ** 2 * 0 + 2 * (1 - t) * t * 600 + t * t * W, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * (y0 + sag * 2) + t * t * y0)
    flags = []
    for i in range(n):
        t = (i + .5) / n
        x, y = pts(t)
        x2, y2 = pts(min(1, t + .001))
        ang = math.degrees(math.atan2(y2 - y, x2 - x))
        c = cols[i % len(cols)]
        w, h = 30, 40 + rnd.uniform(-3, 3)
        delay = rnd.uniform(0, 2.5)
        flags.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})"><path class="wp" style="animation-delay:-{delay:.2f}s" d="M{-w/2:.1f} 0 L{w/2:.1f} 0 L0 {h:.1f}Z" fill="{c}" stroke="rgba(0,0,0,.18)" stroke-width="1"/></g>')
    schnur = f'<path d="M0 {y0} Q600 {y0 + sag * 2} {W} {y0}" fill="none" stroke="#6b4f36" stroke-width="2.4"/>'
    par = f' data-parallax="{parallax}"' if parallax is not None else ""
    return f'<div class="wimpel {cls}"{par} aria-hidden="true"><svg viewBox="0 0 {W} {H}" preserveAspectRatio="none">{schnur}{"".join(flags)}</svg></div>'


def faehnchen(n=1, cls="", seed=3):
    """Kleine grün-weiße Germania-Fähnchen am Stab."""
    import random
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        d = rnd.uniform(0, 1.6)
        rot = rnd.uniform(-12, 12)
        out.append(f'<svg class="faehnchen" style="--r:{rot:.1f}deg;animation-delay:-{d:.2f}s" viewBox="0 0 60 120" aria-hidden="true"><rect x="6" y="6" width="3.5" height="112" rx="1.5" fill="#8a5e38"/><g class="fahn" style="animation-delay:-{d:.2f}s"><path d="M9 8 C 24 4, 38 12, 56 8 L 56 24 C 38 28, 24 20, 9 24Z" fill="#1f5a3a"/><path d="M9 24 C 24 20, 38 28, 56 24 L 56 40 C 38 44, 24 36, 9 40Z" fill="#f7f3e8" stroke="rgba(0,0,0,.12)" stroke-width=".8"/></g><circle cx="7.8" cy="6" r="3.2" fill="#d4a535"/></svg>')
    return f'<div class="faehnchen-gruppe {cls}" aria-hidden="true">{"".join(out)}</div>'


def koenige_banner():
    p = ill("koenige-banner")
    if p:
        return f'<div class="wrap banner rv"><img src="{p}" alt="" loading="eager"></div>'
    import math
    plates = ""
    for i in range(15):
        a = math.radians(200 + i * (140 / 14))
        x, y = 600 + 300 * math.cos(a) * -1, 40 + 210 * math.sin(a) * -1
        r = 26 if i % 2 else 20
        plates += f'<g><circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="url(#silber)" stroke="#7e7a70" stroke-width="2"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r-8}" fill="none" stroke="#b9b4a6" stroke-width="1.5"/></g>'
    svg = f"""<svg viewBox="0 0 1200 380" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<defs><radialGradient id="silber" cx=".35" cy=".3"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#d9d6cc"/><stop offset="1" stop-color="#9c978a"/></radialGradient>
<pattern id="kronen" width="80" height="80" patternUnits="userSpaceOnUse"><path d="M20 52l6 5 8-11 8 11 6-5-3 13H23z" fill="rgba(242,230,201,.06)"/></pattern></defs>
<rect width="1200" height="380" fill="#1f5a3a"/><rect width="1200" height="380" fill="url(#kronen)"/>
<path d="M300 40 Q600 330 900 40" fill="none" stroke="#b9b4a6" stroke-width="4" stroke-dasharray="2 8" stroke-linecap="round"/>
{plates}
<g transform="translate(600 300)"><circle r="54" fill="url(#silber)" stroke="#7e7a70" stroke-width="3"/><path d="M-26 8l10 8 16-22 16 22 10-8-6 22h-40z" fill="#d4a535" stroke="#7a5a12" stroke-width="2"/><circle r="40" fill="none" stroke="#b9b4a6" stroke-width="2"/></g>
<g transform="translate(600 92) scale(.78)" fill="#d4a535" stroke="#7a5a12" stroke-width="3" stroke-linejoin="round"><path d="M-90 40 L-100 -40 L-50 0 L0 -70 L50 0 L100 -40 L90 40Z"/><rect x="-92" y="40" width="184" height="22" rx="4"/><circle cy="-74" r="9" fill="#c8452b"/><circle cx="-100" cy="-44" r="7" fill="#c8452b"/><circle cx="100" cy="-44" r="7" fill="#c8452b"/></g>
</svg>"""
    return f'<div class="wrap banner koenig-banner rv">{svg}{wimpel("rot-weiss", "im-banner", sag=30, n=26, seed=5)}</div>'


# ====================================================================== Seiten

def build_home():
    a_see, a_bes, a_onl = C.ARTIKEL
    hero_tag = ill("hero") or None
    hero_nacht = ill("hero-nacht")
    # Hero-Slides: 1) Illustration bzw. Foto „See“, 2) Besinnungstour
    slides = [
        {"img": hero_tag, "foto": "germania-1910-1912", "eyebrow": "Jägerzug Germania · Hemmerden", "title": "Der letzte<br>Jägerzug<span class=dot>.</span>",
         "meta": "<b>Seit 1874</b> · St. Sebastianus Schützenbruderschaft Hemmerden", "cta": ("Werde Germane", "/kontakt/#formular")},
        {"img": None, "foto": "see-bogenschiessen", "eyebrow": a_see["eyebrow"], "title": e(a_see["titel"]),
         "meta": f"<b>Zugausflug</b> · Werdum, Ostfriesland", "cta": ("Weiterlesen", "/aktuelles/germanen-an-der-see/")},
        {"img": None, "foto": "besinnung-napoleon-statue", "eyebrow": a_bes["eyebrow"], "title": "Auf den Spuren Napoleons",
         "meta": "<b>Besinnungstour</b> · Köln", "cta": ("Weiterlesen", "/aktuelles/besinnungstour-2025/")},
    ]
    arts, cards = [], []
    for i, s in enumerate(slides):
        src = s["img"] or f"/img/fotos/{s['foto']}.webp"
        night = f'<img class="nacht" src="{hero_nacht}" alt="">' if (i == 0 and s["img"] and hero_nacht) else ""
        cls = "hero-art" + ("" if night else " no-night")
        arts.append(f'<div class="{cls}" data-slide="{i}" style="opacity:{1 if i == 0 else 0};transition:opacity 1.2s"><img class="tag" src="{src}" alt="" {"fetchpriority=high" if i == 0 else "loading=lazy"}>{night}</div>')
        cards.append(f'''<div class="hero-slide{' on' if i == 0 else ''}"><p class="eyebrow">{e(s['eyebrow'])}</p><h1 class="d2">{s['title']}</h1><p class="meta">{s['meta']}</p><a class="btn" href="{s['cta'][1]}">{e(s['cta'][0])} {ARR}</a></div>''')
    dots = "".join(f'<button type="button" aria-label="Folie {i+1}" aria-current="{"true" if i == 0 else "false"}"></button>' for i in range(len(slides)))

    ressorts = ""
    for name, url, icon, illname in RESSORTS:
        p = ill(illname)
        ico = f'<div class="ico"><img src="{p}" alt="" loading="lazy"></div>' if p else f'<div class="ico fallback">{ICONS[icon]}</div>'
        ressorts += f'<a class="ressort rv" href="{url}">{ico}<span>{e(name)}</span></a>'
    store_ill = ill("ressort-store")
    store_ico = f'<div class="ico"><img src="{store_ill}" alt="" loading="lazy"></div>' if store_ill else f'<div class="ico fallback">{ICONS["store"]}</div>'
    # Store war auf der alten Seite als „geschlossen“ markiert.

    irr = "".join(f'<figure class="irr rv dl{i%3}"><div class="ph">{foto(img, t)}</div><figcaption>{e(t)}</figcaption></figure>' for i, (t, img) in enumerate(C.IRRITIERT))
    quotes = "".join(f'<figure class="quote rv dl{i}"><blockquote>{e(q)}</blockquote><figcaption>{e(n)}, {e(g)}</figcaption></figure>' for i, (q, n, g) in enumerate(C.ZITATE))
    fahne = ill("fahne")
    komm_img = f'<img src="{fahne}" alt="" loading="lazy">' if fahne else foto("germania-1890", "Germania ca. 1890")

    stories = ""
    for a, img in ((a_see, "see-wanderung"), (a_bes, "besinnung-1692")):
        stories += f'''<article class="story">
  <a class="story-img photo tape rv" href="/aktuelles/{a['slug']}/">{foto(img, a['titel'])}</a>
  <div class="rv dl1"><p class="eyebrow">{e(a['eyebrow'])}</p><h3 class="d2">{e(a.get('kurztitel', a['titel']))}</h3><p>{e(a['teaser'])}</p><a class="link" href="/aktuelles/{a['slug']}/">Weiterlesen {ARR}</a></div>
</article>'''

    swallow = '<span class="schwalbe"><svg viewBox="0 0 34 20"><path d="M17 12 C 12 4, 5 2, 0 4 C 6 5, 11 8, 14 13 L 17 20 L 20 13 C 23 8, 28 5, 34 4 C 29 2, 22 4, 17 12Z" fill="currentColor"/></svg></span>'
    import random as _r
    rr = _r.Random(3)
    gluehen = "".join(f'<i style="left:{rr.uniform(5,95):.0f}%;top:{rr.uniform(30,85):.0f}%;animation-delay:-{rr.uniform(0,6):.1f}s;animation-duration:{rr.uniform(4,8):.1f}s"></i>' for _ in range(16))
    vs = ill("vogelstange")
    STANGE_BG = f'<img src="{vs}" alt="" style="width:100%;height:100%;object-fit:cover">' if vs else '<div class="lay l1"></div><div class="lay l2"></div><div class="lay l3"></div>'
    front = ill("hero-vordergrund")
    front_html = f'<div class="hero-front ill" data-parallax="-0.06"><img src="{front}" alt=""></div>' if front else '<div class="hero-front" data-parallax="-0.06"></div>'
    body = f"""
<section class="hero">
  <div class="hero-layers"><div class="hero-par" data-parallax="0.22" style="position:absolute;inset:0">{''.join(arts)}</div><div class="schwalben" aria-hidden="true">{swallow*3}</div><div class="gluehwuermchen" aria-hidden="true">{gluehen}</div></div>
  {front_html}
  {wimpel("gruen-weiss", "hero-wimpel", sag=40, parallax="0.12", n=32, seed=2)}
  <div class="hero-card">{''.join(cards)}</div>
  <div class="hero-dots">{dots}</div>
</section>

<section class="sec">
  <div class="wrap split r">
    <div>
      <p class="eyebrow rv">Jägerzug Germania · seit 1874</p>
      <div style="position:relative"><h2 class="d1 rv">Komm<br>rein<span class="dot">.</span></h2>{faehnchen(3, "bei-titel", seed=7)}</div>
      <div class="glance rv dl1">
        <p class="eyebrow">Auf einen Blick</p>
        <dl>
          <dt>Zuhause</dt><dd>Hemmerden, Stadt Grevenbroich</dd>
          <dt>Regiment</dt><dd>St. Sebastianus Schützenbruderschaft</dd>
          <dt>Fahne</dt><dd>1874, beschriftet von Reiner Welter – 30 Taler</dd>
          <dt>Wachlokal</dt><dd>Wittgesgasse</dd>
          <dt>Pils : Alt</dt><dd>4 : 1</dd>
        </dl>
      </div>
    </div>
    <div>
      <p class="lead rv">In Bruderschafts-Protokollbüchern wird die Germania bereits 1849 erwähnt. Der einheimische Reiner Welter beschriftete 1874 die Fahne mit der Inschrift „Schützengesellschaft Germania“. Auf diesen historischen Tag beruft sich der Jägerzug Germania bei seinem heutigen Fest.</p>
      <a class="link rv" href="/historie/wie-alles-begann/">Wie alles begann {ARR}</a>
      <div class="photo tilt-r rv dl2" style="margin-top:3rem">{komm_img}<p class="cap">Germania um 1890 · Photographische Anstalt M. Gladbach</p></div>
    </div>
  </div>
</section>

<section class="sec mit-wimpel" id="vogelschuss">
  {wimpel("rot-weiss", "", sag=40, parallax="0.08", n=30, seed=6)}
  <div class="wrap vogelschuss">
    <div>
      <p class="eyebrow rv">Mitmachen</p>
      <h2 class="d2 rv">Hol den<br>Vogel runter<span class="dot">!</span></h2>
      <p class="rv">Wer den Vogel von der Stange holt, macht die Germania zum Königszug. Zuletzt geschafft hat das Rolf Peters – 2013, mit einem gezielten Schuss. Jetzt bist du dran: Ziel auf den Vogel und schieß ihn Stück für Stück von der Stange. Kopf, Flügel und Schwanz halten ein paar Treffer aus, manchmal splittert vorher schon etwas ab – wer den Rumpf holt, ist König.</p>
      <div class="zaehler rv"><div><b data-schuesse>0</b><span>Schuss</span></div><div><b data-teile>5</b><span>Teile übrig</span></div><div><b data-rekord>–</b><span>Dein Rekord</span></div></div>
      <div class="schuss-ui rv"><button class="btn" type="button" data-schuss>Schießen {ARR}</button><button class="btn ghost" type="button" data-neu>Neuer Vogel</button></div>
    </div>
    <div class="stange rv dl1" data-stange>
      <div class="stange-bg" aria-hidden="true">{STANGE_BG}</div>
      {_vogel_svg()}
      {faehnchen(4, "am-boden links", seed=11)}{faehnchen(4, "am-boden rechts", seed=12)}
      <div class="koenig-meldung" role="status"><svg viewBox="0 0 48 30" aria-hidden="true"><path fill="currentColor" d="M2 8l10 9 12-15 12 15 10-9-4 20H6z"/></svg><p class="eyebrow" style="margin:0 0 .4rem">Der Vogel ist gefallen</p><h3 class="d3" style="margin-bottom:.6rem">Du bist König<span class="dot">!</span></h3><p class="small" data-meldung></p><button class="btn" type="button" data-neu style="margin-top:.6rem">Nochmal</button></div>
    </div>
  </div>
</section>

<section class="sec tight">
  <div class="wrap">
    <div class="split"><div><p class="eyebrow rv">Aktuelles</p><h2 class="d2 rv">Unterwegs mit<br>der Germania</h2></div><p class="rv dl1" style="align-self:end">Zugausflug, Besinnungstour, Ankerfest – was die Germania zuletzt erlebt hat.</p></div>
    <div class="stories" style="margin-top:clamp(40px,6vw,80px)">{stories}</div>
    <p style="margin-top:3rem" class="rv"><a class="btn ghost" href="/aktuelles/">Alle Beiträge {ARR}</a></p>
  </div>
</section>

<section class="sec mit-wimpel">
  {wimpel("blau-weiss", "", sag=34, parallax="0.06", n=34, seed=4)}
  <div class="wrap">
    <div class="split"><div><p class="eyebrow rv">Ressorts</p><h2 class="d2 rv">Wähl deinen<br>eigenen Weg</h2></div><p class="rv dl1" style="align-self:end">Reisen, Könige, Lieder und Leberkäse. Dazu ein Wörterbuch für alles, was man in Hemmerden so sagt – und ein Wordle für die Wartezeit am Wachlokal.</p></div>
    <div class="ressorts">{ressorts}</div>
  </div>
</section>

<section class="sec tight">
  <div class="wrap tiles">
    <a class="tile rv" href="/woerterbuch/">{foto('ortsschild-hemmerden', 'Ortsschild Hemmerden')}<div class="in"><p class="eyebrow">Das Wörterbuch</p><h3>So kallt Hemmerden</h3></div></a>
    <a class="tile tall rv dl1" href="/kontakt/#formular">{foto('werde-germane-uwe', '')}<div class="in"><p class="eyebrow">Jetzt bewerben</p><h3>Werde Germane</h3></div></a>
    <a class="tile rv dl2" href="/historie/wie-alles-begann/">{foto('germania-1910-1912', 'Germania im Jahr 1910–1912')}<div class="in"><p class="eyebrow">Wie alles begann</p><h3>Die Germania vor dem zweiten Weltkrieg</h3></div></a>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="split"><div><p class="eyebrow rv">Unter uns</p><h2 class="d2 rv">Das irritiert<br>uns<span class="dot">.</span></h2></div></div>
    <div class="irritiert">{irr}</div>
  </div>
</section>

<section class="band sec">
  <div class="wrap" style="position:relative">
    <p class="eyebrow rv">Jahrgang 1874</p>
    <h2 class="d2 rv">Gute Gesellschaft</h2>
    <div class="quotes">{quotes}</div>
  </div>
</section>
"""
    page("/", "Germania 1874 · Jägerzug Hemmerden", body)


def build_aktuelles():
    items = ""
    for i, a in enumerate(C.ARTIKEL):
        img = a.get("kartenbild", a["bild"])
        items += f'''<article class="story">
  <a class="story-img photo {'tilt-l' if i % 2 else 'tilt-r'} rv" href="/aktuelles/{a['slug']}/">{foto(img, a['titel'])}</a>
  <div class="rv dl1"><p class="eyebrow">{e(a['eyebrow'])}{(' · ' + e(a['datum'])) if a.get('datum') else ''}</p><h2 class="d2">{e(a.get('listentitel', a['titel']))}</h2><p>{e(a['teaser'])}</p><a class="link" href="/aktuelles/{a['slug']}/">Mehr lesen {ARR}</a></div>
</article>'''
    body = page_hero("Aktuelles", "Neues vom<br>Zug<span class=dot>.</span>", "Rückblicke, Ausflüge und Neuigkeiten aus dem letzten Jägerzug des Regiments.") + \
        f'<div class="wrap banner rv">{foto("stock-zeitung", "Mann liest Zeitung")}</div><section class="sec"><div class="wrap newslist stories">{items}</div></section>'
    page("/aktuelles/", "Aktuelles · Germania 1874", body)

    for idx, a in enumerate(C.ARTIKEL):
        by = []
        if a.get("autor"): by.append(e(a["autor"]))
        if a.get("datum"): by.append(e(a["datum"]))
        if a.get("lesezeit"): by.append(e(a["lesezeit"]))
        nxt = C.ARTIKEL[(idx + 1) % len(C.ARTIKEL)]
        body = f"""<section class="page-hero"><div class="wrap prose">
  <p class="eyebrow rv">{e(a['eyebrow'])}</p><h1 class="d1 rv">{e(a['titel'])}</h1>
  <div class="byline rv">{''.join(f'<span>{b}</span>' for b in by)}</div>
</div></section>
<div class="wrap banner rv">{foto(a['bild'], a['titel'], loading='eager')}</div>
<section class="sec tight"><div class="wrap"><div class="prose">{blocks_html(a['blocks'])}
<div class="article-nav"><a class="btn ghost" href="/aktuelles/">← Alle Beiträge</a><a class="link" style="justify-self:end;align-self:center" href="/aktuelles/{nxt['slug']}/">{e(nxt.get('listentitel', nxt['titel']))} {ARR}</a></div>
</div></div></section>"""
        page(f"/aktuelles/{a['slug']}/", f"{a['titel']} · Germania 1874", body, desc=a["teaser"][:180])


def build_historie():
    years = []
    items = ""
    for i, (y, t, ps, img) in enumerate(C.HISTORIE):
        anchor = f"j{y}" if y not in years else ""
        if anchor: years.append(y)
        items += f'''<article class="zeit-item"{f' id="{anchor}"' if anchor else ''}>
  <div class="zeit-year rv"><span>{y}</span></div>
  <div class="zeit-text rv dl1"><h3>{e(t)}</h3>{''.join(f'<p>{e(p)}</p>' for p in ps)}</div>
  <div class="zeit-img rv dl2">{foto(img, t)}</div>
</article>'''
    nav = "".join(f'<a href="#j{y}">{y}</a>' for y in years)
    wab = C.WIE_ALLES_BEGANN
    body = page_hero("Historie", "Über 150<br>Jahre Germania<span class=dot>.</span>", "Von der Fahne für 30 Taler bis zum letzten Germanen-König: die wichtigsten Stationen des Jägerzugs, vom Kosenamen-Komitee bis zur doppelten 70.",
                     f'<p style="margin-top:1.6rem"><a class="btn" href="/historie/wie-alles-begann/">Wie alles begann {ARR}</a></p>') + \
        f'<section class="sec tight"><div class="wrap"><nav class="jahr-nav" aria-label="Jahre">{nav}</nav><div class="zeit">{items}</div></div></section>'
    page("/historie/", "Historie · Germania 1874", body)

    body = f"""<section class="page-hero"><div class="wrap prose">
  <p class="eyebrow rv">{e(wab['eyebrow'])}</p><h1 class="d1 rv">{e(wab['titel'])}</h1>
  <div class="byline rv"><span>1849 – 1939</span><span>Jägerzug Germania</span></div>
</div></section>
<div class="wrap banner rv">{foto('stock-koelner-dom', '', loading='eager') if False else foto('germania-1910-1912', 'Germania im Jahr 1910–1912', loading='eager')}</div>
<section class="sec tight"><div class="wrap"><div class="prose">{blocks_html(wab['blocks'])}
<div class="article-nav"><a class="btn ghost" href="/historie/">← Zur Zeitleiste</a><a class="link" style="justify-self:end;align-self:center" href="/koenige/">Unsere Könige {ARR}</a></div>
</div></div></section>"""
    page("/historie/wie-alles-begann/", "Wie alles begann · Germania 1874", body)


def build_koenige():
    out = ""
    for era, ks in C.KOENIGE:
        cards = "".join(f'<figure class="koenig rv dl{i%4}"><div class="bogen">{foto(img, name)}</div><figcaption><b>{e(name)}</b><span>{y}</span></figcaption></figure>' for i, (name, y, img) in enumerate(ks))
        out += f'<section class="aera"><div class="aera-head rv"><h2 class="d3">{e(era)}</h2><span class="small">{len(ks)} Regimentskönige</span></div><div class="koenige">{cards}</div></section>'
    body = page_hero("Unsere Könige", "Königs-<br>silber<span class=dot>.</span>", "Wer den Vogel von der Stange holt, macht die Germania zum Königszug. Diese Germanen haben es geschafft.") + \
        koenige_banner() + f'<section class="sec tight"><div class="wrap">{out}</div></section>'
    page("/koenige/", "Könige · Germania 1874", body)


def build_reisen():
    pins = json.loads((PUB / "data" / "reiseziele.json").read_text(encoding="utf-8"))
    flag = lambda home: ('<svg class="flag" viewBox="0 0 34 42" aria-hidden="true"><path d="M17 41C17 41 3 26 3 16a14 14 0 0 1 28 0c0 10-14 25-14 25z" fill="%s" stroke="#13291d" stroke-width="1.6"/><circle cx="17" cy="16" r="6" fill="#f2e6c9"/>%s</svg>'
                         % ("#c8452b" if home else "#1f5a3a", '<path d="M13.5 18l1.6-4.4 1.9 2.6 1.9-2.6 1.6 4.4z" fill="#c8452b"/>' if home else '<circle cx="17" cy="16" r="2.4" fill="#1f5a3a"/>'))
    pin_html = "".join(f'<button type="button" class="pin{" home" if p.get("home") else ""}" style="left:{p["x"]}%;top:{p["y"]}%" data-x="{p["x"]}" data-y="{p["y"]}" aria-label="{e(p["title"])}">{flag(p.get("home"))}<span class="lbl">{e(p["title"])}</span></button>' for p in pins)
    opts = "".join(f'<option value="{i}">{e(p["title"])}</option>' for i, p in enumerate(pins))
    ziele = "".join(f'<li><span><button type="button" data-ziel="{i}">{e(p["title"])}</button><small>{e(p["address"])}</small></span></li>' for i, p in enumerate(pins) if not p.get("home"))
    svg = (PUB / "img" / "karte.svg").read_text(encoding="utf-8")
    karte_ill = ill("karte")
    bg = f'<img src="{karte_ill}" alt="">' if karte_ill else f'<div class="karte-bg">{svg}</div>'
    body = page_hero("On Tour", "Germania<br>auf Reisen<span class=dot>.</span>", C.REISEN_INTRO) + f"""
<section class="sec tight" style="padding-top:0"><div class="wrap split r">
  <div><h2 class="d2 rv">Über 20 Ziele<br>in 150 Jahren</h2><hr class="rule rv"><p class="rv">{e(C.REISEN_TEXT)}</p></div>
  <div class="photo tilt-r tape rv dl1" style="margin-top:1rem">{foto('reisen-fahrrad', 'Germania auf dem Fahrrad')}</div>
</div></section>
<section aria-label="Karte der Reiseziele">
  <div class="karte">
    <div class="karte-stage">{bg}{pin_html}</div>
    <div class="karte-hint">Ziehen zum Erkunden · Auf einen Ort tippen</div>
    <div class="karte-ui">
      <button type="button" data-zoom="out" aria-label="Herauszoomen">−</button>
      <button type="button" data-zoom="in" aria-label="Hineinzoomen">+</button>
      <button type="button" data-zoom="reset" aria-label="Zurück nach Hemmerden">⌂</button>
      <select aria-label="Ort wählen">{opts}</select>
    </div>
  </div>
</section>
<section class="sec tight"><div class="wrap">
  <p class="eyebrow rv">Die Ziele</p><h2 class="d2 rv">Wo wir<br>schon waren</h2>
  <ul class="ziele rv">{ziele}</ul>
</div></section>"""
    page("/reisen/", "Reisen · Germania 1874", body)


def build_essen():
    gaenge = ""
    for i, (t, key, txt) in enumerate(C.ESSEN):
        p = ill("essen-" + key)
        il = f'<div class="ill"><img src="{p}" alt="" loading="lazy"></div>' if p else f'<div class="ill fallback"><span>{i+1}</span></div>'
        gaenge += f'<article class="gang rv dl{i}">{il}<p class="nr">Achse {i+1} von 3</p><h3>{e(t)}</h3><p>{e(txt)}</p></article>'
    body = page_hero("Unser Essen", "Germanen gehen<br>gut gestärkt<span class=dot>!</span>", "", ) + f"""
<div class="wrap banner rv">{foto('essen-stock', '', loading='eager')}</div>
<section class="sec tight"><div class="wrap split r">
  <div><p class="lead rv">{e(C.ESSEN_INTRO)}</p></div>
  <div class="photo tilt-r rv dl1">{foto('essen-6300', 'Lieblingsspeisen der Germania')}<p class="cap">Lieblingsspeisen der Germania</p></div>
</div></section>
<section class="sec tight"><div class="wrap">
  <p class="eyebrow rv">Das kulinarische Dreigestirn</p><h2 class="d2 rv">Nach aufsteigender<br>Festigkeit sortiert</h2>
  <div class="dreigestirn">{gaenge}</div>
</div></section>"""
    page("/essen/", "Essen · Germania 1874", body)


def build_lieder():
    out = ""
    for l in C.LIEDER:
        out += f'''<article class="lied">
  <div class="lied-img photo {'tilt-l'} rv">{foto(l['bild'], l['titel'])}</div>
  <div class="rv dl1"><p class="eyebrow">{e(l['dauer'])} Min.</p><h2 class="d2">{e(l['titel'])}</h2>{''.join(f'<p>{e(p)}</p>' for p in l['text'])}
    <div class="player" data-dauer="{l['dauer']}"><audio preload="none" src="/audio/{l['datei']}"></audio><button type="button" aria-label="Abspielen"></button><div class="track" aria-hidden="true"><i></i></div><time>0:00 / {l['dauer']}</time><a class="dl" href="/audio/{l['datei']}" download aria-label="Herunterladen">{ICONS['download']}</a></div>
  </div>
</article>'''
    body = page_hero("Unsere Lieder", "Hymne &amp;<br>Hausmusik<span class=dot>.</span>", "Zwei Lieder gehören zur Germania wie das Bier ins Wachlokal. Zum Anhören, Mitsingen und für den nächsten Marsch.") + \
        f'<section class="sec tight" style="padding-top:0"><div class="wrap">{out}</div></section>'
    page("/lieder/", "Lieder · Germania 1874", body)


def build_wordle():
    data = {"start": C.WORDLE_START, "w": [[base64.b64encode(w.encode("utf-8")).decode(), h] for w, h in C.WORDLES]}
    keys = ["QWERTZUIOPÜ", "ASDFGHJKLÖÄ", "↵YXCVBNM⌫"]
    kb = "".join('<div class="krow">' + "".join(
        f'<button type="button" class="key{" wide" if k in "↵⌫" else ""}" data-k="{ {"↵": "ENTER", "⌫": "BACK"}.get(k, k) }" aria-label="{ {"↵": "Raten", "⌫": "Löschen"}.get(k, k) }">{k}</button>' for k in row) + '</div>' for row in keys)
    body = page_hero("Germania-Wordle", "Jeden Tag<br>ein Wort<span class=dot>.</span>", "Ein Begriff aus dem Schützenwesen, fünf Versuche. Grün sitzt, Gold ist drin, aber woanders. Wer’s nicht schafft, gibt eine Runde.") + f'''
<section class="sec tight" style="padding-top:0"><div class="wrap">
  <div class="wordle-tag" id="wordle" data-json=\'{html.escape(json.dumps(data, ensure_ascii=False), quote=True)}\'>
    <div class="wordle-kopf"><p class="kat" data-titel>Wordle</p><button type="button" class="link" data-tipp>Tipp anzeigen</button></div>
    <p class="wtipp" data-tipptext hidden></p>
    <div class="wgrid" aria-live="polite"></div>
    <p class="wmsg" role="status"></p>
    <div class="keyboard">{kb}</div>
    <div class="wende" hidden><button class="btn" type="button" data-archiv>Ältere Wordle spielen →</button><button class="btn ghost" type="button" data-heute hidden>Zum heutigen Wordle</button></div>
    <div class="archiv" hidden><h3 class="d3">Ältere Wordle</h3><div class="archiv-grid"></div></div>
  </div>
  <div class="photo tilt-l rv" style="max-width:520px;margin:5rem auto 0">{foto("hist-1952", "Germania 1952 am Schnitzlerplatz bei Preckels")}<p class="cap">Germania 1952 · Schnitzlerplatz bei Preckels</p></div>
</div></section>'''
    page("/wordle/", "Wordle · Germania 1874", body)


def build_woerterbuch():
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    data = json.loads((PUB / "data" / "woerterbuch.json").read_text(encoding="utf-8"))
    import re, unicodedata
    have = {re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", d["w"]).lower())[0].upper() for d in data}
    az = "".join(f'<a href="#b-{L}">{L}</a>' for L in letters if L in have)
    body = page_hero("Das Wörterbuch", "So kallt<br>Hemmerden<span class=dot>.</span>", "Platt, Flurnamen und Spitznamen: was man in Hemmerden sagt – und wen man damit meint.") + f"""
<div class="wrap banner rv">{foto('ortsschild-hemmerden', 'Ortsschild Hemmerden', loading='eager')}</div>
<section class="sec tight"><div class="wrap">
  <div class="wb-tools"><label class="sr" for="wb-q">Wörterbuch durchsuchen</label><input id="wb-q" class="wb-search" type="search" placeholder="Wort oder Bedeutung suchen …" autocomplete="off"><nav class="az" aria-label="Buchstaben">{az}</nav><p class="wb-count" id="wb-count"></p></div>
  <div id="wb"><p class="small">Wörterbuch wird geladen …</p></div>
</div></section>"""
    page("/woerterbuch/", "Wörterbuch · Germania 1874", body)


def build_kontakt():
    body = page_hero("Kontaktiert uns", "Für Schützenfest<br>bist du nie zu alt<span class=dot>!</span>", C.KONTAKT_TEXT) + f"""
<section class="sec tight" id="formular" style="padding-top:0"><div class="wrap split r">
  <form class="form rv" name="kontakt" method="POST" action="/kontakt/danke/" data-netlify="true" netlify-honeypot="bot-field">
    <input type="hidden" name="form-name" value="kontakt">
    <p class="hp"><label>Nicht ausfüllen <input name="bot-field"></label></p>
    <label>Vorname<input name="vorname" autocomplete="given-name"></label>
    <label>Nachname<input name="nachname" autocomplete="family-name"></label>
    <label class="full">E-Mail *<input type="email" name="email" required autocomplete="email"></label>
    <label class="full">Nachricht *<textarea name="nachricht" required></textarea></label>
    <div class="full"><button class="btn" type="submit">Abschicken {ARR}</button></div>
  </form>
  <div class="photo tilt-r tape rv dl1">{foto('werde-germane-uwe', '')}<p class="cap">Werde Germane</p></div>
</div></section>"""
    page("/kontakt/", "Kontakt · Germania 1874", body)
    body = page_hero("Danke", "Nachricht<br>ist raus<span class=dot>.</span>", "Wir melden uns bei dir zurück. Bis dahin: Prost!", f'<p style="margin-top:1.6rem"><a class="btn" href="/">Zur Startseite {ARR}</a></p>')
    page("/kontakt/danke/", "Danke · Germania 1874", body, noindex=True)


def build_mitglieder():
    art = ill("mitglieder")
    art_html = f'<img src="{art}" alt="">' if art else foto("hist-1975", "", loading="eager") + '<img class="seal" src="/img/logo.png" alt="">'
    body = f"""<section class="gate">
  <div class="gate-art">{art_html}</div>
  <div class="gate-form">
    <p class="eyebrow">Mitgliederbereich</p>
    <h1 class="d1">Nur für<br>Germanen<span class="dot">.</span></h1>
    <p class="lead" style="margin-top:1rem">Videos, interne Infos und Dokumente zum Herunterladen. Jeder Germane hat seinen eigenen Zugang. Benutzername und Startpasswort gibt’s beim Admin.</p>
    <form method="POST" action="/api/login" id="login">
      <input type="hidden" name="next" value="/intern/">
      <label class="sr" for="bn">Benutzername</label>
      <input id="bn" type="text" name="benutzer" placeholder="Benutzername" autocomplete="username" autocapitalize="none" spellcheck="false" required>
      <label class="sr" for="pw">Passwort</label>
      <input id="pw" type="password" name="passwort" placeholder="Passwort" autocomplete="current-password" required>
      <button class="btn" type="submit">Einloggen {ARR}</button>
      <p class="err" role="alert" id="err"></p>
    </form>
  </div>
</section>"""
    js = """<script>
(function(){var p=new URLSearchParams(location.search);if(p.get('fehler'))document.getElementById('err').textContent='Benutzername oder Passwort stimmen nicht.';if(p.get('next'))document.querySelector('[name=next]').value=p.get('next');if(p.get('abgemeldet'))document.getElementById('err').textContent='Du bist abgemeldet.';})();
</script>"""
    page("/mitglieder/", "Mitgliederbereich · Germania 1874", body, extra_js=js, noindex=True)

    body = f"""<section class="page-hero"><div class="wrap">
  <p class="eyebrow">Mitgliederbereich · intern</p>
  <h1 class="d1">Im Wachlokal<span class="dot">.</span></h1>
  <div class="byline"><span data-hallo>Nur für Mitglieder</span><span data-verwaltung hidden><a href="/intern/verwaltung/">Verwaltung</a></span><span><a href="/api/logout">Abmelden</a></span></div>
  <div class="info pw-hinweis" data-pw-hinweis hidden><p class="when">Erster Login</p><h3>Bitte eigenes Passwort setzen</h3><p>Du bist noch mit dem Startpasswort unterwegs. Unter „Mein Konto“ kannst du es in einer Minute ändern.</p></div>
  <div class="dash-tabs" role="tablist">
    <button role="tab" aria-selected="true" aria-controls="p-termine" id="t-termine">Termine</button>
    <button role="tab" aria-selected="false" aria-controls="p-videos" id="t-videos">Videos</button>
    <button role="tab" aria-selected="false" aria-controls="p-beitraege" id="t-beitraege">Beiträge</button>
    <button role="tab" aria-selected="false" aria-controls="p-dokumente" id="t-dokumente">Dokumente</button>
    <button role="tab" aria-selected="false" aria-controls="p-infos" id="t-infos">Infos</button>
    <button role="tab" aria-selected="false" aria-controls="p-konto" id="t-konto">Mein Konto</button>
  </div>
  <div class="dash-panel" id="p-termine" role="tabpanel" aria-labelledby="t-termine"><p class="lead" style="max-width:640px">Hier gibt es alle Termine der Germania in einer übersichtlichen Form.</p><div class="termine" id="termine"></div></div>
  <div class="dash-panel" id="p-videos" role="tabpanel" aria-labelledby="t-videos" hidden><p class="lead" style="max-width:640px">Das große Germania Video-Archiv. Schwelgt in Erinnerungen an vergangene Feste, Reisen und Unternehmungen.</p><div class="vids" id="videos"></div></div>
  <div class="dash-panel" id="p-beitraege" role="tabpanel" aria-labelledby="t-beitraege" hidden><div class="spiess" id="beitraege"><p class="lead" data-btext></p><h2 class="d2" style="margin:2rem 0 1.4rem">Du schuldest<br>dem Spieß …</h2><button class="btn" type="button" data-rechnen>Jetzt berechnen →</button><div class="ladebalken" hidden><i></i></div><p class="small" data-lauf hidden>Berechnung läuft …</p><p class="spiess-ergebnis" data-ergebnis hidden></p></div></div>
  <div class="dash-panel" id="p-dokumente" role="tabpanel" aria-labelledby="t-dokumente" hidden><p class="lead" style="max-width:640px">Ob Dienstpläne, Protokolle, Flyer oder Festschriften – hier bekommt der Germane alles, was er braucht.</p><div class="filter" id="doc-filter"></div><ul class="docs" id="dokumente"></ul></div>
  <div class="dash-panel" id="p-infos" role="tabpanel" aria-labelledby="t-infos" hidden><div class="infos" id="infos"></div></div>
  <div class="dash-panel" id="p-konto" role="tabpanel" aria-labelledby="t-konto" hidden>
    <div class="konto-grid">
      <div><p class="eyebrow">Angemeldet als</p><h2 class="d3" data-konto-name>–</h2><p class="small" data-konto-info></p></div>
      <form class="form pw-form" id="pw-form"><label class="full">Bisheriges Passwort<input type="password" name="alt" autocomplete="current-password" required></label><label class="full">Neues Passwort (mind. 8 Zeichen)<input type="password" name="neu" autocomplete="new-password" minlength="8" required></label><label class="full">Neues Passwort wiederholen<input type="password" name="neu2" autocomplete="new-password" minlength="8" required></label><div class="full"><button class="btn" type="submit">Passwort ändern →</button><p class="small" data-pw-msg role="status"></p></div></form>
    </div>
  </div>
</div></section>"""
    page("/intern/", "Intern · Germania 1874", body, extra_js=f'<script src="/intern/intern.js?v={VERSION}" defer></script>', noindex=True)


def build_verwaltung():
    body = """<section class="page-hero"><div class="wrap">
  <p class="eyebrow">Mitgliederbereich · Verwaltung</p>
  <h1 class="d1">Schreibstube<span class="dot">.</span></h1>
  <div class="byline"><span data-hallo>…</span><span><a href="/intern/">Zurück zum Wachlokal</a></span><span><a href="/api/logout">Abmelden</a></span></div>
  <div class="verw-kopf">
    <div class="verw-summe"><span>Offen gesamt</span><b data-summe>–</b></div>
    <div class="verw-summe"><span>Mitglieder</span><b data-anzahl>–</b></div>
  </div>
  <div class="verw-aktionen">
    <details class="verw-box" data-nur-admin><summary>Neues Mitglied anlegen</summary>
      <form class="form" id="f-neu"><label>Vor- und Nachname<input name="name" required></label><label>Benutzername<input name="benutzer" placeholder="z. B. hans.mueller" required autocapitalize="none" spellcheck="false"></label><label>Rolle<select name="rolle"><option value="mitglied">Mitglied</option><option value="spiess">Spieß (darf buchen)</option><option value="admin">Admin (darf alles)</option></select></label><div class="full"><button class="btn" type="submit">Anlegen →</button></div></form>
    </details>
    <details class="verw-box"><summary>Sammelbuchung für alle aktiven Mitglieder</summary>
      <form class="form" id="f-alle"><label>Art<select name="art"><option value="beitrag">Beitrag</option><option value="strafe">Strafe</option><option value="gutschrift">Gutschrift</option></select></label><label>Betrag in €<input name="betrag" inputmode="decimal" required placeholder="z. B. 60"></label><label>Datum<input type="date" name="datum"></label><label>Text<input name="text" placeholder="z. B. Jahresbeitrag 2027"></label><div class="full"><button class="btn" type="submit">Für alle buchen →</button></div></form>
    </details>
  </div>
  <p class="verw-msg" role="status" data-msg></p>
  <div class="verw-liste" id="liste"><p class="small">Lade Mitglieder …</p></div>
</div></section>"""
    page("/intern/verwaltung/", "Verwaltung · Germania 1874", body, extra_js=f'<script src="/intern/verwaltung.js?v={VERSION}" defer></script>', noindex=True)


def copy_tree(src, dst):
    if not src.exists(): return
    for p in src.rglob("*"):
        if p.is_file() and p.name != ".DS_Store":
            t = dst / p.relative_to(src)
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, t)


if __name__ == "__main__":
    import datetime, hashlib
    YEAR = datetime.date.today().year
    VERSION = hashlib.md5(str(os.path.getmtime(PUB / "css" / "germania.css")).encode() + str(os.path.getmtime(PUB / "js" / "germania.js")).encode()).hexdigest()[:8]
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir()
    copy_tree(PUB, DIST)
    copy_tree(ROOT / "intern", DIST / "intern")
    for f in (build_home, build_aktuelles, build_historie, build_koenige, build_reisen, build_essen, build_lieder, build_wordle, build_woerterbuch, build_kontakt, build_mitglieder, build_verwaltung):
        f()
    (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /intern/\nDisallow: /mitglieder/\n", encoding="utf-8")
    n = sum(1 for _ in DIST.rglob("index.html"))
    print(f"fertig: {n} Seiten in dist/ (Illustrationen gefunden: {len(list(ILL.glob('*')))})")
