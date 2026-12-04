# Time to Apps – sito sviluppatore (timetoapps.app)

Sito statico in 11 lingue (en, it, de, fr, es, pt-BR, pt-PT, e dal 4 dic 2026 nl, sv, da, no), generato da `build.py` in `docs/` per GitHub Pages.
Leggi README.md per la struttura. Rigenera sempre con `python3 build.py` dopo ogni modifica a strings/content/assets.

## Stato
- Fatto: home, pagine app (Payday, Sub, Restructure, Event), Privacy/Termini per app, selettore lingua, CNAME timetoapps.app, canonical/hreflang.
- Dominio timetoapps.app comprato su Cloudflare. Repo pubblico github.com/peppelisanti/TimeToApps (main), Pages da main /docs con dominio timetoapps.app (2026-11-05). DNS Cloudflare (solo DNS, nuvola grigia) e HTTPS forzato: il sito è online su https://timetoapps.app (www → apex).
- Traduzioni legali: SOLO `content/legal/payday/privacy.it.html` (pilota, in attesa di approvazione dell'utente su tono e termini).
  Mancano: 6 documenti (payday/sub/restructure × privacy/terms) × 6 lingue (it, de, fr, es, pt-BR, pt-PT), tranne il pilota.
  Sorgenti inglesi in content/legal/<app>/<doc>.en.html (prima riga: <!-- updated: ... -->). Ogni traduzione mantiene struttura h2/p,
  email e Bundle ID invariati, e la prima riga commento non va copiata. Dove manca una lingua la pagina mostra l'inglese con avviso.
- Descrizioni di Sub e Restructure in strings.py (APPCOPY) scritte da Claude: da far verificare all'utente.
- Link App Store / Google Play: vuoti in build.py (APPS) → "In arrivo".

- 6 nov 2026: aggiunte le pagine legali (solo en) di **Time to Event** (`content/legal/event/`), senza scheda in home né pagina app (`listed=False` in `APPS`): URL `https://timetoapps.app/en/event/privacy/` e `/terms/`. Quando l'app esce: togliere `listed=False`, aggiungere `APPCOPY["event"]`, icona `assets/img/event-icon.png` e screenshot `-s01/-s03`.

- 6 nov 2026: `app-ads.txt` (sorgente nella radice del repo, copiato da `build.py` in `docs/`): una riga Google per l'editore AdMob `pub-5104020576867316`, valida per tutte le app. Nelle schede App Store il "Sito web dello sviluppatore" / URL di marketing deve essere sul dominio `timetoapps.app`.

## Decisioni
- **Ogni nuova pagina del sito va nella sitemap** (`docs/sitemap.xml`, regola del 30 nov 2026). Le pagine si creano solo
  con `page()` in `build.py`, che le registra da sola in `SITEMAP`: non serve altro, e la sitemap si rigenera a ogni
  `python3 build.py`. Unica eccezione voluta: le pagine raggiungibili solo da link (app con `listed=False`, es. my pizza
  assistant e RankNRate) passano `indexed=False`. Dopo una pagina nuova importante: Search Console → Controllo URL →
  Richiedi indicizzazione. Search Console (proprietà Dominio, verificata con TXT su Cloudflare) e Bing Webmaster Tools
  (importato da Search Console) hanno la sitemap `https://timetoapps.app/sitemap.xml` dal 30 nov 2026.
- Le pagine legali vivono solo qui: tutte le schede store e le app puntano a timetoapps.app. I vecchi repo `TimeToPayday-legal`, `TimeToSub-legal` e `TimeToRestructure-legal` (GitHub Pages) sono stati eliminati il 29 nov 2026.
- I link store/app verso il nuovo sito si cambiano solo con la nuova build di ogni app.
- Email di supporto per ora support.timetoapps@gmail.com (eventuale alias sul dominio con Cloudflare Email Routing, poi).

## Da fare (richiede account dell'utente)
1. Fatto: repo e push.
2. Fatto: Pages (main, /docs, timetoapps.app), certificato per timetoapps.app e www, Enforce HTTPS.
3. Fatto: Cloudflare DNS (nuvola grigia): 4 record A @ → 185.199.108.153/109.153/110.153/111.153; CNAME www → peppelisanti.github.io.
4. Completare le traduzioni legali e rigenerare.

- 7 nov 2026: nuovo logo Time to Apps (T bianca, pallino verde #A6E08A) in header, favicon (`assets/img/logo.svg`) e apple-touch-icon (`logo-180.png`); icone app col cerchio verde unico.
- 7 nov 2026: Time to Event in home e con la sua pagina (APPCOPY["event"] in fondo a strings.py, dalle schede App Store). Le slide di Event esistono solo in italiano: `shots.py` usa `it` come ripiego (FALLBACK) per tutte le lingue finché non ci sono le altre. Home a griglia 2×2.
- 7 nov 2026: messaggi "in arrivo" (eyebrow) finché le app non sono pubblicate: quando escono, ripristinare l'eyebrow e riempire `ios`/`android` in APPS.

- 10 nov 2026: **Time to Restructure diventa Time to Renovate** (nome visibile; Bundle ID e cartelle restano). Indirizzi del sito: `/<lingua>/renovate/…` (`slug` in `APPS`); le stesse pagine restano anche sotto `/restructure/` (`aliases`), con canonical verso `/renovate/`. Chiave interna, `content/legal/restructure/`, immagini e tema restano `restructure`. Pubblicato il 10 nov 2026 (sito e `TimeToRestructure-legal`), dopo il ritiro della 1.0 dalla revisione.

- 10 nov 2026: pagine legali di **my pizza assistant** (nome tutto minuscolo) (`content/legal/pizza/`, chiave `pizza`, `slug="my-pizza-assistant"`, `listed=False`): solo da URL, `https://timetoapps.app/<lingua>/my-pizza-assistant/privacy/` e `/terms/`. Privacy en+it dal repo iOS (`docs/privacy-policy-*.md`, più recente di Notion), termini en+it adattati (gratuita con AdMob, niente acquisti). Tema `data-app="pizza"` in `legal.css` con i colori di Colors.xcassets dell'app (palette "Pomodoro e basilico"). Privacy riscritta il 10 nov 2026 (iCloud/CloudKit, foto, notifiche e Live Activity, Remote Config, Android): è più aggiornata dei `docs/privacy-policy-*.md` del repo iOS.

- 18 nov 2026: informativa privacy di **RankNRate** (`content/legal/ranknrate/`, chiave `ranknrate`, `listed=False`, `docs=("privacy",)`): solo da URL, `https://timetoapps.app/<lingua>/ranknrate/privacy/` (en+it, dal repo iOS `docs/privacy-policy-*.md`, convertite in HTML), senza scheda in home, senza link nei menu e senza Termini (la chiave `docs` in `APPS` limita le pagine legali generate e nasconde le schede Privacy/Termini). Tema `data-app="ranknrate"` in `legal.css` con i colori di Colors.xcassets dell'app (teal + arancio). L'URL già dato agli store (peppelisanti.github.io/ranknrate-privacy) resta online.
- 29 nov 2026: pagine app più ricche (In tre passi, galleria di tutte le slide, gratis/Pro, privacy in breve). Testi e slide importati dalle schede App Store con `scripts/sync_store.py` (sostituisce `shots.py`; le slide di Event ora esistono in tutte le lingue). Link App Store di Time to Sub in `APPS`; frase in cima alla home: Renovate e Sub sull'App Store.
- 3 dic 2026: **privacy e termini di Time to Event per la 1.1** (condivisione di un evento solo su iOS con iCloud, scansione di scontrini sul dispositivo, card del countdown, PDF dei tavoli, Siri/scorciatoie), data «3 December 2026», e **tradotti in tutte e 6 le lingue** (`content/legal/event/<doc>.<lang>.html`; it scritto da Claude, de/fr/es/pt-BR/pt-PT da agenti Claude: da far rileggere a madrelingua, in particolare i nomi ufficiali dell'EULA di Apple e dei menu di sistema e di Google Play). Pubblicate il 3 dic 2026 su richiesta dell'utente, prima che la 1.1 sia sullo store. Le privacy di Renovate, che ha già la condivisione nella 1.1, non ne parlano ancora.
- 3 dic 2026: **Time to Event sull'App Store** (`APPS["event"]["ios"]`, Apple ID 6831532406) e frase in cima alla home in 7 lingue (Renovate, Sub ed Event sull'App Store, Payday in arrivo); link di Sub aggiornato all'indirizzo `time-to-sub-subscriptions`. Slide e testi di Event della 1.1 (9 slide, con «Organizzate insieme» e la card del countdown) importati con `python3 scripts/sync_store.py event` (ora accetta le chiavi delle app da importare; senza argomenti le importa tutte).
- 4 dic 2026: **Time to Event su Google Play** (`APPS["event"]["android"]`, pacchetto `com.giuseppelisanti.timetoevent`, la 1.0 è in produzione): tasto Google Play nella pagina di Event, frase in cima alla home in 7 lingue (Event su App Store e Google Play, Renovate e Sub su App Store, Payday in arrivo). `ANDROIDNOTE` in `strings.py`: una nota nel riquadro Pro di un'app che è anche su Google Play, per quello che su Android manca (per Event: condivisione e iCloud, solo iOS), perché i testi della pagina vengono dalla scheda iOS.
- 4 dic 2026: **olandese, svedese, danese e norvegese** (`nl`, `sv`, `da`, `no`; norvegese bokmål, `no` come in App Store Connect; il reindirizzamento della radice manda `nb`/`nn` a `/no/`). Tradotti da agenti Claude (da far rileggere a madrelingua) e inseriti in `strings.py` dopo ogni `pt-PT`. Solo Time to Renovate esiste in queste lingue (`langs` in `APPS`, `APP_LANGS` per le altre): le pagine di Payday, Sub ed Event mostrano `UI["app_lang_note"]` (l'app si apre in inglese). Testi gratis/Pro di Renovate dalle schede `docs/app-store/<nl|sv|da|no>.md` (per le lingue nuove `sync_store.py` importa i testi solo se c'è la scheda e le immagini solo se ci sono le slide). Finché non ci sono slide e catture in quelle lingue, `img_lang()` in `build.py` usa le immagini inglesi. Le pagine legali restano in inglese con l'avviso.
- 4 dic 2026: **pagina Accessibilità di Time to Renovate** (`/<lingua>/renovate/accessibility/`, testo in `content/accessibility/restructure.<lingua>.html`, stessa cornice delle pagine legali, in sitemap). È l'«URL di accessibilità» di App Store Connect. Descrive la versione 1.2.0 (VoiceOver, testo grande, contrasto, Differenzia senza colori, Riduci movimento, Siri) e i limiti noti. Si genera per ogni app che ha `content/accessibility/<chiave>.en.html`; pulsante «Accessibilità» nella pagina dell'app e nella griglia legale della home.
