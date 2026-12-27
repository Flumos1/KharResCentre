#!/usr/bin/env python3
"""Збирає статичний сайт у корінь репозиторію: українською в /, російською в /ru/, англійською в /en/.
Запуск: python3 src/build.py  (потрібен лише Python 3, segno для QR-коду необов'язковий)"""
import json, html, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from content import *
from people import STAFF
from works import WORKS, G
from news import FRESH, ARCHIVE
from articles import ARTICLES
PH = json.load(open(ROOT/"data/photos.json")); PA = json.load(open(ROOT/"data/pairs.json"))
CS = json.load(open(ROOT/"data/cases.json")); LG = json.load(open(ROOT/"data/legal.json"))
LANGS = ["uk", "ru", "en"]; SITE = "https://flumos1.github.io/KharResCentre/"
WK = {w["id"]: w for w in WORKS}; SK = {s["id"]: s for s in STAFF}
E = lambda s: html.escape(str(s), quote=True)

CLOCK = '<svg class="clock" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="46" fill="#fff" stroke="#1d1718" stroke-width="5"/>' + "".join(f'<path d="M50 {9 if i % 3 else 8}v{6 if i % 3 else 11}" stroke="#1d1718" stroke-width="{2 if i % 3 else 4}" transform="rotate({i * 30} 50 50)"/>' for i in range(12)) + '<path class="hh" d="M50 56V29" stroke="#1d1718" stroke-width="6" stroke-linecap="round"/><path class="hm" d="M50 60V16" stroke="#c8375a" stroke-width="4" stroke-linecap="round"/><circle cx="50" cy="50" r="5" fill="#d9a93a"/></svg>'

class Page:
    def __init__(s, lang, file):
        s.i = LANGS.index(lang); s.lang = lang; s.file = file; s.root = "" if lang == "uk" else "../"
    def t(s, x):
        if isinstance(x, dict): x = x[s.lang]
        elif isinstance(x, (tuple, list)): x = x[s.i]
        return E(x)
    def img(s, p, alt="", cls="", lazy=True, full=False):
        """p: 'photo/ID', 'ba/ID-after', 'img/NAME' або просто ID фото"""
        if "/" not in p: p = "photo/" + p
        size = ""
        if p.startswith("photo/"):
            w, h = PH[p[6:]]; size = f' width="{w}" height="{h}"'
            if not full: p = "photo/t/" + p[6:]
        elif p.startswith("ba/"):
            k, side = p[3:].rsplit("-", 1); w, h = PA[k][side[0]]; size = f' width="{w}" height="{h}"'
        return f'<img src="{s.root}assets/{p}.webp" alt="{E(alt)}"{size}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{" loading=lazy" if lazy else ""} decoding="async">'
    def ba(s, k, title, hero=False):
        p = PA[k]; b, a = s.t(U["before"]), s.t(U["after"]); lz = not hero
        if p["slider"]:
            w, h = p["a"]
            return (f'<div class="ba{" ba-hero" if hero else ""}" style="--w:{w};--h:{h}">' + s.img(f"ba/{k}-after", f"{title}, {U['after'][s.i]}", lazy=lz) + s.img(f"ba/{k}-before", f"{title}, {U['before'][s.i]}", "b", lazy=lz)
                + f'<span class="tag tb" aria-hidden="true">{b}</span><span class="tag ta" aria-hidden="true">{a}</span><span class="scale" aria-hidden="true"></span>' + (CLOCK if hero else "") + f'<input type="range" min="0" max="100" value="50" aria-label="{s.t(U["slide"])}: {E(title)}"></div>')
        return '<div class="two">' + "".join(f'<span>{s.img(f"ba/{k}-{x}", title + ", " + U[x][s.i])}<span class="tag" aria-hidden="true">{l}</span></span>' for x, l in (("before", b), ("after", a))) + "</div>"

def ext(u, label): return f'<a href="{E(u)}" rel="noopener">{label}</a>'
def date(d, i):
    y, m, dd = d.split("-")
    M = [("січня лютого березня квітня травня червня липня серпня вересня жовтня листопада грудня"), ("января февраля марта апреля мая июня июля августа сентября октября ноября декабря"), ("January February March April May June July August September October November December")][i].split()
    return f'<time datetime="{d}">{int(dd)} {M[int(m)-1]} {y}</time>'

def fl(p, *n): return "".join(f'<span class="fl f-{c}" aria-hidden="true"><img src="{p.root}assets/live/flower{k}.webp" alt="" loading="lazy"></span>' for c, k in zip("abc", n))

def lives(p):
    t = p.t; r = p.root; I = LIVE["it"]
    def f(k, src, extra="", tall=""):
        return f'<figure class="lv{tall}"><div class="lv-{k}"><img class="fb" src="{r}assets/{src}.webp" alt="" loading="lazy">{extra}</div><figcaption><b>{t(I[k][0])}</b>{t(I[k][1])}</figcaption></figure>'
    return f'''<section class="lives"><div class="wrap"><h2>{t(LIVE["h"])}</h2><p class="lead">{t(LIVE["p"])}</p><div class="lgrid">{f("shards", "live/megrel", f'<p class="cnt" aria-hidden="true"><b>52</b>{t(LIVE["cnt"])}</p>', " tall")}{f("land", "ba/krasovskyi-after")}{f("angel", "ba/tobias-after")}{f("gold", "photo/17618-003")}{f("chain", "live/chain")}</div></div></section>'''

def facade(p): return f'<div class="facade">{p.img("img/facade-night", ADDR[p.i])}<p class="fc"><a href="contacts.html">{p.t(LIVE["night"])}</a></p></div>'

def shell(p, title, desc, body, cls=""):
    t = p.t; r = p.root; cur = p.file.split("/")[-1].replace(".html", "")
    sec = "articles" if cur.startswith("article-") else cur
    link = lambda k, n: f'<a href="{k}.html"{" aria-current=page" if k == sec else ""}>{t(n)}</a>'
    names = dict(PAGES)
    langs = "".join(f'<a href="{r}{"" if l == "uk" else l + "/"}{cur}.html" hreflang="{l}" lang="{l}"{" aria-current=true" if l == p.lang else ""}>{n}</a>' for l, n in zip(LANGS, ("Укр", "Рус", "Eng")))
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{"" if l == "uk" else l + "/"}{cur}.html">' for l in LANGS)
    themes = "".join(f'<button type="button" data-t="{k}" aria-pressed="false">{t(U[k])}</button>' for k in ("light", "dark", "contrast"))
    mo = f'<button type="button" class="mo" data-on="{t(U["mo_on"])}" data-off="{t(U["mo_off"])}">{t(U["mo_off"])}</button>'
    ft = t(title); ft = ft if cur == "index" else f"{ft} | {t(SHORT)}"
    return f'''<!DOCTYPE html>
<html lang="{p.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{ft}</title>
<meta name="description" content="{t(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="color-scheme" content="light dark">
{alt}
<link rel="icon" href="{r}assets/img/icon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/font/piazzolla-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/font/fonts.css">
<link rel="stylesheet" href="{r}assets/style.css">
<script>try{{var T=localStorage.getItem("krc-theme");if(T)document.documentElement.dataset.theme=T}}catch(e){{}}</script>
</head>
<body class="{cls}">
<a class="skip" href="#main">{t(U["skip"])}</a>
<div class="demo"><p>{t(U["demo"])}</p><div class="langs">{langs}</div><div class="themes">{themes.replace(t(U["contrast"]), t(("Контрастна", "Контрастная", "Contrast")))}{mo}</div></div>
<header class="top">
<a class="brand" href="index.html"><img src="{r}assets/img/emblem.webp" alt="" width="172" height="172"><span>{t(SHORT)}</span></a>
<nav class="main" aria-label="{t(names["index"])}">{"".join(link(k, names[k]) for k in MAIN)}</nav>
<details class="all"><summary>{t(U["menu"])}</summary><div class="sheet">
<nav aria-label="{t(U["menu"])}">{"".join(link(k, n) for k, n in PAGES)}</nav>
<div class="set"><p>{t(U["theme"])}</p><div class="themes">{themes}{mo}</div><p>{t(U["lang"])}</p><div class="langs">{langs}</div></div>
</div></details>
</header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="zig" aria-hidden="true"></div>
<div class="wrap f3"><div><p class="fn">{t(ORG)}</p><p>{t(ADDR)}</p><p><a href="tel:+380577156057">(057) 715-60-57</a><br><a href="mailto:hf.restorer@gmail.com">hf.restorer@gmail.com</a></p></div>
<nav aria-label="{t(U["menu"])}">{"".join(link(k, n) for k, n in PAGES)}</nav>
<div><div class="themes">{themes}</div><div class="langs">{langs}</div><p class="sm">{t(TXT["foot"])}</p><p class="sm">{t(U["demo"])}</p></div></div>
</footer>
<script src="{r}assets/app.js" defer></script>
<script src="{r}assets/live.js" defer></script>
</body>
</html>'''

def head(p, title, lead): return f'<div class="wrap ph">{fl(p, *random.Random(p.file).choice([(1, 3, 5), (1, 2, 4), (1, 4, 3)]))}<h1>{p.t(title)}</h1><p class="lead">{p.t(lead)}</p></div>'
def srcs(p, L): return f'<p class="src">{p.t(U["sources"])}: ' + ", ".join(ext(u, E(n)) for n, u in L) + "</p>"

def work(p, w, h="h3"):
    who = ", ".join(f'<a href="team.html#{x}">{p.t(SK[x]["name"])}</a>' for x in w["who"])
    return f'''<article class="work{" small" if PA[w["id"]]["a"][0] < 330 else ""}" id="{w["id"]}" data-g="{w["g"]}">{p.ba(w["id"], w["title"][p.i])}
<{h}>{p.t(w["title"])}</{h}><p class="meta">{p.t(w["place"])}, {w["year"]}</p><p>{p.t(w["text"])}</p><p class="by">{who}. {ext(w["src"], p.t(U["source"]))}</p></article>'''

def newsitem(p, n, pic=True):
    im = p.img(n["pic"]) if pic and n["pic"] else ""
    al = f' <a href="gallery.html#a-{n["album"]}">{p.t(U["photos"])}</a>' if n["album"] else ""
    return f'<article class="news{" np" if im else ""}">{im}<div><p class="meta">{date(n["d"], p.i)}, {E(n["src"]) if n["src"] != "ННДРЦУ" else p.t(("Національний центр", "Национальный центр", "National Centre"))}</p><h3>{ext(n["u"], p.t(n["t"]))}</h3><p>{p.t(n["s"])}{al}</p></div></article>'

def artcard(p, a):
    return f'<a class="art" href="article-{a["slug"]}.html">{p.img(a["pic"])}<span class="h">{p.t(a["t"])}</span><span>{p.t(a["s"])}</span><span class="meta">{a["min"]} {p.t(U["min"])}</span></a>'

def filt(p, items, name):
    return f'<div class="filt" role="group" data-filter="{name}"><button type="button" data-v="" aria-pressed="true">{p.t(U["allg"])}</button>' + "".join(f'<button type="button" data-v="{k}" aria-pressed="false">{p.t(n)}</button>' for k, n in items) + "</div>"

MQ1 = ["fb1-20", "12565-003", "fb1-01", "7493-003", "fb1-26", "17618-005", "fb2-36", "7394-002", "fb1-25", "20562-004", "fb1-12", "16847-020"]
MQ2 = ["fb1-16", "7345-004", "fb1-38", "fb1-06", "19249-005", "12565-001", "fb1-33", "7493-006", "23708-003", "fb1-19", "3160-018", "fb1-27"]
def mq(p, L): x = "".join(p.img(k) for k in L); return f"<div>{x}{x}</div>"

def index(p):
    t = p.t; H = HOME
    face = [s for s in STAFF if s["portrait"]]
    return f'''<section class="hero">{p.ba("carpet", H["cap"][p.i], True)}
<div class="wrap hg"><h1>{t(H["h1"])}</h1><div><p class="lead">{t(H["lead"])}</p><p class="btns"><a class="btn" href="services.html">{t(H["b1"])}</a><a class="btn ghost" href="partners.html">{t(H["b2"])}</a></p><p class="sm">{t(H["cap"])}</p></div></div></section>
<section class="wrap sec">{fl(p, 2, 3, 5)}<h2>{t(H["workh"])}</h2><div class="trio">{"".join(work(p, WK[k]) for k in ("tobias", "zalizniak", "lady"))}</div><p><a class="more" href="works.html">{t(U["see"])}</a></p></section>
{lives(p)}
<section class="band dark"><div class="split"><div class="pic">{p.img("fb1-07", H["resh"][p.i], full=True)}</div><div class="tx"><h2>{t(H["resh"])}</h2><p class="lead">{t(H["resp"])}</p><p><a class="btn" href="rescue.html">{t(H["resb"])}</a></p></div></div></section>
<section class="wrap sec">{fl(p, 5, 4)}<h2>{t(H["mat"])}</h2><div class="mats">{"".join(f'<a href="works.html#g-{k}" class="mat">{p.img(im, n[p.i])}<span>{t(n)}</span></a>' for k, im, n in MATS)}</div></section>
<section class="band tint"><div class="wrap sec teamt"><div><h2>{t(H["teamh"])}</h2><p class="lead">{t(H["teamp"])}</p><p><a class="btn" href="team.html">{t(H["teamb"])}</a></p></div><ul class="faces">{"".join(f'<li><a href="team.html#{s["id"]}"><img src="{p.root}assets/img/p-{s["portrait"]}.webp" alt="" width="112" height="112" loading="lazy"><span>{t(s["name"])}</span></a></li>' for s in face)}</ul></div></section>
<section class="wrap sec servt"><div><h2>{t(H["servh"])}</h2><p class="lead">{t(H["servp"])}</p><p><a class="btn" href="services.html">{t(H["servb"])}</a></p></div><ul class="plist">{"".join(f'<li><a href="services.html#c{c["id"]}">{t(c["title"])}</a><b>{t(c["display"])}</b></li>' for c in CS["cases"] if c["id"] in (1, 8, 11, 14, 19, 39))}</ul></section>
<section class="wrap sec">{fl(p, 4, 2, 3)}<h2>{t(H["newsh"])}</h2><div class="n3">{"".join(newsitem(p, n) for n in FRESH if n["pic"])[:99999]}</div><p><a class="more" href="news.html">{t(U["all_news"])}</a></p></section>
<section class="wrap sec">{fl(p, 3, 5, 2)}<h2>{t(H["arth"])}</h2><div class="arts">{"".join(artcard(p, a) for a in ARTICLES)}</div></section>
<section class="sec"><h2 class="wrap">{t(H["galh"])}</h2><a class="mq" href="gallery.html" aria-label="{t(H["galb"])}">{mq(p, MQ1)}{mq(p, MQ2)}</a><p class="wrap"><a class="btn" href="gallery.html">{t(H["galb"])}</a></p></section>
{facade(p)}'''

def about(p):
    t = p.t; A = ABOUT
    return head(p, ORG, A["lead"]) + f'''<div class="wrap facts">{"".join(f"<p><b>{t(a)}</b>{t(b)}</p>" for a, b in A["facts"])}</div>
{"".join(f'<section class="split wrap sec{" rev" if i % 2 else ""}"><div class="pic">{p.img(im, h[p.i], full=True)}</div><div class="tx"><h2>{t(h)}</h2><p>{t(x)}</p></div></section>' for i, (h, x, im) in enumerate(A["secs"]))}
<section class="wrap sec"><h2>{t(A["geoh"])}</h2><p class="geo">{t(A["geo"])}</p>{srcs(p, A["src"])}</section>'''

def team(p):
    t = p.t; o = ""
    for s in STAFF:
        prs = s["pairs"]; im = p.img(f"ba/{prs[0]}-after", WK[prs[0]]["title"][p.i] if prs[0] in WK else "") if prs else (p.img(s["pic"], "") if s["pic"] else '<div class="hatch"></div>')
        por = f'<img class="por" src="{p.root}assets/img/p-{s["portrait"]}.webp" alt="{t(s["name"])}" width="112" height="112" loading="lazy">' if s["portrait"] else ""
        spec = "".join(f"<li><b>{t(a)}</b>, {t(b)}</li>" for a, b in s["spec"])
        o += f'''<article class="card" id="{s["id"]}" data-g="{s["group"]}"><div class="cp">{im}</div>{por}<h2>{t(s["name"])}</h2><p class="meta">{t(s["role"])}</p>{f'<ul class="spec">{spec}</ul>' if spec else ""}<p>{t(s["about"])}</p>
<details><summary>{t(U["works"])}: {len(s["works"])}</summary><ul>{"".join(f"<li>{t(w)}</li>" for w in s["works"])}</ul></details>
{f'<p class="by">{t(U["see"])}: ' + ", ".join(f'<a href="works.html#{k}">{t(WK[k]["title"])}</a>' for k in prs) + "</p>" if prs else ""}<p class="src">{t(U["sources"])}: {", ".join(ext(u, str(n + 1)) for n, u in enumerate(s["src"]))}</p></article>'''
    return head(p, dict(PAGES)["team"], TXT["team"]) + f'<div class="wrap">{filt(p, G.items(), "team")}<div class="cards" data-list="team">{o}</div><p class="note">{t(U["cat19"])}</p></div>'

def works(p):
    return head(p, dict(PAGES)["works"], TXT["works"]) + f'<div class="wrap">{filt(p, [(k, n) for k, n in G.items() if any(w["g"] == k for w in WORKS)], "works")}<div class="wgrid" data-list="works">{"".join(work(p, w, "h2") for w in WORKS)}</div></div>'

def rescue(p):
    t = p.t; o = ""
    for d, h, x, pics, u, al in RESCUE["ev"]:
        o += f'<section class="ev wrap"><div class="tx"><p class="when">{t(d)}</p><h2>{t(h)}</h2><p>{t(x)}</p><p class="src">{ext(u, t(U["source"]))}. <a href="gallery.html#a-{al}">{t(U["photos"])}</a></p></div><div class="ph4"><span class="kb">{p.img(pics[0], h[p.i], full=True)}</span>{"".join(p.img(k, h[p.i]) for k in pics[1:])}</div></section>'
    return head(p, dict(PAGES)["rescue"], RESCUE["lead"]) + o + f'<section class="wrap sec"><h2>{t(RESCUE["thanksh"])}</h2><p class="lead">{t(RESCUE["thanks"])}</p><p><a class="btn" href="partners.html">{t(HOME["b2"])}</a></p></section>'

def science(p):
    t = p.t; S = SCI
    pubs = "".join(f'<li><span class="y">{x["y"]}</span><div lang="{"ru" if x["y"] == "2011" else "uk"}"><b>{ext(x["u"], E(x["t"])) if x["u"] else E(x["t"])}</b><p>{E(x["a"])}</p><p class="meta">{E(x["w"])}</p></div></li>' for x in PUBS)
    return head(p, dict(PAGES)["science"], S["lead"]) + f'''<section class="wrap sec"><h2>{t(S["valh"])}</h2><div class="n3 val">{"".join(f"<div><h3>{t(h)}</h3><p>{t(x)}</p></div>" for h, x in S["val"])}</div></section>
<section class="wrap sec"><h2>{t(S["pubh"])}</h2><ol class="pubs">{pubs}</ol></section>
<section class="band tint"><div class="wrap sec"><h2>{t(S["exh"])}</h2><p class="lead">{t(S["exp"])}</p><ol class="exh">{"".join(f'<li><span class="y">{y}</span>{t(n)}</li>' for y, n in EXHIB)}</ol><p><a class="more" href="gallery.html#a-6220">{t(U["photos"])}</a></p></div></section>'''

def news(p):
    return head(p, dict(PAGES)["news"], TXT["news"]) + f'<div class="wrap nlist">{"".join(newsitem(p, n) for n in FRESH)}</div><section class="wrap sec"><h2>{p.t(TXT["arch"])}</h2><div class="nlist">{"".join(newsitem(p, n) for n in ARCHIVE)}</div></section>'

def articles(p): return head(p, dict(PAGES)["articles"], TXT["articles"]) + f'<div class="wrap arts big">{"".join(artcard(p, a) for a in ARTICLES)}</div>'

def article(p, a):
    t = p.t; o = ""
    for k, x in a["b"]:
        o += f"<ul>{''.join(f'<li>{t(y)}</li>' for y in x)}</ul>" if k == "ul" else f'<{"h2" if k == "h" else "p"}>{t(x)}</{"h2" if k == "h" else "p"}>'
    media = p.ba(a["pair"], WK[a["pair"]]["title"][p.i]) if a["pair"] else p.img(a["pic"], "", lazy=False, full=True)
    rest = "".join(artcard(p, b) for b in ARTICLES if b is not a)
    return f'''<article class="wrap read"><h1>{t(a["t"])}</h1><p class="lead">{t(a["s"])}</p><div class="rm">{media}</div><div class="prose">{o}{srcs(p, a["src"])}<p><a class="btn" href="services.html">{t(HOME["b1"])}</a></p></div></article><section class="wrap sec"><h2>{t(HOME["arth"])}</h2><div class="arts">{rest}</div></section>'''

def gallery(p):
    t = p.t; o = ""; tot = 0; chips = []
    for id, n, y, u, L in ALB:
        L = L or [id]; ks = []
        for x in L: ks += [x] if x in PH else sorted(k for k in PH if k.startswith(x + "-"))
        tot += len(ks); chips.append((id, n, len(ks)))
        o += f'<section class="alb" id="a-{id}"><h2>{t(n)}</h2><p class="meta">{y + ". " if y else ""}{t(TXT["joint"]) + ". " if id in JOINT else ""}{ext(u, t(U["source"]))}</p><div class="th">' + "".join(f'<a href="{p.root}assets/photo/{k}.webp">{p.img(k, f"{n[p.i]}, {i}")}</a>' for i, k in enumerate(ks, 1)) + "</div></section>"
    assert tot == len(PH), (tot, len(PH))
    return head(p, dict(PAGES)["gallery"], TXT["gallery"]) + f'<div class="wrap"><nav class="chips" aria-label="{t(U["nof"])}">{"".join(f"<a href=#a-{i}>{t(n)} <span>{c}</span></a>" for i, n, c in chips)}</nav>{o}</div><dialog class="lb" aria-label="{t(U["photos"])}"><img alt=""><p></p><button class="x" type="button">{t(U["close"])}</button><button class="pv" type="button" aria-label="{t(U["prev"])}">‹</button><button class="nx" type="button" aria-label="{t(U["next"])}">›</button></dialog>'

def services(p):
    t = p.t; o = ""; PL = CS["price_labels"]
    for c in CS["cases"]:
        ex = c["example"]; ps = c["price_source"]
        rows = (f'<p><b>{t(U["example"])}:</b> {ext(ex["url"], t(ex["title"]))}</p>' if ex else "")
        why = (f'<p><b>{t(PL["calc"])}:</b> {t(c["calc"])}</p>' if c["calc"] else "") + (f'<p><b>{t(PL["analogy"])}:</b> {t(c["analogy"]["text"])} ' + ", ".join(ext(x["url"], t(x["title"])) for x in c["analogy"]["links"]) + "</p>" if c.get("analogy") else "") + (f'<p>{t(c["price_assumption"])}</p>' if c["price_assumption"] else "") + (f'<p><b>{t(PL["source"])}:</b> ' + ", ".join(ext(x["url"], t(x["title"])) for x in ps) + "</p>" if ps else "")
        o += f'''<article class="case" id="c{c["id"]}" data-g="{c["group"]}"><div class="ch"><h2>{t(c["title"])}</h2><p class="meta">{t(c["unit"])}</p></div><p class="pr"><b>{t(c["display"])}</b>{f"<span>{t(c['display_uah'])}</span>" if c["display_uah"] else ""}</p><div class="cx">{why}{rows}</div><button type="button" class="addb" data-n="{t(c["title"])}" data-off="{t(U["add"])}" data-on="{t(U["added"])}" aria-pressed="false">{t(U["add"])}</button></article>'''
    return head(p, dict(PAGES)["services"], TXT["services"]) + f'''<div class="wrap"><p class="note">{t(CS["disclaimer"])} {t(PL["uah"])}</p>{filt(p, [(g["id"], g["title"]) for g in CS["groups"]], "cases")}</div>
<div class="wrap sv"><div class="cases" data-list="cases">{o}</div>
<form class="req" id="request" data-t="{t(TXT["reqt"])}"><h2>{t(TXT["reqh"])}</h2><p class="sm">{t(TXT["reqp"])}</p><ul class="picked" data-none="{t(TXT["none"])}"><li>{t(TXT["none"])}</li></ul>
<label>{t(TXT["what"])}<input name="what" autocomplete="off"></label><label>{t(TXT["state"])}<textarea name="state" rows="3"></textarea></label><label>{t(TXT["goal"])}<input name="goal" autocomplete="off"></label>
<button class="btn" type="submit" data-ok="{t(U["copied"])}">{t(U["copy"])}</button><output></output><p class="sm"><a href="mailto:hf.restorer@gmail.com">hf.restorer@gmail.com</a>, <a href="tel:+380577156057">(057) 715-60-57</a><br><a href="legal.html">{t(dict(PAGES)["legal"])}</a></p></form></div>'''

def partners(p):
    t = p.t; S = PART
    return head(p, dict(PAGES)["partners"], S["lead"]) + f'''<div class="wrap pgrid">{"".join(f'<article>{p.img(im)}<h2>{t(h)}</h2><p>{t(x)}</p></article>' for h, x, im in S["cards"])}</div>
<section class="band dark"><div class="split"><div class="pic">{p.img("fb1-19", "", full=True)}</div><div class="tx"><h2>{t(S["prh"])}</h2><ul class="big">{"".join(f"<li>{t(x)}</li>" for x in S["pr"])}</ul><p>{t(S["how"])}</p><p class="btns"><a class="btn" href="contacts.html">{t(dict(PAGES)["contacts"])}</a><a class="btn ghost" href="services.html?g=partners">{t(S["cta"])}</a></p></div></div></section>'''

def legal(p):
    t = p.t; o = ""
    for s in LG["sections"]:
        b = f"<p>{t(s['text'])}</p>" if s.get("text") else "<ol>" + "".join(f"<li>{E(x)}</li>" for x in s["steps"][p.lang]) + "</ol>"
        ls = "".join(ext(u, "zakon.rada.gov.ua/" + u.split("/laws/show/")[-1].replace("%D0%BF", "п")) + " " for u in s.get("links") or [])
        o += f'<section id="l-{s["id"]}"><h2>{t(s["title"])}</h2>{b}{f"<p class=src>{ls}</p>" if ls else ""}</section>'
    d = ""
    for g in LG["document_groups"]:
        it = ""
        for x in (x for x in LG["documents"] if x["group"] == g["id"]):
            info = ", ".join(str(v) for v in (x.get("number") and "№ " + str(x["number"]), x.get("date")) if v)
            if x.get("file"): st = f'<a href="{p.root}{E(x["file"])}">{t(TXT["opendoc"])}</a>'
            elif x.get("url"): st = ext(x["url"], t(TXT["center"]))
            else: st = f'<span>{t(LG["placeholder"])}</span>'
            it += f'<li class="{"has" if x.get("file") or x.get("url") else "wait"}"><b>{t(x["title"])}</b>{f"<small>{info}</small>" if info and x.get("file") else ""}{st}</li>'
        d += f'<h3>{t(g["title"])}</h3><ul class="docs">{it}</ul>'
    return head(p, LG["tab"], LG["draft_label"]) + f'<div class="wrap lg"><div class="lt">{o}</div></div><section class="band tint" id="documents"><div class="wrap sec"><h2>{t(TXT["docs"])}</h2>{d}</div></section>'

def contacts(p):
    t = p.t; m = "https://www.openstreetmap.org/?mlat=49.99812&amp;mlon=36.23729#map=18/49.99812/36.23729"
    return head(p, dict(PAGES)["contacts"], TXT["contacts"]) + f'''<div class="wrap cts"><div class="vcard"><img src="{p.root}assets/img/emblem.webp" alt="" width="172" height="172"><div><p class="fn">{t(ORG)}</p><p>{t(TXT["head"])}: <a href="team.html#omelnyk">{t(STAFF[0]["name"])}</a></p><p class="tel"><a href="tel:+380577156057">(057) 715-60-57</a></p><p><a href="mailto:hf.restorer@gmail.com">hf.restorer@gmail.com</a></p><p>{t(ADDR)}</p></div><img class="qr" src="{p.root}assets/img/qr.svg" alt="{t(TXT["qr"])}" width="116" height="116"><i class="strip" aria-hidden="true"></i></div>
<div><p class="btns"><a class="btn" href="{p.root}assets/kharkiv-restoration.vcf" download>{t(TXT["vcf"])}</a><a class="btn ghost" href="{m}" rel="noopener">{t(TXT["map"])}</a></p><p>{t(HOURS)}</p><p>{ext(FB, "Facebook")}<br>{ext("http://restorer.kiev.ua/?page_id=256", "restorer.kiev.ua")}</p><p><b>{t(TXT["hq"])}</b><br>{t(TXT["hqa"])}<br><a href="tel:+380442345121">(044) 234-51-21</a>, <a href="mailto:restorer@i.ua">restorer@i.ua</a></p></div></div>
{facade(p)}'''

FN = dict(index=index, about=about, team=team, works=works, rescue=rescue, science=science, news=news, articles=articles, gallery=gallery, services=services, partners=partners, legal=legal, contacts=contacts)
def main():
    n = 0
    for l in LANGS:
        d = ROOT if l == "uk" else ROOT / l; d.mkdir(exist_ok=True)
        for k, name in PAGES:
            p = Page(l, k + ".html"); body = FN[k](p)
            desc = {"index": HOME["lead"], "about": ABOUT["lead"], "rescue": RESCUE["lead"], "science": SCI["lead"], "partners": PART["lead"], "legal": LG["draft_label"]}.get(k) or TXT[k]
            (d / p.file).write_text(shell(p, ORG if k == "index" else name, desc, body, "pg-" + k), "utf-8"); n += 1
        for a in ARTICLES:
            p = Page(l, f"article-{a['slug']}.html"); (d / p.file).write_text(shell(p, a["t"], a["s"], article(p, a), "pg-article"), "utf-8"); n += 1
    print(n, "pages")
if __name__ == "__main__": main()
