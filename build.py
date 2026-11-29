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

# Store links: fill in when the apps are live. None → "coming soon" badge.
APPS = {
 "payday": dict(name="Time to Payday", ios=None, android=None, bg="#0F3A2E", fg="#fff", fg2="#C9DDD2", accent="#A6E08A", on_accent="#0F3A2E", action="#136B4A", letter="P"),
 "sub": dict(name="Time to Sub", ios="https://apps.apple.com/us/app/time-to-sub-tracker/id6828753467", android=None, bg="#081B24", fg="#fff", fg2="#C3D6DD", accent="#F2986E", on_accent="#0D2E3F", action="#17668A", letter="S"),
 "restructure": dict(name="Time to Renovate", slug="renovate", aliases=["restructure"], ios="https://apps.apple.com/us/app/time-to-renovate/id6830120549", android=None, bg="#151027", fg="#fff", fg2="#CFC8E8", accent="#F5C451", on_accent="#241C42", action="#4B3BA6", letter="R"),
 "event": dict(name="Time to Event", ios=None, android=None, bg="#1B2A4A", fg="#fff", fg2="#C5CEE6", accent="#F26B5B", on_accent="#1B2A4A", action="#C8412F", letter="E"),
 # My Pizza Assistant: only its legal pages (reachable by URL), no card in the home page nor app page.
 # RankNRate: only its privacy page (reachable by URL), no card in the home page nor app page, no terms yet.
 "ranknrate": dict(name="RankNRate", listed=False, docs=("privacy",), ios=None, android=None, bg="#1E4D58", fg="#fff", fg2="#C5D6DB", accent="#F5A622", on_accent="#1A1A1A", action="#1E4D58", letter="R"),
 "pizza": dict(name="my pizza assistant", slug="my-pizza-assistant", listed=False, ios=None, android=None, bg="#1F3A2C", fg="#fff", fg2="#C9D9CF", accent="#2E8B57", on_accent="#FFFFFF", action="#C8321E", letter="M"),
}
E = html.escape

def S(k):
    """URL folder of an app: its key unless it was renamed (`slug`). Assets, themes and content/legal keep the key."""
    return APPS[k].get("slug", k)

def rel(depth): return "../" * depth if depth else "./"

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

def page(lang, tail, depth, title, body, theme=None, desc=None):
    u = UI[lang]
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
<meta name="description" content="{E(desc or u["desc_meta"])}">
{alts}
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
        # The whole card links to the app page (stretched link); the App Store button sits above it.
        store = (f'<a class="btn solid cardstore" href="{a["ios"]}">{E(u["app_store"])}</a>' if a["ios"]
                 else f'<span class="cardsoon">{E(u["soon"])}</span>')
        cards += f'''<div class="appcard" style="--bg:{a["bg"]};--fg:{a["fg"]};--fg2:{a["fg2"]}">
  <div class="apphead"><img src="{r}assets/img/{k}-icon.png" alt="" width="64" height="64"><div><a class="appname cardlink" href="{S(k)}/">{a["name"]}</a><div class="apptag">{E(tag)}</div></div></div>
  <p>{E(desc)}</p>
  <div class="cardcta">{store}</div>
  <div class="device shot"><img src="{r}assets/img/{lang}/{k}-h1.jpg" alt="" loading="lazy"></div>
</div>'''
    legal = ""
    for k, a in APPS.items():
        if not a.get("listed", True): continue
        legal += f'<div><strong>{a["name"]}</strong><a href="{S(k)}/privacy/" style="color:{a["action"]}">{E(u["privacy"])}</a><a href="{S(k)}/terms/" style="color:{a["action"]}">{E(u["terms"])}</a></div>'
    body = f'''<main>
<section class="hero-home"><p class="eyebrow">{E(u["eyebrow"])}</p><h1>{E(u["h1"])}</h1><p class="lead">{E(u["lead"])}</p>
<div class="cta"><a class="btn solid dark" href="#apps">{E(u["cta_apps"])}</a><a class="btn ghost dark" href="#contact">{E(u["cta_contact"])}</a></div></section>
<section id="apps" class="grid2">{cards}</section>
<section id="why" class="why"><h2>{E(ABOUT[lang]["title"] + "?")}</h2><p class="lead">{E(ABOUT[lang]["lead"])}</p>
<div class="feats"><div><h3>{E(ABOUT[lang]["why_h"])}</h3><p>{E(ABOUT[lang]["why_p"])}</p></div><div><h3>{E(ABOUT[lang]["shared_h"])}</h3><p>{E(ABOUT[lang]["shared_p"])}</p></div></div></section>
<section class="feats"><div><h3>{E(u["f1t"])}</h3><p>{E(u["f1d"])}</p></div><div><h3>{E(u["f2t"])}</h3><p>{E(u["f2d"])}</p></div><div><h3>{E(u["f3t"])}</h3><p>{E(u["f3d"])}</p></div></section>
<section id="legal" class="legalbox"><h2>{E(u["legal_h"])}</h2><p>{E(u["legal_p"])}</p><div class="grid3 legalgrid">{legal}</div></section>
</main>'''
    return page(lang, "", 1, "Time to Apps", body)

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
    info = store_info(k)
    store = info.get(lang) if info else None
    count = info["slides"].get(lang, 0) if info else 0
    theme = f'--bg:{a["bg"]};--fg:{a["fg"]};--fg2:{a["fg2"]};--accent:{a["accent"]};--on-accent:{a["on_accent"]};--action:{a["action"]};--on-action:#fff;--link:{a["action"]}'
    hero_shots = "".join(f'<div class="device"><img src="{r}assets/img/{lang}/{k}-h{n}.jpg" alt="" width="250" height="543"></div>' for n in (1, 2))
    sections = []
    steps = APPSTEPS.get(k, {}).get(lang)
    if steps:
        items = "".join(f'<li><span class="stepnum">{n}</span><h3>{E(t)}</h3><p>{E(d)}</p></li>' for n, (t, d) in enumerate(steps, 1))
        sections.append(f'<section class="appsec"><h2>{E(u["steps_h"])}</h2><ol class="steps">{items}</ol></section>')
    if count > 2:
        imgs = "".join(f'<img src="{r}assets/img/{lang}/{k}-s{n:02d}.jpg" alt="" width="240" height="522" loading="lazy">' for n in range(1, count + 1))
        sections.append(f'<section class="appsec gallerysec"><h2>{E(u["shots_h"])}</h2><div class="gallery" tabindex="0">{imgs}</div></section>')
    if store:
        free = "".join(f"<li>{CHECK}<span>{E(x)}</span></li>" for x in store["free"])
        pro = "".join(f"<li>{CHECK}<span>{E(x)}</span></li>" for x in store["pro"])
        notes = "".join(f"<p>{E(n)}</p>" for n in store["notes"])
        sections.append(f'''<section class="appsec"><div class="plans">
<div class="plan"><h2>{E(u["free_h"])}</h2><ul class="ticks">{free}</ul></div>
<div class="plan pro"><h2>{E(u["pro_h"])}</h2><ul class="ticks">{pro}</ul><div class="plannote">{notes}</div></div>
</div></section>''')
        privacy = "".join(f"<p>{E(x)}</p>" for x in store["privacy"])
        sections.append(f'''<section class="appsec privacybox"><h2>{E(u["privacy_h"])}</h2>{privacy}<p><a href="privacy/">{E(u["privacy_more"])} →</a></p></section>''')
    else:
        f = "".join(f"<div><h3>{E(t)}</h3><p>{E(d)}</p></div>" for t, d in feats)
        sections.append(f'<section class="feats cards">{f}</section>')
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
<div class="cta"><a class="btn action" href="privacy/">{E(u["privacy"])}</a><a class="btn outline" href="terms/">{E(u["terms"])}</a></div></section>
</main>'''
    return page(lang, f"{S(k)}/", 2, f'{a["name"]} – {tag}', body, desc=desc)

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
    return page(lang, "%s/%s/" % (S(k), doc), 3, "%s — %s" % (title, a["name"]), body, theme=k)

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
    langs_js = str(LANGS).replace("'", '"')
    write(OUT / "index.html", f'''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Time to Apps</title><meta http-equiv="refresh" content="1;url=en/">
<script>(function(){{var L={langs_js},p=(navigator.languages||[navigator.language||"en"]);
for(var i=0;i<p.length;i++){{var c=p[i],f=null;
for(var j=0;j<L.length;j++){{if(L[j].toLowerCase()===c.toLowerCase())f=L[j];}}
if(!f){{var b=c.slice(0,2).toLowerCase();if(b==="pt")f=(c.toLowerCase()==="pt-br")?"pt-BR":"pt-PT";else for(var k=0;k<L.length;k++)if(L[k]===b)f=b;}}
if(f){{location.replace(f+"/");return;}}}}location.replace("en/");}})();</script></head>
<body><p><a href="en/">Time to Apps</a></p></body></html>''')
    # app-ads.txt: AdMob lo cerca nella radice del sito dello sviluppatore indicato nelle schede App Store.
    write(OUT / "app-ads.txt", (ROOT / "app-ads.txt").read_text(encoding="utf-8"))
    write(OUT / ".nojekyll", "")
    write(OUT / "CNAME", os.environ.get("CNAME", "timetoapps.app"))
    print(f"Generated {n} pages in {OUT}")

if __name__ == "__main__":
    main()
