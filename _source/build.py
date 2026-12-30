# -*- coding: utf-8 -*-
"""Сборка сайта MIJOZ BOR. python3 build.py [--preview]
--preview: ссылки вида .../index.html (для просмотра в артефакте). Без флага — чистые URL для хостинга."""
import os, re, sys, json, shutil, html
from content import *
from demos import D
from wow import W, IMG, RD, BUL, URG
from demo_extra import X

PREVIEW = "--preview" in sys.argv
OUT = "/home/claude/out_preview" if PREVIEW else "/home/claude/out"
DOM = CONFIG["domain"]
TG = CONFIG["telegram"]

# ---------- Новый узбекский алфавит (закон 21.10.2026): oʻ→ö, gʻ→ğ, sh→ş, ch→ç ----------
PROTECT = ["MIJOZ BOR", "SAYTCHI", "saytchi", "Click", "WhatsApp"]
def nu(s):
    if not isinstance(s, str):
        return s
    keep = {}
    for i, w in enumerate(PROTECT):
        tok = f"\x00{i}\x00"
        if w in s:
            s = s.replace(w, tok); keep[tok] = w
    for a, b in [("O'", "Ö"), ("o'", "ö"), ("G'", "Ğ"), ("g'", "ğ"), ("Oʻ", "Ö"), ("oʻ", "ö"), ("Gʻ", "Ğ"), ("gʻ", "ğ"),
                 ("SH", "Ş"), ("Sh", "Ş"), ("sh", "ş"), ("CH", "Ç"), ("Ch", "Ç"), ("ch", "ç")]:
        s = s.replace(a, b)
    s = s.replace("'", "ʼ")  # оставшийся апостроф — тутуқ белгиси
    for tok, w in keep.items():
        s = s.replace(tok, w)
    return s
def nu_deep(x):
    if isinstance(x, str): return nu(x)
    if isinstance(x, list): return [nu_deep(i) for i in x]
    if isinstance(x, tuple): return tuple(nu_deep(i) for i in x)
    if isinstance(x, dict): return {k: nu_deep(v) for k, v in x.items()}
    return x

UI["uz"] = nu_deep(UI["uz"]); HOME["uz"] = nu_deep(HOME["uz"]); W["uz"] = nu_deep(W["uz"]); RD["uz"] = nu_deep(RD["uz"]); URG["uz"] = nu_deep(URG["uz"])
for _k in BUL: BUL[_k]["uz"] = nu_deep(BUL[_k]["uz"])
for k in SV:
    _pr = SV[k]["uz"]["prices"]
    SV[k]["uz"] = nu_deep(SV[k]["uz"])
    SV[k]["uz"]["prices"] = [(nu(l), key) for l, key in _pr]  # ключи цен не трогаем
for d in DEMOS:
    for f in ("name", "kind", "feat"): d[f]["uz"] = nu(d[f]["uz"])
def _demo_uz(x):
    if isinstance(x, dict) and "uz" in x and "ru" in x: return {**x, "uz": nu(x["uz"])}
    if isinstance(x, list): return [_demo_uz(i) for i in x]
    if isinstance(x, tuple): return tuple(_demo_uz(i) for i in x)
    if isinstance(x, dict): return {k: _demo_uz(v) for k, v in x.items()}
    return x
for k in D: D[k] = _demo_uz(D[k])
for k in X: X[k] = _demo_uz(X[k])
_fmt0 = fmt
def fmt(n, lang):
    return nu(_fmt0(n, lang)) if lang == "uz" else _fmt0(n, lang)
import content as _c; _c.fmt = fmt

E = html.escape
def U(pid, w, h=None):
    return f"https://images.unsplash.com/{pid}?auto=format&fit=crop&w={w}" + (f"&h={h}" if h else "") + "&q=80"
def SRCSET(pid):
    return ", ".join(f"{U(pid, w)} {w}w" for w in (640, 960, 1400, 2000))

import time
VER = str(int(time.time()))

# ---------- пути ----------
def page_path(lang, slug=""):
    base = PREFIX[lang].lstrip("/")
    return base + (slug + "/" if slug else "")
def abs_url(path):
    return DOM + "/" + path
def rel(cur, target):
    depth = cur.count("/")
    r = "../" * depth + target
    if PREVIEW:
        r = r + "index.html" if (r == "" or r.endswith("/")) else r
    return r or "./"

# ---------- иконки (inline SVG) ----------
IC = {
 "rocket": '<path d="M12 2c4 2 6 6 6 10l-3 3H9l-3-3c0-4 2-8 6-10z"/><circle cx="12" cy="9" r="2"/><path d="M9 15l-2 5 3-2M15 15l2 5-3-2"/>',
 "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
 "cart": '<path d="M3 4h2l2.5 11h10L20 7H6.5"/><circle cx="9" cy="19" r="1.5"/><circle cx="17" cy="19" r="1.5"/>',
 "chart": '<path d="M4 20V4M4 20h16"/><path d="M7 15l4-4 3 3 5-6"/><path d="M15 8h4v4"/>',
 "mega": '<path d="M4 10v4h3l7 4V6L7 10H4z"/><path d="M17 9a4 4 0 010 6"/>',
 "tool": '<path d="M14 6a4 4 0 005 5l-8 8a2 2 0 01-3-3l8-8a4 4 0 01-2-2z"/>',
 "check": '<path d="M5 12l5 5L20 7"/>',
 "tg": '<path d="M21 4L3 11l6 2 2 6 3-4 5 4 2-15z"/><path d="M9 13l9-7"/>',
 "phone": '<path d="M5 4h4l2 5-3 2a11 11 0 005 5l2-3 5 2v4a2 2 0 01-2 2A17 17 0 013 6a2 2 0 012-2z"/>',
 "pain1": '<path d="M4 12a8 8 0 1016 0 8 8 0 00-16 0z"/><path d="M9 15c1.5-1.5 4.5-1.5 6 0M9 9.5h.01M15 9.5h.01"/>',
 "pain2": '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18M7 15h4"/>',
 "pain3": '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5M9 2h6"/>',
 "pain4": '<path d="M12 3v3M12 18v3M3 12h3M18 12h3"/><circle cx="12" cy="12" r="4"/>',
}
def icon(n, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC[n]}</svg>'
SV_ICON = {"site": "rocket", "landing": "target", "shop": "cart", "seo": "chart", "ads": "mega", "fix": "tool"}

# ---------- общий каркас ----------
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700;800&family=Montserrat:wght@500&family=Manrope:wght@400;600;700;800&display=swap" rel="stylesheet">'

def hreflangs(slug):
    out = []
    for l in LANGS:
        out.append(f'<link rel="alternate" hreflang="{l}" href="{abs_url(page_path(l, slug))}">')
    out.append(f'<link rel="alternate" hreflang="x-default" href="{abs_url(page_path("uz", slug))}">')
    return "\n".join(out)

def head(lang, slug, title, desc, cur, schema):
    url = abs_url(page_path(lang, slug))
    og_loc = {"uz": "uz_UZ", "ru": "ru_RU", "en": "en_US"}[lang]
    return f'''<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
{hreflangs(slug)}
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{DOM}/img/og.jpg"><meta property="og:locale" content="{og_loc}"><meta property="og:site_name" content="{CONFIG['brand']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1336b5">
<meta name="geo.region" content="UZ-TO"><meta name="geo.placename" content="Tashkent">
<link rel="icon" href="{rel(cur, 'favicon.svg')}" type="image/svg+xml"><link rel="apple-touch-icon" href="{rel(cur, 'img/apple-touch-icon.png')}">
{FONTS}
<link rel="stylesheet" href="{rel(cur, 'style.css')}?v={VER}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>'''

def header(lang, slug, cur):
    u = UI[lang]
    home = rel(cur, page_path(lang))
    anchors = ["#services", "#prices", "#ready", "#how", "#faq"]
    nav = "".join(f'<a href="{home}{a}">{E(t)}</a>' for t, a in zip(u["nav"], anchors))
    langs = "".join(f'<a href="{rel(cur, page_path(l, slug))}" hreflang="{l}" class="{"on" if l == lang else ""}">{LANG_LABEL[l]}</a>' for l in LANGS)
    return f'''<header class="top"><div class="wrap topin">
<a class="logo" href="{home}" aria-label="{CONFIG['brand']}">{logo_svg()}<span>MIJOZ<b>BOR</b></span></a>
<nav class="nav" id="nav">{nav}</nav>
<div class="langs">{langs}</div>
<a class="btn sm" href="#lead">{E(u["cta"])}</a>
<button class="burger" aria-label="Menu" aria-controls="nav" aria-expanded="false"><i></i><i></i><i></i></button>
</div></header>'''

def logo_svg():
    return '<svg viewBox="0 0 48 48" width="40" height="40" aria-hidden="true">' + open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'brand','mark.txt')).read() + '</svg>'

def promo_bar(lang, cur):
    u, w = UI[lang], W[lang]
    target = '#ready' if cur == page_path(lang) else rel(cur, page_path(lang)) + '#ready'
    gift = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v9H5v-9"/><path d="M7.5 8a2.5 2.5 0 010-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 010 5"/></svg>'
    return f'''<div class="promo"><i class="flake"></i><i class="flake"></i><i class="flake"></i><i class="flake"></i><i class="flake"></i><i class="flake"></i>
<div class="wrap promoin"><span class="gift">{gift}</span><b class="pt">{E(w["promo_t"])}</b><span class="px">{E(w["promo_x"])}</span>
<span class="cd chips" data-end="{CONFIG["promo_end"]}" data-l="{E(u['d'])}|{E(u['h'])}|{E(u['m'])}|{E(u['s'])}"></span>
<a class="pbtn" href="{target}">{E(w["promo_btn"])} →</a></div></div>'''

def arrow(text, side="l"):
    return f'''<div class="guide {side} rv"><svg viewBox="0 0 120 90" aria-hidden="true"><path class="ap" d="M10 8 C 60 6, 96 26, 92 70"/><path class="ah" d="M78 58 L92 74 L104 56"/></svg><span>{E(text)}</span></div>'''

def exit_popup(lang):
    w, u = W[lang], UI[lang]
    return f'''<div class="xp" id="xp" hidden role="dialog" aria-modal="true" aria-labelledby="xpt"><div class="xpbg" data-x></div>
<div class="xpbox"><button class="xpclose" data-x aria-label="{E(w["ex_close"])}">×</button>
<div class="xpimg"><img src="{U(IMG["team"], 700, 900)}" alt="" loading="lazy"><span class="xpbadge">−30%</span></div>
<div class="xpbody"><h2 id="xpt">{E(w["ex_t"])}</h2><p>{E(w["ex_s"])}</p>
<div class="xptimer"><small>{E(w["ex_left"])}</small><b class="xpcd">60:00</b></div>
<form class="form xpform" data-tg="{TG}" data-api="{CONFIG["lead_api"]}" data-lang="{lang}" data-ok="{E(w["ex_ok"])}" data-w="{E(w["ex_w"])}" data-sending="{E(w["sending"])}" data-fail="{E(w["fail"])}" data-phone="{CONFIG["phone"]}" data-phraw="{CONFIG["phone_raw"]}"><input name="hp" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;opacity:0">
<label>{E(u["f_name"])}<input name="n" required autocomplete="name"></label>
<label>{E(u["f_phone"])}<input name="p" type="tel" required autocomplete="tel" placeholder="+998"></label>
<input type="hidden" name="w" value="{E(w["ex_w"])}">
<button class="btn big" type="submit">{E(w["ex_btn"])}</button><small>{E(w["ex_note"])}</small><p class="ok" hidden></p></form></div></div></div>'''

def lead_form(lang):
    u = UI[lang]
    opts = "".join(f"<option>{E(o)}</option>" for o in u["f_opts"])
    return f'''<section class="band lead" id="lead" style="--bgimg:url('{U(IMG["team"], 1600)}')"><div class="wrap leadin">
<div><h2>{E(u["form_title"])}</h2><p>{E(u["form_sub"])}</p>
<div class="contacts"><a class="btn ghost" href="https://t.me/{TG}">{icon("tg")} @{TG}</a><a class="btn ghost" href="tel:{CONFIG["phone_raw"]}">{icon("phone")} {CONFIG["phone"]}</a></div></div>
<form class="form" data-tg="{TG}" data-api="{CONFIG["lead_api"]}" data-lang="{lang}" data-ok="{E(u["f_ok"])}" data-sending="{E(W[lang]["sending"])}" data-fail="{E(W[lang]["fail"])}" data-phone="{CONFIG["phone"]}" data-phraw="{CONFIG["phone_raw"]}"><input name="hp" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;opacity:0">
<label>{E(u["f_name"])}<input name="n" required autocomplete="name"></label>
<label>{E(u["f_phone"])}<input name="p" type="tel" required autocomplete="tel" placeholder="+998"></label>
<label>{E(u["f_what"])}<select name="w">{opts}</select></label>
<button class="btn big" type="submit">{E(u["f_send"])} →</button>
<small>{E(u["f_note"])}</small><p class="ok" hidden></p>
</form></div></section>'''

def footer(lang, cur):
    u = UI[lang]
    links = "".join(f'<a href="{rel(cur, page_path(lang, s[1]))}">{E(SV[s[0]][lang]["name"])}</a>' for s in SERVICES)
    return f'''<footer class="foot"><div class="wrap footin">
<div><a class="logo" href="{rel(cur, page_path(lang))}">{logo_svg()}<span>MIJOZ<b>BOR</b></span></a><p>{E(u["footer"])}</p></div>
<div class="fl"><b>{E(u["services"])}</b>{links}</div>
<div class="fl"><b>Telegram</b><a href="https://t.me/{TG}">@{TG}</a><a href="tel:{CONFIG["phone_raw"]}">{CONFIG["phone"]}</a><a href="mailto:{CONFIG["email"]}">{CONFIG["email"]}</a></div>
</div><div class="wrap copy">© 2026 {CONFIG["brand"]}. {E(u["rights"])}</div></footer>
<a class="fab" href="https://t.me/{TG}" aria-label="Telegram">{icon("tg")}</a>
{exit_popup(lang)}
<script src="{rel(cur, 'main.js')}?v={VER}" defer></script></body></html>'''

def org_schema(lang):
    return {
      "@type": "ProfessionalService", "@id": DOM + "/#org", "name": CONFIG["brand"], "url": DOM + "/",
      "logo": DOM + "/favicon.svg", "image": DOM + "/img/og.jpg", "telephone": CONFIG["phone_raw"], "email": CONFIG["email"],
      "priceRange": "150000–6900000 UZS",
      "address": {"@type": "PostalAddress", "addressLocality": "Tashkent", "addressCountry": "UZ"},
      "areaServed": [{"@type": "City", "name": "Tashkent"}, {"@type": "Country", "name": "Uzbekistan"}],
      "sameAs": [f"https://t.me/{TG}"], "availableLanguage": ["uz", "ru", "en"],
      "hasOfferCatalog": {"@type": "OfferCatalog", "name": UI[lang]["services"], "itemListElement": [
         {"@type": "Offer", "itemOffered": {"@type": "Service", "name": SV[k][lang]["name"]}, "priceSpecification": {"@type": "PriceSpecification", "minPrice": PRICES[pk], "priceCurrency": "UZS"}}
         for k, s, i, pk, m in SERVICES]},
    }

def faq_schema(faq):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}

# ---------- ГЛАВНАЯ ----------
def hero_art(lang):
    q = {"uz": nu("toshkentda stomatologiya"), "ru": "стоматология ташкент", "en": "dentist tashkent"}[lang]
    top = {"uz": nu("Sizning saytingiz · 1-o'rin"), "ru": "Ваш сайт · 1 место", "en": "Your site · #1"}[lang]
    req = {"uz": nu("Yangi ariza!"), "ru": "Новая заявка!", "en": "New request!"}[lang]
    return f'''<div class="art" aria-hidden="true">
<svg class="tile" viewBox="0 0 200 200"><defs><pattern id="g" width="50" height="50" patternUnits="userSpaceOnUse"><path d="M25 2l6 17 17 6-17 6-6 17-6-17-17-6 17-6z" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="25" cy="25" r="4" fill="currentColor"/></pattern></defs><rect width="200" height="200" fill="url(#g)"/></svg>
<div class="win"><div class="bar"><i></i><i></i><i></i><span>google.com</span></div>
<div class="search"><svg viewBox="0 0 24 24" width="18"><circle cx="10" cy="10" r="6" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15 15l5 5" stroke="currentColor" stroke-width="2"/></svg><span class="typed" data-t="{E(q)}"></span></div>
<div class="res first"><b>{E(top)}</b><em>mijozbor.uz › …</em><div class="ln"></div><div class="ln s"></div><span class="star">★★★★★</span></div>
<div class="res"><div class="ln t"></div><div class="ln"></div><div class="ln s"></div></div>
<div class="res"><div class="ln t"></div><div class="ln s"></div></div></div>
<div class="phone"><div class="notch"></div><div class="msg">{icon("tg")}<div><b>{E(req)}</b><span>+998 9• ••• •• ••</span></div></div><div class="graph"><i style="height:30%"></i><i style="height:45%"></i><i style="height:40%"></i><i style="height:62%"></i><i style="height:78%"></i><i style="height:96%"></i></div></div>
<img class="heroimg" src="{{IMG}}img/hero.jpg" alt="" onerror="this.remove()">
</div>'''

def services_grid(lang, cur):
    u = UI[lang]
    cards = []
    for k, slug, _, pk, monthly in SERVICES:
        s = SV[k][lang]
        price = frm(lang, pk) + (u["month"] if pk in MONTHLY_KEYS else "")
        cards.append(f'''<a class="card sv" href="{rel(cur, page_path(lang, slug))}"><span class="cimg"><img src="{U(IMG[k], 640, 360)}" srcset="{U(IMG[k], 640, 360)} 1x, {U(IMG[k], 1280, 720)} 2x" alt="{E(s["name"])}" loading="lazy"></span>{icon(SV_ICON[k], "ic big")}<h3>{E(s["name"])}</h3><p>{E(s["short"])}</p><div class="pr">{E(price)}</div><span class="more">{E(u["more"])} →</span></a>''')
    return "".join(cards)

def price_table(lang):
    u = UI[lang]
    rows = []
    seen = set()
    for k, slug, _, pk, m in SERVICES:
        for label, key in SV[k][lang]["prices"]:
            if label in seen: continue
            seen.add(label)
            per = u["month"] if (key in MONTHLY_KEYS or (k == "ads" and label == SV[k][lang]["prices"][-1][0] and len(SV[k][lang]["prices"]) > 1)) else ""
            rows.append(f'<tr><td>{E(label)}</td><td class="num">{E(frm(lang, key))}{E(per)}</td></tr>')
    head_ = {"uz": nu("Xizmat|Narx"), "ru": "Услуга|Цена", "en": "Service|Price"}[lang].split("|")
    return f'<table class="ptab"><thead><tr><th>{E(head_[0])}</th><th class="num">{E(head_[1])}</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'

def demo_cards(lang, cur):
    u, r = UI[lang], RD[lang]
    out = []
    for d in DEMOS:
        href = rel(cur, f"demo/{d['slug']}/")
        ph = PHOTOS[d["slug"]]
        bul = "".join(f'<li>{icon("check")}{E(x)}</li>' for x in BUL[d["slug"]][lang])
        save = fmt(d["old"] - d["new"], lang)
        out.append(f'''<article class="rd" style="--c1:{d['c1']};--c2:{d['c2']};--c3:{d['c3']}">
<a class="rdpic" href="{href}"><img class="m" src="{U(ph[0], 900, 640)}" alt="{E(d['name'][lang])}" loading="lazy"><img class="s" src="{U(ph[1], 400, 300)}" alt="" loading="lazy">
<span class="rdbrand">{E(D[d['slug']]['brand'])}</span><span class="rdoff">−50%</span><span class="rdlive">{E(r["live"])} ↗</span></a>
<div class="rdbody"><small>{E(d['kind'][lang])}</small><h3>{E(d['name'][lang])}</h3><ul>{bul}</ul>
<div class="rdprice"><s>{E(fmt(d['old'], lang))}</s><b>{E(fmt(d['new'], lang))}</b><em>{E(r["save"])}: {E(save)}</em></div>
<p class="rdmeta">⚡ {E(r["days"])} · {E(r["until"])}</p>
<div class="rdact"><a class="btn" href="#lead" data-pick="{E(u['f_opts'][5])} — {E(d['name'][lang])}">{E(u['buy'])}</a><a class="btn ghost" href="{href}">{E(u['look'])}</a></div></div></article>''')
    perks = "".join(f'<span>{icon("check")}{E(p)}</span>' for p in r["perks"])
    return f'''<div class="rdwrap"><button class="rdnav prev" aria-label="{E(r["prev"])}">←</button><div class="rdtrack">{"".join(out)}</div><button class="rdnav next" aria-label="{E(r["next"])}">→</button></div>
<div class="rdperks"><b>{E(r["perks_t"])}</b>{perks}</div>'''

def urgent_band(lang):
    g = URG[lang]
    pts = "".join(f'<li>{icon("check")}{E(p)}</li>' for p in g["pts"])
    msg = re.sub(r"\s", "%20", html.escape(g["msg"], quote=True))
    bolt = '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M36 4 10 36h18l-4 24 26-34H32z" fill="currentColor"/></svg>'
    return f'''<section class="band urgent"><div class="wrap urgin"><div class="ubolt">{bolt}<span>24h</span></div>
<div><h2 class="rv">{E(g["t"])}</h2><p class="lead-p rv">{E(g["p"])}</p><ul class="upts">{pts}</ul>
<a class="btn big" href="https://t.me/{TG}?text={msg}">{icon("tg")} {E(g["btn"])}</a></div></div></section>'''

def build_home(lang):
    h, u = HOME[lang], UI[lang]
    cur = page_path(lang)
    schema = {"@context": "https://schema.org", "@graph": [org_schema(lang),
              {"@type": "WebSite", "url": abs_url(cur), "name": CONFIG["brand"], "inLanguage": lang},
              faq_schema(h["faq"])]}
    pains = "".join(f'''<div class="pain" tabindex="0"><div class="pin"><div class="pf"><span class="pico">{icon("pain" + str(i+1), "ic big")}</span><h3>{E(t)}</h3><span class="pflip">{E(W[lang]["flip"])}</span></div><div class="pb"><span class="pico ok">{icon("check", "ic big")}</span><p>{E(d)}</p><a href="#lead">{E(UI[lang]["cta"])} →</a></div></div></div>''' for i, (_, t, d) in enumerate(h["pains"]))
    how = "".join(f'<li><span class="hn">{n}</span><h3>{E(t)}</h3><p>{E(d)}</p></li>' for n, t, d in h["how"])
    why = "".join(f'<div class="bt bt{i+1}"><span class="big">{E(W[lang]["why_big"][i])}<small>{E(W[lang]["why_cap"][i])}</small></span><h3>{E(t)}</h3><p>{E(d)}</p></div>' for i, (t, d) in enumerate(h["why"]))
    cmp_head = "".join(f'<th{" class=us" if i == 3 else ""}>{E(c)}</th>' for i, c in enumerate(h["cmp_cols"]))
    cmp_rows = "".join("<tr>" + "".join(f'<td{" class=us" if i == 3 else ""}>{E(c)}</td>' for i, c in enumerate(r)) + "</tr>" for r in h["cmp_rows"])
    steps = "".join(f'<li><span class="tld"><b>{i+1}</b></span><span class="tlt">{E(W[lang]["st_time"][i])}</span><h3>{E(t)}</h3><p>{E(d)}</p></li>' for i, (t, d) in enumerate(h["steps"]))
    faq = "".join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in h["faq"])
    chips = "".join(f'<span>{icon("check")}{E(c)}</span>' for c in h["chips"])
    stats = "".join(f'<div><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in h["stats"])
    art = hero_art(lang).replace("{IMG}", "../" * cur.count("/"))
    w = W[lang]
    marq = "".join(f'<span>{E(x)}</span><i>✦</i>' for x in w["marq"])
    stb = "".join(f'<div class="rv"><b>{E(a)}</b><span>{E(c)}</span></div>' for a, c in w["st_b"])
    body = f'''<body>
{promo_bar(lang, cur)}
{header(lang, "", cur)}
<main>
<section class="hero band"><div class="wrap heroin">
<div class="htext"><h1>{h["h1"]}</h1><p class="lead-p">{E(h["lead"])}</p>
<div class="chips">{chips}</div>
<div class="hbtn"><a class="btn big" href="#lead">{E(u["cta"])}</a><a class="btn big ghost" href="https://t.me/{TG}">{icon("tg")} {E(u["cta_tg"])}</a></div></div>
{art}
</div><div class="wrap stats">{stats}</div>
<a class="scrolldown" href="#studio" aria-label="↓"><i></i></a></section>

<div class="marq" aria-hidden="true"><div class="mtrack"><div class="mg">{marq}{marq}</div><div class="mg">{marq}{marq}</div></div></div>

<section class="band studio" id="studio"><div class="wrap stwrap">
<div class="stpics rv"><img class="p1" src="{U(IMG["team2"], 900, 1100)}" alt="" loading="lazy"><img class="p2" src="{U(IMG["work"], 700, 500)}" alt="" loading="lazy">
<span class="fb fb1">{icon("chart")}<b>{E(w["badge1"])}</b></span><span class="fb fb2">{icon("tg")}<b>{E(w["badge2"])}</b></span></div>
<div class="sttext"><span class="tag2 rv">{E(w["st_tag"])}</span><h2 class="rv">{E(w["st_t"])}</h2><p class="lead-p rv">{E(w["st_p"])}</p>
<div class="stnums">{stb}</div><a class="btn big rv" href="#lead">{E(u["cta"])} →</a></div></div></section>

<section class="band pains"><div class="wrap"><h2>{E(h["pain_t"])}</h2><div class="grid4">{pains}</div></div></section>

<section class="band" id="services"><div class="wrap"><h2>{E(h["serv_t"])}</h2><p class="sub">{E(h["serv_sub"])}</p><div class="grid3">{services_grid(lang, cur)}</div></div></section>

{arrow(w["ar1"], "l")}
<section class="band blue" id="how"><div class="wrap"><h2>{E(h["how_t"])}</h2><ol class="how">{how}</ol></div></section>

<div class="arrowband">{arrow(w["ar2"], "r")}</div>
<section class="band ready" id="ready"><div class="wrap">
<div class="rhead"><div><span class="tag">{E(u["promo_badge"].replace("🎄 ", ""))}</span><h2>{E(RD[lang]["t"])}</h2><p class="sub">{E(h["promo_sub"])}</p></div>
<div class="cdbox"><small>{E(u["promo_left"])}</small><div class="cd big" data-end="{CONFIG["promo_end"]}" data-l="{E(u['d'])}|{E(u['h'])}|{E(u['m'])}|{E(u['s'])}"></div></div></div>
{demo_cards(lang, cur)}</div></section>
{urgent_band(lang)}
<section class="band" id="prices"><div class="wrap pricewrap"><div><h2>{E(u["price_title"])}</h2><p class="sub">{E(h["faq"][0][1])}</p><a class="btn" href="#lead">{E(u["cta"])}</a></div>{price_table(lang)}</div></section>

<section class="band soft whyb"><div class="wrap"><h2>{E(h["why_t"])}</h2><div class="bento" style="--ph:url('{U(IMG["hero"], 900, 700)}')">{why}</div></div></section>

<section class="band"><div class="wrap"><h2>{E(h["cmp_t"])}</h2><div class="scroll"><table class="cmp stack"><thead><tr>{cmp_head}</tr></thead><tbody>{cmp_rows}</tbody></table></div></div></section>

<section class="band tlband"><div class="wrap"><h2>{E(u["steps_title"])}</h2><div class="tl"><div class="tlline"><i></i></div><ol class="tlsteps">{steps}</ol></div><div class="tlcta"><a class="btn big" href="#lead">{E(W[lang]["st_now"])} →</a></div></div></section>

<section class="band" id="faq"><div class="wrap faqwrap"><h2>{E(u["faq"])}</h2><div class="faq">{faq}</div></div></section>
<div class="arrowband">{arrow(w["ar3"], "l")}</div>
{lead_form(lang)}
</main>
{footer(lang, cur)}'''
    write(cur, head(lang, "", h["title"], h["desc"], cur, schema) + body)

# ---------- СТРАНИЦЫ УСЛУГ ----------
def build_service(lang, k, slug, pk):
    s, u = SV[k][lang], UI[lang]
    cur = page_path(lang, slug)
    crumbs = [(u["home"], abs_url(page_path(lang))), (s["name"], abs_url(cur))]
    schema = {"@context": "https://schema.org", "@graph": [org_schema(lang),
      {"@type": "Service", "name": s["name"], "description": s["desc"], "provider": {"@id": DOM + "/#org"}, "areaServed": "Tashkent, Uzbekistan",
       "offers": {"@type": "Offer", "price": PRICES[pk], "priceCurrency": "UZS"}},
      {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": url} for i, (n, url) in enumerate(crumbs)]},
      faq_schema(s["faq"])]}
    who = "".join(f'<li>{icon("check")}{E(x)}</li>' for x in s["who"])
    get = "".join(f'<li>{icon("check")}{E(x)}</li>' for x in s["get"])
    prices = "".join(f'<div class="pcard"><span>{E(l)}</span><b>{E(frm(lang, key))}{E(u["month"] if key in MONTHLY_KEYS else "")}</b></div>' for l, key in s["prices"])
    steps = "".join(f'<li><h3>{E(t)}</h3><p>{E(d)}</p></li>' for t, d in HOME[lang]["steps"])
    faq = "".join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in s["faq"])
    others = "".join(f'<a class="chip" href="{rel(cur, page_path(lang, sl))}">{E(SV[kk][lang]["name"])}</a>' for kk, sl, *_ in SERVICES if kk != k)
    body = f'''<body>
{promo_bar(lang, cur)}
{header(lang, slug, cur)}
<main>
<section class="band shero"><div class="wrap">
<nav class="crumbs"><a href="{rel(cur, page_path(lang))}">{E(u["home"])}</a> / <span>{E(s["name"])}</span></nav>
<div class="sgrid"><div><h1>{E(s["h1"])}</h1><p class="lead-p">{E(s["intro"])}</p>
<div class="hbtn"><a class="btn big" href="#lead">{E(u["cta"])}</a><a class="btn big ghost" href="https://t.me/{TG}">{icon("tg")} {E(u["cta_tg"])}</a></div></div>
<div class="sicon">{icon(SV_ICON[k], "ic huge")}<div class="pcards">{prices}</div></div></div></div></section>
<section class="band"><div class="wrap two"><div><h2>{E(u["get"])}</h2><ul class="ticks">{get}</ul></div><div><h2>{E(u["who"])}</h2><ul class="ticks">{who}</ul></div></div></section>
<section class="band blue"><div class="wrap"><h2>{E(u["steps_title"])}</h2><ol class="steps light">{steps}</ol></div></section>
<section class="band"><div class="wrap faqwrap"><h2>{E(u["faq"])}</h2><div class="faq">{faq}</div></div></section>
<section class="band soft"><div class="wrap"><h2>{E(RD[lang]["t"])}</h2>{demo_cards(lang, cur)}<div class="others">{others}</div></div></section>
{lead_form(lang)}
</main>
{footer(lang, cur)}'''
    write(cur, head(lang, slug, s["title"], s["desc"], cur, schema) + body)

# ---------- ДЕМО-САЙТЫ ----------
def demo_extra(slug, x, t, cur):
    e = X[slug]; k = e["kind"]
    unit = x["unit"]
    def ds(o): return f'data-uz="{E(o["uz"])}" data-ru="{E(o["ru"])}"'
    head = f'<h2>{t(e["title"])}</h2><p class="dxsub">{t(e["sub"])}</p>'
    if k == "menu":
        tabs = "".join(f'<button class="tab{" on" if i == 0 else ""}" data-tab="{i}">{t(tb)}</button>' for i, tb in enumerate(e["tabs"]))
        cards = "".join(f'''<article class="dish" data-tab="{tb}" data-price="{pr}" {ds(nm)}><img src="{U(ph, 600, 420)}" alt="" loading="lazy"><div><h3>{t(nm)}</h3><b>{pr:,} {t(unit)}</b><button class="add">+ {t(e["add"])}</button></div></article>'''.replace(",", " ") if False else f'''<article class="dish" data-tab="{tb}" data-price="{pr}" {ds(nm)}><img src="{U(ph, 600, 420)}" alt="" loading="lazy"><div><h3>{t(nm)}</h3><b>{format(pr, ",").replace(",", " ")} {t(unit)}</b><button class="add">+ {t(e["add"])}</button></div></article>''' for tb, nm, pr, ph in e["dishes"])
        body = f'''<div class="tabs">{tabs}</div><div class="dishes">{cards}</div>
<button class="cartfab" hidden><svg viewBox="0 0 24 24" width="22" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 4h2l2.5 11h10L20 7H6.5"/><circle cx="9" cy="19" r="1.5"/><circle cx="17" cy="19" r="1.5"/></svg><b class="cnt">0</b><span class="tot">0</span> {t(unit)}</button>
<div class="drawer" hidden><div class="dwbox"><button class="dwx" aria-label="x">×</button><h3>{t(e["cart"])}</h3><ul class="cartlist" {ds(e["empty"])}></ul><div class="dwtot"><span>Σ</span><b><span class="tot">0</span> {t(unit)}</b></div><button class="dbtn order">{t(e["order"])}</button><p class="ok" hidden>{t(e["done"])}</p></div></div>'''
    elif k == "booking":
        staff = "".join(f'<div class="stf"><span class="av">{a}</span><b>{t(n)}</b><small>{t(r)}</small></div>' for a, n, r in e["staff"])
        svc = "".join(f'<button class="chip" {ds(n)}>{t(n)}</button>' for n, p in x["items"])
        gal = ""
        if e.get("gallery"):
            gal = f'<h2 class="gt">{t(e["gallery_t"])}</h2><div class="gal">' + "".join(f'<img src="{U(p, 500, 500)}" alt="" loading="lazy">' for p in e["gallery"]) + "</div>"
        st = e["steps"]
        body = f'''<h3 class="stt">{t(e["staff_t"])}</h3><div class="staff">{staff}</div>
<div class="bk"><ol class="bksteps">{"".join(f"<li>{t(s)}</li>" for s in st)}</ol>
<div class="bkp" data-step="0"><div class="chips">{svc}</div></div>
<div class="bkp" data-step="1" hidden><div class="chips days"></div></div>
<div class="bkp" data-step="2" hidden><div class="slots" {ds(e["busy"])}></div></div>
<form class="bkp" data-step="3" hidden onsubmit="event.preventDefault();this.hidden=true;this.parentNode.querySelector('.ok').hidden=false"><p class="bksum"></p><input required placeholder="Ism / Имя"><input required type="tel" placeholder="+998"><button class="dbtn">{t(e["btn"])}</button></form>
<p class="ok" hidden>✓ {t(e["done"])}</p></div>{gal}'''
    elif k == "calc":
        unit = {"uz": "söm", "ru": "сум"}
        types = "".join(f'<label class="rad"><input type="radio" name="rt" value="{p}" data-k="{kk}" {"checked" if i == 0 else ""}><span>{t(n)}<small>{format(p, ",").replace(",", " ")} {t(unit)}/m²</small></span></label>' for i, (n, p, kk) in enumerate(e["types"]))
        ex = "".join(f'<label class="chk"><input type="checkbox" value="{p}"><span>{t(n)} +{format(p, ",").replace(",", " ")}/m²</span></label>' for n, p in e["extras"])
        body = f'''<div class="calc"><div class="cin"><label class="rng"><span>{t(e["area"])}: <b class="av2">60</b> m²</span><input type="range" min="20" max="250" value="60" step="5"></label>
<h3>{t(e["type_t"])}</h3><div class="rads">{types}</div><h3>{t(e["extras_t"])}</h3><div class="chks">{ex}</div></div>
<div class="cout"><small>{t(e["total"])}</small><b class="ctot">0</b><span>{t(unit)}</span><div class="cdays"><small>{t(e["days"])}:</small> <b class="cd2">0</b> {t(e["dayw"])}</div>
<form onsubmit="event.preventDefault();this.hidden=true;this.nextElementSibling.hidden=false"><input required type="tel" placeholder="+998"><button class="dbtn">{t(e["btn"])}</button></form><p class="ok" hidden>✓ {t(e["done"])}</p></div></div>'''
    else:
        cats = "".join(f'<button class="tab{" on" if i == 0 else ""}" data-cat="{i}">{t(c)}</button>' for i, c in enumerate(e["cats"]))
        prods = "".join(f'''<article class="prod" data-cat="{c}" data-price="{pr}" {ds(nm)}><div class="pimg"><img src="{U(ph, 600, 750)}" alt="" loading="lazy"></div><h3>{t(nm)}</h3><b>{format(pr, ",").replace(",", " ")} {t(unit)}</b><div class="sz">{"".join(f'<button class="{"on" if s == "M" else ""}">{s}</button>' for s in e["sizes"])}</div><button class="dbtn add">{t(e["add"])}</button></article>''' for c, nm, pr, ph in e["products"])
        body = f'''<div class="tabs">{cats}</div><div class="prods">{prods}</div>
<button class="cartfab" hidden><svg viewBox="0 0 24 24" width="22" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 4h2l2.5 11h10L20 7H6.5"/><circle cx="9" cy="19" r="1.5"/><circle cx="17" cy="19" r="1.5"/></svg><b class="cnt">0</b><span class="tot">0</span> {t(unit)}</button>
<div class="drawer" hidden><div class="dwbox"><button class="dwx" aria-label="x">×</button><h3>{t(e["cart"])}</h3><div class="freebar" data-lim="500000" {ds(e["free"])} data-okuz="{E(e["freeok"]["uz"])}" data-okru="{E(e["freeok"]["ru"])}"><span></span><i><em></em></i></div><ul class="cartlist" {ds(e["empty"])}></ul><div class="dwtot"><span>Σ</span><b><span class="tot">0</span> {t(unit)}</b></div><div class="pays"><button class="dbtn order pay1">Payme</button><button class="dbtn order pay2">Click</button></div><p class="ok" hidden>{t(e["done"])}</p></div></div>'''
    return f'<section class="dx dx-{k}" id="feature">{head}{body}</section>'

def build_demo(d):
    x = D[d["slug"]]
    cur = f"demo/{d['slug']}/"
    hf, bf = x["font"]
    fonts = f'<link href="https://fonts.googleapis.com/css2?family={hf.replace(" ", "+")}:wght@500;700&family={bf.replace(" ", "+")}:wght@400;600;800&display=swap" rel="stylesheet">'
    def t(o): return f'<span lang="uz">{E(o["uz"])}</span><span lang="ru">{E(o["ru"])}</span>'
    feats = "".join(f'<div class="df"><b>{t(a)}</b><span>{t(b)}</span></div>' for a, b in x["feats"])
    items = "".join(f'<li><span>{t(n)}</span><i></i><b>{E(p)} {t(x["unit"])}</b></li>' for n, p in x["items"])
    slides = "".join(f'<img class="s s{i}" src="{U(pid, 1400)}" srcset="{SRCSET(pid)}" sizes="(max-width:860px) 100vw, 55vw" alt="" onerror="this.remove()">' for i, pid in enumerate(PHOTOS[d["slug"]], 1))
    fields = "".join(f'<label>{t(f)}<input></label>' for f in x["f"])
    back = rel(cur, page_path("uz"))
    ribbon = {"uz": nu(f"Bu — namuna sayt. Uni o'zingizga 50% chegirma bilan oling: {fmt(d['new'],'uz')}"), "ru": f"Это демо-сайт. Заберите его себе со скидкой 50%: {_fmt0(d['new'],'ru')}"}
    want = {"uz": nu("Shu saytni xohlayman"), "ru": "Хочу этот сайт"}
    msg = f"Salom! {d['name']['ru']} demo-saytini 50% chegirma bilan olmoqchiman / Хочу демо-сайт {d['name']['ru']} со скидкой 50%"
    tg_url = f"https://t.me/{TG}?text=" + re.sub(r"\s", "%20", html.escape(msg, quote=True))
    page = f'''<!DOCTYPE html><html lang="uz" class="L-uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(x["brand"])} — demo | MIJOZ BOR</title><meta name="robots" content="noindex,follow">
<link rel="icon" href="{rel(cur, 'favicon.svg')}" type="image/svg+xml"><link rel="apple-touch-icon" href="{rel(cur, 'img/apple-touch-icon.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{fonts}
<link rel="stylesheet" href="{rel(cur, 'demo.css')}?v={VER}">
<style>:root{{--c1:{d['c1']};--c2:{d['c2']};--c3:{d['c3']};--hf:"{hf}",Georgia,serif;--bf:"{bf}",system-ui,sans-serif}}</style></head>
<body class="d-{d['slug']}">
<div class="rib"><span>{t(ribbon)}</span><a href="{tg_url}">{t(want)}</a><a class="rb" href="{back}">← MIJOZ BOR</a></div>
<header class="dh"><b class="dl">{E(x["brand"])}</b><nav><a href="#list">{t(x["list_t"])}</a><a href="#book">{t(x["form_t"])}</a></nav>
<div class="lsw"><button data-l="uz">UZ</button><button data-l="ru">RU</button></div></header>
<section class="dhero"><div class="dtxt"><h1>{t(x["hero"])}</h1><p>{t(x["sub"])}</p><div class="db"><a class="dbtn" href="#book">{t(x["cta"])}</a><a class="dbtn o" href="#feature">{t(x["cta2"])}</a></div></div>
<div class="collage">{slides}<span class="dots"><i></i><i></i><i></i></span></div></section>
<section class="dfeats">{feats}</section>
{demo_extra(d["slug"], x, t, cur)}
<section class="dlist" id="list"><h2>{t(x["list_t"])}</h2><ul>{items}</ul></section>
<section class="dbook" id="book"><div><h2>{t(x["form_t"])}</h2><p>{t(x["addr"])}</p></div><form onsubmit="event.preventDefault();this.querySelector('.ok').hidden=false">{fields}<button class="dbtn" type="submit">{t(x["cta"])}</button><p class="ok" hidden>✓</p></form></section>
<footer class="dfoot">© 2026 {E(x["brand"])} · <a href="{back}">made by MIJOZ BOR</a></footer>
<script>{{const h=document.documentElement;let l='uz';try{{l=localStorage.getItem('dl')||'uz'}}catch(e){{}}const set=v=>{{h.className='L-'+v;h.lang=v;document.querySelectorAll('.lsw button').forEach(b=>b.classList.toggle('on',b.dataset.l===v));try{{localStorage.setItem('dl',v)}}catch(e){{}}}};set(l);document.querySelectorAll('.lsw button').forEach(b=>b.onclick=()=>set(b.dataset.l))}}</script>
<script src="{rel(cur, 'demo.js')}?v={VER}" defer></script>
</body></html>'''
    write(cur, page)

# ---------- запись ----------
_DATA = {}
def _datauri(name):
    if name not in _DATA:
        import base64, io
        from PIL import Image
        here = os.path.dirname(os.path.abspath(__file__))
        im = Image.open(os.path.join(here, "img", name)).convert("RGB")
        im.thumbnail((820, 820)); buf = io.BytesIO(); im.save(buf, "JPEG", quality=70, optimize=True)
        _DATA[name] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    return _DATA[name]
def write(path, text):
    if PREVIEW and path.endswith("/") or (PREVIEW and path == ""):
        text = re.sub(r'src="(?:\.\./)*img/([\w-]+\.jpg)"', lambda m: f'src="{_datauri(m.group(1))}"', text)
    p = os.path.join(OUT, path, "index.html") if (path == "" or path.endswith("/")) else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)

def sitemap():
    xs = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    slugs = [""] + [s[1] for s in SERVICES]
    for slug in slugs:
        for l in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{abs_url(page_path(a, slug))}"/>' for a in LANGS)
            alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{abs_url(page_path("uz", slug))}"/>'
            pr = "1.0" if not slug else "0.8"
            xs.append(f'<url><loc>{abs_url(page_path(l, slug))}</loc>{alts}<lastmod>2026-11-28</lastmod><changefreq>weekly</changefreq><priority>{pr}</priority></url>')
    xs.append("</urlset>")
    write("sitemap.xml", "\n".join(xs))
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /demo/\n\nSitemap: {DOM}/sitemap.xml\nHost: {DOM}\n")

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    for l in LANGS:
        build_home(l)
        for k, slug, _, pk, m in SERVICES:
            build_service(l, k, slug, pk)
    for d in DEMOS: build_demo(d)
    sitemap()
    here = os.path.dirname(os.path.abspath(__file__))
    for f in ("style.css", "main.js", "demo.css", "demo.js", "favicon.svg", "logo-mark.svg", ".htaccess"):
        src = os.path.join(here, "static", f)
        if os.path.exists(src): shutil.copy(src, os.path.join(OUT, f))
    imgs = os.path.join(here, "img")
    if os.path.isdir(imgs): shutil.copytree(imgs, os.path.join(OUT, "img"))
    from instrument import apply
    apply(OUT)
    n = sum(len(fs) for _, _, fs in os.walk(OUT))
    print("OK", OUT, n, "files")

main()
