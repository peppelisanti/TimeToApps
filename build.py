#!/usr/bin/env python3
"""Time to Apps – static site generator. Usage: python3 build.py  → writes docs/ (GitHub Pages)."""
import hashlib, html, json, os, re, shutil
from pathlib import Path
from strings import *

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
DOMAIN = os.environ.get("SITE_URL", "https://timetoapps.app").rstrip("/")   # e.g. https://timetoapps.app (optional, for hreflang/canonical)
EMAIL = "support.timetoapps@gmail.com"
INSTAGRAM = "https://www.instagram.com/timetoapps.app/"
# Cloudflare Web Analytics (cookieless). JS snippet: the domain is DNS-only, so Cloudflare cannot inject it.
# Cache busting: the CSS URLs change whenever the file changes, so browsers never mix new pages with old CSS.
def V(name): return hashlib.md5((ROOT / "assets" / name).read_bytes()).hexdigest()[:8]
CF_BEACON = """<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{"token": "945b2dc9ff8a4fd398c6f74aa1a7d47d"}'></script>"""

# Languages the apps themselves are in (`langs` in APPS when an app has more). On the site's other languages the app
# page says the app opens in English (UI app_lang_note).
APP_LANGS = ["en", "it", "de", "fr", "es", "pt-BR", "pt-PT", "tr"]
# Time to Renovate 1.3.0 (fi, pl, cs) goes out on 4 January 2027: switch to True then (Renovate pages in fi/pl/cs
# without the "opens in English" note, and the languages sentence that names them, UI f2d_13).
RENOVATE_13 = True
# Store links: fill in when the apps are live. None → "coming soon" badge.
APPS = {
 "payday": dict(name="Time to Payday", langs=APP_LANGS + ["nl", "sv", "da", "no", "fi", "pl", "cs"], ios="https://apps.apple.com/us/app/time-to-payday-budget-planner/id6826845248", android=None, bg="#0F3A2E", fg="#fff", fg2="#C9DDD2", accent="#A6E08A", on_accent="#0F3A2E", action="#136B4A", letter="P"),
 "sub": dict(name="Time to Sub", langs=APP_LANGS + ["nl", "sv", "da", "no", "fi", "pl", "cs"], ios="https://apps.apple.com/us/app/time-to-sub-subscriptions/id6828753467", android=None, bg="#081B24", fg="#fff", fg2="#C3D6DD", accent="#F2986E", on_accent="#0D2E3F", action="#17668A", letter="S"),
 "restructure": dict(name="Time to Renovate", slug="renovate", langs=APP_LANGS + ["nl", "sv", "da", "no"] + (["fi", "pl", "cs"] if RENOVATE_13 else []), aliases=["restructure"], ios="https://apps.apple.com/us/app/time-to-renovate/id6830120549", android=None, bg="#151027", fg="#fff", fg2="#CFC8E8", accent="#F5C451", on_accent="#241C42", action="#4B3BA6", letter="R"),
 "event": dict(name="Time to Event", langs=APP_LANGS + ["nl", "sv", "da", "no", "fi", "pl", "cs"], ios="https://apps.apple.com/us/app/time-to-event-budget-guests/id6831532406", android="https://play.google.com/store/apps/details?id=com.giuseppelisanti.timetoevent", bg="#1B2A4A", fg="#fff", fg2="#C5CEE6", accent="#F26B5B", on_accent="#1B2A4A", action="#C8412F", letter="E"),
 # My Pizza Assistant: only its legal pages (reachable by URL), no card in the home page nor app page.
 # RankNRate: only its privacy page (reachable by URL), no card in the home page nor app page, no terms yet.
 "ranknrate": dict(name="RankNRate", listed=False, docs=("privacy",), ios=None, android=None, bg="#1E4D58", fg="#fff", fg2="#C5D6DB", accent="#F5A622", on_accent="#1A1A1A", action="#1E4D58", letter="R"),
 "pizza": dict(name="my pizza assistant", slug="my-pizza-assistant", listed=False, ios=None, android=None, bg="#1F3A2C", fg="#fff", fg2="#C9D9CF", accent="#2E8B57", on_accent="#FFFFFF", action="#C8321E", letter="M"),
}
E = html.escape

# Search and sharing: Open Graph locale per language, schema.org category per app (Google's MobileApplication types).
OG_LOCALE = {"en": "en_US", "it": "it_IT", "de": "de_DE", "fr": "fr_FR", "es": "es_ES", "pt-BR": "pt_BR", "pt-PT": "pt_PT",
             "nl": "nl_NL", "sv": "sv_SE", "da": "da_DK", "no": "nb_NO",
             "fi": "fi_FI", "pl": "pl_PL", "cs": "cs_CZ", "tr": "tr_TR"}
CATEGORY = {"payday": "FinanceApplication", "sub": "FinanceApplication", "restructure": "LifestyleApplication",
            "event": "LifestyleApplication"}

def itunes_id(k):
    """App Store id from the app's link ("…/id6828753467" → "6828753467"), None if not on the App Store yet."""
    m = re.search(r"/id(\d+)", APPS[k]["ios"] or "")
    return m.group(1) if m else None

def json_ld(data):
    # "</" can't close the script element: escape the slash.
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

def S(k):
    """URL folder of an app: its key unless it was renamed (`slug`). Assets, themes and content/legal keep the key."""
    return APPS[k].get("slug", k)

def rel(depth): return "../" * depth if depth else "./"

def img_lang(lang, name):
    """Folder of assets/img holding `name` for `lang`: the language's own, else English (new site languages have no
    store slides or captures until the app's listing makes them)."""
    return lang if (ROOT / "assets/img" / lang / name).exists() else "en"

def accessibility_file(k, lang):
    """content/accessibility/<key>.<lang>.html: the text of an app's accessibility page."""
    return ROOT / "content" / "accessibility" / f"{k}.{lang}.html"

def has_accessibility(k):
    """Only apps with an English accessibility text get the page (and the links to it)."""
    return accessibility_file(k, "en").exists()

def fmt_date(en, lang):
    m = re.match(r"(\d+) (\w+) (\d{4})", en)
    d, mon, y = m.groups()
    return DATEFMT[lang].format(d=d, m=MONTHS[lang][MONTHS["en"].index(mon)], y=y)

def lang_switcher(lang, tail, depth):
    items = ""
    for l in LANGS:
        cur = ' aria-current="true"' if l == lang else ""
        items += '<a href="%s%s/%s" hreflang="%s" lang="%s"%s>%s</a>' % (rel(depth), l, tail, l, l, cur, LANG_NAMES[l])
    return '<details class="langs"><summary aria-label="%s">%s</summary><div>%s</div></details>' % (E(UI[lang]["lang_label"]), LANG_NAMES[lang], items)

# Every page made with page() goes in sitemap.xml (its address, in the order written), unless `indexed=False`.
SITEMAP = {}

def page(lang, tail, depth, title, body, theme=None, desc=None, image="assets/img/logo-180.png", app_id=None, ld=None,
         indexed=True):
    """`image`: path under the site root for link previews; `app_id`: App Store id for the Smart App Banner on iOS;
    `ld`: schema.org data for search engines; `indexed=False`: left out of sitemap.xml (pages reachable only by URL).
    Pages written again under an old folder name (`aliases`) share the current `tail`, so they appear once."""
    if indexed: SITEMAP[tail] = True
    u = UI[lang]
    description = desc or u["desc_meta"]
    social = ""
    if DOMAIN:
        social = (f'<meta property="og:type" content="website"><meta property="og:site_name" content="Time to Apps">'
                  f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(description)}">'
                  f'<meta property="og:url" content="{DOMAIN}/{lang}/{tail}"><meta property="og:locale" content="{OG_LOCALE[lang]}">'
                  f'<meta property="og:image" content="{DOMAIN}/{image}"><meta name="twitter:card" content="summary">')
    if app_id: social += f'<meta name="apple-itunes-app" content="app-id={app_id}">'
    if ld: social += json_ld(ld)
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{DOMAIN}/{l}/{tail}">' for l in LANGS) if DOMAIN else ""
    if DOMAIN: alts += f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}/en/{tail}"><link rel="canonical" href="{DOMAIN}/{lang}/{tail}">'
    r = rel(depth)
    theme_attr = f' data-app="{theme}"' if theme else ""
    return f'''<!DOCTYPE html>
<html lang="{lang}"{theme_attr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{E(title)}</title>
<meta name="description" content="{E(description)}">
{alts}
{social}
<link rel="icon" href="{r}assets/img/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}assets/img/logo-180.png">
<link rel="stylesheet" href="{r}assets/legal.css?v={V('legal.css')}">
<link rel="stylesheet" href="{r}assets/site.css?v={V('site.css')}">
{CF_BEACON}
</head>
<body>
<div class="site">
<header class="top">
  <a class="brand" href="{r}{lang}/"><svg class="mark" viewBox="0 0 1024 1024" aria-hidden="true"><rect width="1024" height="1024" rx="230" fill="var(--s-dark)"/><g transform="translate(512 512) scale(1.08) translate(-512 -539)"> <rect x="232" y="212" width="560" height="96" rx="48" fill="var(--s-on-dark)"/> <rect x="367" y="212" width="10" height="96" fill="var(--s-dark)"/> <rect x="647" y="212" width="10" height="96" fill="var(--s-dark)"/> <rect x="464" y="212" width="96" height="600" rx="48" fill="var(--s-on-dark)"/> <circle cx="512" cy="812" r="78" fill="var(--s-dark)"/> <circle cx="512" cy="812" r="54" fill="#A6E08A"/></g></svg>Time to Apps</a>
  <nav>
    <a href="{r}{lang}/#apps">{E(u["nav_apps"])}</a>
    <a href="{r}{lang}/#why">{E(ABOUT[lang]["nav"])}</a>
    <a href="{r}{lang}/#legal">{E(u["nav_legal"])}</a>
    <a href="{r}{lang}/#contact">{E(u["nav_contact"])}</a>
    {lang_switcher(lang, tail, depth)}
  </nav>
</header>
{body}
<footer id="contact" class="foot">
  <span>© Giuseppe Lisanti</span>
  <span class="reach">
    <a href="mailto:{EMAIL}">{EMAIL}</a>
    <a class="ig" href="{INSTAGRAM}" target="_blank" rel="noopener" aria-label="Instagram @timetoapps.app" title="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.5" cy="6.5" r="1.25" fill="currentColor"/></svg></a>
  </span>
</footer>
</div>
</body>
</html>
'''

def store_buttons(lang, key):
    a, u = APPS[key], UI[lang]
    out = []
    if a["ios"]: out.append(f'<a class="btn solid" href="{a["ios"]}">{E(u["app_store"])}</a>')
    if a["android"]: out.append(f'<a class="btn ghost" href="{a["android"]}">{E(u["google_play"])}</a>')
    if a["ios"] and not a["android"]: out.append(f'<span class="btn ghost soon">{E(u["android_soon"])}</span>')
    if not out: out.append(f'<span class="btn ghost soon">{E(u["soon"])}</span>')
    return "".join(out)

def home(lang):
    u, depth, r = UI[lang], 1, "../"
    cards = ""
    for k, a in APPS.items():
        if not a.get("listed", True): continue
        tag, desc, _ = APPCOPY[k][lang]
        # The whole card links to the app page (stretched link); the store buttons sit above it.
        store = (f'<a class="btn solid cardstore" href="{a["ios"]}">{E(u["app_store"])}</a>' if a["ios"] else "")
        store += (f'<a class="btn ghost cardstore" href="{a["android"]}">{E(u["google_play"])}</a>' if a["android"] else "")
        store = store or f'<span class="cardsoon">{E(u["soon"])}</span>'
        cards += f'''<div class="appcard" style="--bg:{a["bg"]};--fg:{a["fg"]};--fg2:{a["fg2"]}">
  <div class="apphead"><img src="{r}assets/img/{k}-icon.png" alt="" width="64" height="64"><div><a class="appname cardlink" href="{S(k)}/">{a["name"]}</a><div class="apptag">{E(tag)}</div></div></div>
  <p>{E(desc)}</p>
  <div class="cardcta">{store}</div>
  <div class="device shot"><img src="{r}assets/img/{img_lang(lang, f"{k}-h1.jpg")}/{k}-h1.jpg" alt="" loading="lazy"></div>
</div>'''
    legal = ""
    for k, a in APPS.items():
        if not a.get("listed", True): continue
        acc = (f'<a href="{S(k)}/accessibility/" style="color:{a["action"]}">{E(u["accessibility"])}</a>'
               if has_accessibility(k) else "")
        legal += f'<div><strong>{a["name"]}</strong><a href="{S(k)}/privacy/" style="color:{a["action"]}">{E(u["privacy"])}</a><a href="{S(k)}/terms/" style="color:{a["action"]}">{E(u["terms"])}</a>{acc}</div>'
    # The eyebrow is shown in capitals: in Turkish "i" becomes "İ", so the English app names keep their own language.
    eyebrow = E(u["eyebrow"])
    if lang == "tr": eyebrow = re.sub(r"(Time to \w+)", r'<span lang="en">\1</span>', eyebrow)
    body = f'''<main>
<section class="hero-home"><p class="eyebrow">{eyebrow}</p><h1>{E(u["h1"])}</h1><p class="lead">{E(u["lead"])}</p>
<div class="cta"><a class="btn solid dark" href="#apps">{E(u["cta_apps"])}</a><a class="btn ghost dark" href="#contact">{E(u["cta_contact"])}</a></div></section>
<section id="apps" class="grid2">{cards}</section>
<section id="why" class="why"><h2>{E(ABOUT[lang]["title"] + "?")}</h2><p class="lead">{E(ABOUT[lang]["lead"])}</p>
<div class="feats"><div><h3>{E(ABOUT[lang]["why_h"])}</h3><p>{E(ABOUT[lang]["why_p"])}</p></div><div><h3>{E(ABOUT[lang]["shared_h"])}</h3><p>{E(ABOUT[lang]["shared_p"])}</p></div></div></section>
<section class="feats"><div><h3>{E(u["f1t"])}</h3><p>{E(u["f1d"])}</p></div><div><h3>{E(u["f2t"])}</h3><p>{E(u["f2d_13"] if RENOVATE_13 else u["f2d"])}</p></div><div><h3>{E(u["f3t"])}</h3><p>{E(u["f3d"])}</p></div></section>
<section id="legal" class="legalbox"><h2>{E(u["legal_h"])}</h2><p>{E(u["legal_p"])}</p><div class="grid3 legalgrid">{legal}</div></section>
</main>'''
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": "Time to Apps", "url": f"{DOMAIN}/{lang}/",
          "logo": f"{DOMAIN}/assets/img/logo-180.png", "email": EMAIL, "sameAs": [INSTAGRAM]}
    return page(lang, "", 1, "Time to Apps", body, ld=ld)

def store_info(k):
    """Store copy and slide counts imported by scripts/sync_store.py (content/apps/<key>.json); None if missing."""
    path = ROOT / "content" / "apps" / f"{k}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

CHECK = '<svg class="tick" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 10.5l3.2 3.2L15 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def app_page(lang, k):
    u, a, r = UI[lang], APPS[k], "../../"
    tag, desc, feats = APPCOPY[k][lang]
    hl = APPHIGHLIGHT.get(k, {}).get(lang)
    highlight = f'<p class="highlight">{E(hl)}</p>' if hl else ""
    if lang not in a.get("langs", APP_LANGS):
        highlight += f'<p class="langnote">{E(u["app_lang_note"])}</p>'
    info = store_info(k)
    store = info.get(lang) if info else None
    count = info["slides"].get(lang, 0) if info else 0
    shots_lang = lang if count else "en"
    if not count and info: count = info["slides"].get("en", 0)
    theme = f'--bg:{a["bg"]};--fg:{a["fg"]};--fg2:{a["fg2"]};--accent:{a["accent"]};--on-accent:{a["on_accent"]};--action:{a["action"]};--on-action:#fff;--link:{a["action"]}'
    hero_shots = "".join(f'<div class="device"><img src="{r}assets/img/{img_lang(lang, f"{k}-h{n}.jpg")}/{k}-h{n}.jpg" alt="" width="250" height="543"></div>' for n in (1, 2))
    sections = []
    steps = APPSTEPS.get(k, {}).get(lang)
    if steps:
        items = "".join(f'<li><span class="stepnum">{n}</span><h3>{E(t)}</h3><p>{E(d)}</p></li>' for n, (t, d) in enumerate(steps, 1))
        sections.append(f'<section class="appsec"><h2>{E(u["steps_h"])}</h2><ol class="steps">{items}</ol></section>')
    feature = APPFEATURE.get(k, {}).get(lang)
    if feature:
        # One feature in depth, right after the steps: text and points on one side, a raw capture in a phone frame.
        title, text, points = feature
        ticks = "".join(f"<li>{CHECK}<span>{E(x)}</span></li>" for x in points)
        # The store buttons only once the app is on a store («coming soon» would look like a button here).
        cta = f'<div class="cta">{store_buttons(lang, k)}</div>' if a["ios"] or a["android"] else ""
        shot_lang = img_lang(lang, f"{k}-feature.jpg")
        shot = (f'<div class="device"><img src="{r}assets/img/{shot_lang}/{k}-feature.jpg" alt="" width="250" height="543" loading="lazy"></div>'
                if (ROOT / "assets/img" / shot_lang / f"{k}-feature.jpg").exists() else "")
        sections.append(f'''<section class="appsec featuresec" id="feature"><div class="featuretext"><h2>{E(title)}</h2><p>{E(text)}</p>
<ul class="ticks">{ticks}</ul>{cta}</div>{shot}</section>''')
    if count > 2:
        imgs = "".join(f'<img src="{r}assets/img/{shots_lang}/{k}-s{n:02d}.jpg" alt="" width="240" height="522" loading="lazy">' for n in range(1, count + 1))
        sections.append(f'<section class="appsec gallerysec"><h2>{E(u["shots_h"])}</h2><div class="gallery" tabindex="0">{imgs}</div></section>')
    if store:
        free = "".join(f"<li>{CHECK}<span>{E(x)}</span></li>" for x in store["free"])
        pro = "".join(f"<li>{CHECK}<span>{E(x)}</span></li>" for x in store["pro"])
        android_note = ANDROIDNOTE.get(k, {}).get(lang) if a["android"] else None
        notes = "".join(f"<p>{E(n)}</p>" for n in store["notes"] + ([android_note] if android_note else []))
        sections.append(f'''<section class="appsec"><div class="plans">
<div class="plan"><h2>{E(u["free_h"])}</h2><ul class="ticks">{free}</ul></div>
<div class="plan pro"><h2>{E(u["pro_h"])}</h2><ul class="ticks">{pro}</ul><div class="plannote">{notes}</div></div>
</div></section>''')
        privacy = "".join(f"<p>{E(x)}</p>" for x in store["privacy"])
        sections.append(f'''<section class="appsec privacybox"><h2>{E(u["privacy_h"])}</h2>{privacy}<p><a href="privacy/">{E(u["privacy_more"])} →</a></p></section>''')
    else:
        f = "".join(f"<div><h3>{E(t)}</h3><p>{E(d)}</p></div>" for t, d in feats)
        sections.append(f'<section class="feats cards">{f}</section>')
    acc_btn = f'<a class="btn outline" href="accessibility/">{E(u["accessibility"])}</a>' if has_accessibility(k) else ""
    body = f'''<main class="apppage" style="{theme}">
<p class="back"><a href="../">{E(u["back_all"])}</a></p>
<section class="apphero">
  <div class="apphero-text">
    <img src="{r}assets/img/{k}-icon.png" alt="" width="88" height="88">
    <h1>{a["name"]}</h1><p class="lead">{E(tag)}. {E(desc)}</p>{highlight}
    <div class="cta">{store_buttons(lang, k)}</div>
  </div>
  <div class="shots">{hero_shots}</div>
</section>
{"".join(sections)}
<section class="legalbox row"><div><h2>{E(u["legal_h"])}</h2><p>{E(u["legal_p"])}</p></div>
<div class="cta"><a class="btn action" href="privacy/">{E(u["privacy"])}</a><a class="btn outline" href="terms/">{E(u["terms"])}</a>{acc_btn}</div></section>
</main>'''
    ld = {"@context": "https://schema.org", "@type": "MobileApplication", "name": a["name"], "description": desc,
          "url": f"{DOMAIN}/{lang}/{S(k)}/", "image": f"{DOMAIN}/assets/img/{k}-icon.png", "inLanguage": lang,
          "applicationCategory": CATEGORY.get(k, "LifestyleApplication"),
          "operatingSystem": ", ".join(os_ for os_, link in (("iOS", a["ios"]), ("Android", a["android"])) if link) or "iOS",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
          "publisher": {"@type": "Organization", "name": "Time to Apps", "url": f"{DOMAIN}/{lang}/"}}
    links = [l for l in (a["ios"], a["android"]) if l]
    if links: ld["installUrl"] = links[0]; ld["sameAs"] = links
    return page(lang, f"{S(k)}/", 2, f'{a["name"]} – {tag}', body, desc=desc, image=f"assets/img/{k}-icon.png",
                app_id=itunes_id(k), ld=ld)

def legal_page(lang, k, doc):
    u, a = UI[lang], APPS[k]
    src = ROOT / "content" / "legal" / k
    fp = src / ("%s.%s.html" % (doc, lang))
    translated = fp.exists()
    en = (src / ("%s.en.html" % doc)).read_text(encoding="utf-8")
    text = fp.read_text(encoding="utf-8") if translated else en
    date_en = re.match(r"<!-- updated: (.+?) -->", en).group(1)
    text = re.sub(r"^<!-- updated: .+? -->\n", "", text)
    title = u["privacy"] if doc == "privacy" else u["terms"]
    note = ""
    if lang != "en":
        if translated:
            note = '<p class="note">%s <a href="../../../en/%s/%s/" hreflang="en">%s</a></p>' % (E(u["tr_note"]), S(k), doc, E(u["view_en"]))
        else:
            note = '<p class="note">%s <a href="../../../en/%s/%s/" hreflang="en">%s</a></p>' % (E(u["tr_missing"]), S(k), doc, E(u["view_en"]))
    cp = ' aria-current="page"' if doc == "privacy" else ""
    ct = ' aria-current="page"' if doc == "terms" else ""
    # The privacy/terms tabs only appear for apps that have both documents.
    tabs = ('<div class="tabs"><a href="../privacy/"%s>%s</a><a href="../terms/"%s>%s</a></div>' % (cp, E(u["privacy"]), ct, E(u["terms"]))
            if len(a.get("docs", ("privacy", "terms"))) > 1 else "")
    body = """<main class="legalpage">
<p class="back"><a href="%s">&larr; %s</a></p>
%s
<header class="hero"><h1>%s</h1><p>%s &middot; %s: %s</p></header>
%s
<article class="card">
%s
</article>
</main>""" % ("../" if a.get("listed", True) else "../../", a["name"], tabs, E(title), a["name"], E(u["last_updated"]), fmt_date(date_en, lang), note, text)
    return page(lang, "%s/%s/" % (S(k), doc), 3, "%s — %s" % (title, a["name"]), body, theme=k, app_id=itunes_id(k),
                indexed=a.get("listed", True))

def accessibility_page(lang, k):
    """What an app supports for VoiceOver, larger text, contrast… (the «Accessibility URL» of App Store Connect).
    Same frame as the legal pages; a language without its text shows the English one with a notice."""
    u, a = UI[lang], APPS[k]
    fp = accessibility_file(k, lang)
    translated = fp.exists()
    en = accessibility_file(k, "en").read_text(encoding="utf-8")
    text = fp.read_text(encoding="utf-8") if translated else en
    date_en = re.match(r"<!-- updated: (.+?) -->", en).group(1)
    text = re.sub(r"^<!-- updated: .+? -->\n", "", text)
    note = ""
    if not translated:
        note = '<p class="note">%s <a href="../../../en/%s/accessibility/" hreflang="en">%s</a></p>' % (E(u["tr_missing"]), S(k), E(u["view_en"]))
    body = """<main class="legalpage">
<p class="back"><a href="../">&larr; %s</a></p>
<header class="hero"><h1>%s</h1><p>%s &middot; %s: %s</p></header>
%s
<article class="card">
%s
</article>
</main>""" % (a["name"], E(u["accessibility"]), a["name"], E(u["last_updated"]), fmt_date(date_en, lang), note, text)
    return page(lang, f"{S(k)}/accessibility/", 3, "%s — %s" % (u["accessibility"], a["name"]), body, theme=k,
                desc=u["acc_desc"].replace("Time to Renovate", a["name"]), app_id=itunes_id(k), indexed=a.get("listed", True))

def sitemap():
    """Every page written with page() (SITEMAP), at its current address and with its other languages (hreflang).
    New kinds of page need nothing else: page() records them. Pages reachable only by URL pass `indexed=False`."""
    urls = ""
    for tail in SITEMAP:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{DOMAIN}/{l}/{tail}"/>' for l in LANGS)
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{DOMAIN}/en/{tail}"/>'
        urls += "".join(f"<url><loc>{DOMAIN}/{l}/{tail}</loc>{alts}</url>\n" for l in LANGS)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + urls + "</urlset>\n")

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    n = 0
    for lang in LANGS:
        write(OUT / lang / "index.html", home(lang)); n += 1
        for k in APPS:
            # The page is also written under each old folder name (`aliases`), so links already given to the
            # stores keep working; its canonical and hreflang point to the current address.
            for folder in [S(k)] + APPS[k].get("aliases", []):
                if APPS[k].get("listed", True):
                    write(OUT / lang / folder / "index.html", app_page(lang, k)); n += 1
                for doc in APPS[k].get("docs", ("privacy", "terms")):
                    write(OUT / lang / folder / doc / "index.html", legal_page(lang, k, doc)); n += 1
                if has_accessibility(k):
                    write(OUT / lang / folder / "accessibility" / "index.html", accessibility_page(lang, k)); n += 1
    langs_js = str(LANGS).replace("'", '"')
    write(OUT / "index.html", f'''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Time to Apps</title><meta http-equiv="refresh" content="1;url=en/">
<script>(function(){{var L={langs_js},p=(navigator.languages||[navigator.language||"en"]);
for(var i=0;i<p.length;i++){{var c=p[i],f=null;
for(var j=0;j<L.length;j++){{if(L[j].toLowerCase()===c.toLowerCase())f=L[j];}}
if(!f){{var b=c.slice(0,2).toLowerCase();if(b==="nb"||b==="nn")b="no";if(b==="pt")f=(c.toLowerCase()==="pt-br")?"pt-BR":"pt-PT";else for(var k=0;k<L.length;k++)if(L[k]===b)f=b;}}
if(f){{location.replace(f+"/");return;}}}}location.replace("en/");}})();</script></head>
<body><p><a href="en/">Time to Apps</a></p></body></html>''')
    # app-ads.txt: AdMob lo cerca nella radice del sito dello sviluppatore indicato nelle schede App Store.
    write(OUT / "app-ads.txt", (ROOT / "app-ads.txt").read_text(encoding="utf-8"))
    write(OUT / ".nojekyll", "")
    write(OUT / "sitemap.xml", sitemap())
    write(OUT / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
    write(OUT / "CNAME", os.environ.get("CNAME", "timetoapps.app"))
    print(f"Generated {n} pages in {OUT}")

if __name__ == "__main__":
    main()
