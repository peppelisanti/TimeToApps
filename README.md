# Time to Apps – sito sviluppatore

Sito statico in 11 lingue (en, it, de, fr, es, pt-BR, pt-PT, nl, sv, da, no). Si rigenera con:

    python3 build.py            # scrive docs/ (GitHub Pages: branch main, cartella /docs)

- `strings.py`  testi dell'interfaccia e descrizioni delle app (7 lingue); `APPHIGHLIGHT` aggiunge una riga in evidenza solo nella pagina dell'app (non nella scheda della home)
- `content/legal/<app>/<privacy|terms>.<lingua>.html`  testi legali; se manca una lingua la pagina mostra l'inglese con un avviso
- `content/accessibility/<app>.<lingua>.html`  pagina Accessibilità di un'app (oggi solo Renovate), stessa regola delle pagine legali
- `scripts/sync_store.py`  importa dalle schede App Store (checkout iOS in `~/Developer/iOS/<App>`, `docs/app-store/<lingua>.md` e le slide in `final/iphone-1206x2622/`): funzioni gratis e Pro, note su limiti e prezzo e frase sulla privacy in `content/apps/<app>.json`, e tutte le slide in `assets/img/<lingua>/<app>-sNN.jpg` (480 px). Si rilancia quando cambia una scheda store, poi `python3 build.py`
- `APPSTEPS` in `strings.py`  i tre passi «In tre passi» di ogni pagina app (7 lingue)
- Pagina app: apertura con le slide 01 e 02, In tre passi, galleria di tutte le slide, Incluso gratis / Con Pro, Privacy in breve, link legali
- `build.py`  link App Store / Google Play in `APPS` (se vuoti compare "In arrivo")
- Dominio: timetoapps.app (default in build.py; sovrascrivibile con SITE_URL e CNAME)
