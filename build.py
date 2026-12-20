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
    "download": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>',
}
KRONE_SVG = '<svg class="krone" viewBox="0 0 48 30" aria-hidden="true"><path fill="currentColor" d="M2 8l10 9 12-15 12 15 10-9-4 20H6z"/><circle cx="24" cy="3" r="3" fill="currentColor"/></svg>'

RESSORTS = [
    ("On Tour", "/reisen/", "tour", "ressort-tour"),
    ("Könige", "/koenige/", "krone", "ressort-koenige"),
    ("Lieder", "/lieder/", "lieder", "ressort-lieder"),
    ("Essen", "/essen/", "essen", "ressort-essen"),
    ("Wordle", "/wordle/", "wordle", "ressort-wordle"),
    ("Wörterbuch", "/woerterbuch/", "buch", "ressort-woerterbuch"),
]

MENU = [
    ("Der Zug", [("Start", "/"), ("Aktuelles", "/aktuelles/"), ("Historie", "/historie/"), ("Wie alles begann", "/historie/wie-alles-begann/"), ("Könige", "/koenige/")]),
    ("Ressorts", [("On Tour", "/reisen/"), ("Lieder", "/lieder/"), ("Essen", "/essen/"), ("Wordle", "/wordle/"), ("Wörterbuch", "/woerterbuch/")]),
    ("Mitmachen", [("Kontakt", "/kontakt/"), ("Werde Germane", "/kontakt/#formular"), ("Mitglieder", "/mitglieder/")]),
]


def page(path, title, body, desc="Jägerzug Germania 1874 – der letzte Jägerzug des Regiments der St. Sebastianus Schützenbruderschaft Hemmerden.", extra_js="", noindex=False):
    cur = path
    menu_html = "".join(
        f'<div><h3 class="stagger">{e(h)}</h3><ul>' + "".join(
            f'<li class="stagger"><a href="{u}"{" aria-current=page" if u == cur else ""}>{e(t)}</a></li>' for t, u in links) + "</ul></div>"
        for h, links in MENU)
    foot_art = ill("footer")
    foot_art_html = f'<div class="foot-art"><img src="{foot_art}" alt="" loading="lazy"></div>' if foot_art else ""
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
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('germania-theme')||'tag'}}catch(e){{}}</script>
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
    <a class="round" href="/mitglieder/" aria-label="Mitgliederbereich" title="Mitgliederbereich">{ICONS['schloss']}</a>
  </div>
</header>
<nav class="menu" id="menu" aria-label="Hauptmenü" inert>
  <div class="menu-head"><a class="crest" href="/"><img src="/img/logo.png" alt="" width="40" height="40"><span>Germania 1874</span></a><button class="menu-close" type="button" data-menu-close>Schließen ✕</button></div>
  <div class="menu-grid">{menu_html}</div>
  <div class="menu-foot"><span>Jägerzug Germania · Hemmerden</span><span>Für Schützenfest bist du nie zu alt!</span></div>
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
  <div class="foot-mark">{foot_art_html}<div class="foot-word" aria-hidden="true">Germania</div></div>
  <div class="wrap foot-base"><span>© {YEAR} by Germania 1874. All rights reserved.</span><span>Jägerzug Germania · St. Sebastianus Schützenbruderschaft Hemmerden</span></div>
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


def page_hero(eyebrow, title, lead="", extra=""):
    return f"""<section class="page-hero"><div class="wrap grid">
  <div><p class="eyebrow rv">{e(eyebrow)}</p><h1 class="d1 rv dl1">{title}</h1></div>
  <div class="rv dl2">{f'<p class="lead">{e(lead)}</p>' if lead else ''}{extra}</div>
</div></section>"""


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

    body = f"""
<section class="hero">
  {''.join(arts)}
  <div class="hero-card">{''.join(cards)}</div>
  <div class="hero-dots">{dots}</div>
</section>

<section class="sec">
  <div class="wrap split r">
    <div>
      <p class="eyebrow rv">Jägerzug Germania · seit 1874</p>
      <h2 class="d1 rv">Komm<br>rein<span class="dot">.</span></h2>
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

<section class="sec tight">
  <div class="wrap">
    <div class="split"><div><p class="eyebrow rv">Aktuelles</p><h2 class="d2 rv">Unterwegs mit<br>der Germania</h2></div><p class="rv dl1" style="align-self:end">Zugausflug, Besinnungstour, Ankerfest – was die Germania zuletzt erlebt hat.</p></div>
    <div class="stories" style="margin-top:clamp(40px,6vw,80px)">{stories}</div>
    <p style="margin-top:3rem" class="rv"><a class="btn ghost" href="/aktuelles/">Alle Beiträge {ARR}</a></p>
  </div>
</section>

<section class="sec">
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
        f'<div class="wrap banner rv">{foto("stock-tradition", "Traditionelle Mode", loading="eager")}</div><section class="sec tight"><div class="wrap">{out}</div></section>'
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
    ws = "".join(f'''<div class="wordle rv dl{i}" data-w="{base64.b64encode(w['loesung'].encode()).decode()}">
  <p class="kat">Rätsel {i+1} · Kategorie: <b>{e(w['kategorie'])}</b></p>
  <div class="wgrid" aria-live="polite"></div>
  <div class="winput"><input type="text" autocomplete="off" autocapitalize="characters" spellcheck="false" aria-label="Dein Tipp ({len(w['loesung'])} Buchstaben)" placeholder="{'·'*len(w['loesung'])}"><button class="btn" type="button">Raten</button></div>
  <p class="wmsg" role="status"></p>
</div>''' for i, w in enumerate(C.WORDLES))
    body = page_hero("Wordle", "Germania-<br>Wordle<span class=dot>.</span>", "Sieben Buchstaben, fünf Versuche. Grün sitzt, Gold ist drin, aber woanders. Wer’s nicht schafft, gibt eine Runde.") + \
        f'<section class="sec tight" style="padding-top:0"><div class="wrap"><div class="wordles">{ws}</div><div class="photo tilt-l rv" style="max-width:520px;margin:5rem auto 0">{foto("hist-1952", "Germania 1952 am Schnitzlerplatz bei Preckels")}<p class="cap">Germania 1952 · Schnitzlerplatz bei Preckels</p></div></div></section>'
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
    <p class="lead" style="margin-top:1rem">Videos, interne Infos und Dokumente zum Herunterladen. Das Passwort gibt’s beim Hauptmann – oder im Wachlokal.</p>
    <form method="POST" action="/api/login" id="login">
      <input type="hidden" name="next" value="/intern/">
      <label class="sr" for="pw">Passwort</label>
      <input id="pw" type="password" name="passwort" placeholder="Passwort" autocomplete="current-password" required>
      <button class="btn" type="submit">Einloggen {ARR}</button>
      <p class="err" role="alert" id="err"></p>
    </form>
  </div>
</section>"""
    js = """<script>
(function(){var p=new URLSearchParams(location.search);if(p.get('fehler'))document.getElementById('err').textContent='Das Passwort stimmt leider nicht.';if(p.get('next'))document.querySelector('[name=next]').value=p.get('next');if(p.get('abgemeldet'))document.getElementById('err').textContent='Du bist abgemeldet.';})();
</script>"""
    page("/mitglieder/", "Mitgliederbereich · Germania 1874", body, extra_js=js, noindex=True)

    body = f"""<section class="page-hero"><div class="wrap">
  <p class="eyebrow">Mitgliederbereich · intern</p>
  <h1 class="d1">Im Wachlokal<span class="dot">.</span></h1>
  <div class="byline"><span>Nur für Mitglieder</span><span><a href="/api/logout">Abmelden</a></span></div>
  <div class="dash-tabs" role="tablist">
    <button role="tab" aria-selected="true" aria-controls="p-infos" id="t-infos">Infos</button>
    <button role="tab" aria-selected="false" aria-controls="p-videos" id="t-videos">Videos</button>
    <button role="tab" aria-selected="false" aria-controls="p-dokumente" id="t-dokumente">Dokumente</button>
  </div>
  <div class="dash-panel" id="p-infos" role="tabpanel" aria-labelledby="t-infos"><div class="infos" id="infos"></div></div>
  <div class="dash-panel" id="p-videos" role="tabpanel" aria-labelledby="t-videos" hidden><div class="vids" id="videos"></div></div>
  <div class="dash-panel" id="p-dokumente" role="tabpanel" aria-labelledby="t-dokumente" hidden><div class="filter" id="doc-filter"></div><ul class="docs" id="dokumente"></ul></div>
</div></section>"""
    page("/intern/", "Intern · Germania 1874", body, extra_js=f'<script src="/intern/intern.js?v={VERSION}" defer></script>', noindex=True)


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
    for f in (build_home, build_aktuelles, build_historie, build_koenige, build_reisen, build_essen, build_lieder, build_wordle, build_woerterbuch, build_kontakt, build_mitglieder):
        f()
    (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /intern/\nDisallow: /mitglieder/\n", encoding="utf-8")
    n = sum(1 for _ in DIST.rglob("index.html"))
    print(f"fertig: {n} Seiten in dist/ (Illustrationen gefunden: {len(list(ILL.glob('*')))})")
