# Report Milestone 2 — Dashboard web

## Esito

Dashboard web implementata e verificata in Chrome desktop, inclusa una
viewport landscape ridotta simulata. I test automatizzati del backend e delle
risorse statiche sono stati eseguiti con esito riportato sotto. Non è stato
disponibile un telefono Android 8/9: la verifica su un dispositivo fisico resta
da fare.

## Implementato

- Server M1 serve l'interfaccia da `GET /`, `layout.json` e asset locali senza
  dipendenze CDN. Il risolutore dei percorsi impedisce l'accesso fuori da
  `frontend/`; risorse con CSP e `nosniff`.
- Interfaccia italiana nera, orientata al landscape, composta da pagine Ora e
  Controlli definite in JSON. Widget separati per orologio, gioco, timer,
  stato console e controlli; navigazione a swipe orizzontale, indicatori
  selezionabili e tasti freccia.
- Pagina Ora mostra orario e data locali; titolo e timer solo con attività e
  inizio sessione validi. Idle esplicito lascia solo l'orologio. Attività
  sconosciuta, metadati incompleti, autenticazione/server non disponibili
  producono un messaggio chiaro senza mostrare titolo precedente come attuale.
- Pagina Controlli riporta lo stato console fornito dall'API (`Non verificato`)
  e mostra Accendi, Riposo e PS disabilitati con spiegazione.
- CSS con griglia configurata da `layout.json`, dimensioni touch, safe-area con
  fallback, e invito a ruotare il telefono in modalità portrait stretta.
- Aggiunto `activity.session_started_at` alla risposta API, valorizzato dalla
  sessione SQLite già tracciata, per calcolare il timer nella pagina.
- Aggiornati README e riferimento API con apertura, asset statici e limitazioni.

## File

- `frontend/index.html`, `frontend/layout.json`
- `frontend/assets/css/dashboard.css`
- `frontend/assets/js/api.js`, `navigation.js`, `app.js` e moduli widget
- `dashboard/api.py`, `dashboard/poller.py`
- `docs/api.md`, `README.md`
- `tests/test_api.py`, `tests/test_backend.py`, `tests/browser_fixture.py`

## Dipendenze

Nessuna nuova dipendenza. Il frontend usa JavaScript/HTML/CSS senza librerie
esterne; il backend si basa sulla libreria standard oltre a PSNAWP già scelto
nel Milestone 0/1.

## Verifiche e risultati

- `python3 -m py_compile dashboard/*.py tests/*.py`: **superato**.
- `python3 -m unittest discover -v`: **18 test passati, 0 falliti, 0 saltati**
  (`Ran 18 tests in 4.633s`, `OK`).
- Chrome desktop: la pagina carica il layout, orologio, titolo dimostrativo,
  stato copertina mancante e timer; pagina Controlli mostra console non
  verificata e tre comandi disabilitati. Gli indicatori navigano fra le pagine.
- Chrome con viewport emulata 854×393: verificata la composizione landscape
  ridotta; il contenuto principale e gli indicatori risultano visibili. È una
  simulazione di viewport, non un test su Android Chrome.
- Console JavaScript Chrome: zero messaggi al controllo effettuato.
- Risorse statiche: la suite verifica che ogni file presente sotto `frontend/`
  sia servito localmente e controlla che nessuno contenga URL CDN; verifica
  anche il rifiuto di un percorso che tenta di leggere `.env`.
- Il server dimostrativo (`python -m tests.browser_fixture`) usa dati finti,
  loopback e SQLite temporaneo; supporta scenari `playing`, `idle` e `error`,
  non carica `.env`, non legge NPSSO e non interroga PSN.

## Limitazioni e verifiche non eseguite

- Android 8/9 fisico non disponibile; compatibilità effettiva con Chrome
  installato sul modello Huawei deve ancora essere confermata. La pagina usa
  JavaScript conservativo (XHR, funzioni ES5 e `Date.parse`) e CSS con fallback,
  ma la compatibilità non è certificata dal solo browser desktop.
- Non è stata condotta una nuova richiesta PSN reale durante M2. L'ultimo test
  reale su Mac è quello documentato nel report M1; copertina artwork non
  disponibile e recupero artwork ancora non verificato.
- Interazione touch/swipe fisica non verificata su telefono; in browser desktop
  è stata verificata la navigazione tramite indicatori. L'emulazione viewport
  non attesta un gesto touch reale.
- I rami visuali PSN idle/non disponibile sono implementati e la fixture offre
  scenari ripetibili; non sono stati verificati a schermo perché il browser
  automation host è risultato indisponibile nel controllo finale. La logica
  backend relativa a idle e autenticazione non riuscita resta coperta dai test
  automatici.
- Pulsanti console intenzionalmente non operativi; stato console resta
  `unknown`. Nessuna funzione dei milestone successivi è stata aggiunta.
- Nessuna modifica o esposizione del token NPSSO richiesta dalla dashboard. La
  fixture di test non usa credenziali reali.

## Verifica di Milestone 1 rispetto ad AGENTS.md

Il report e l'implementazione M1 documentano e coprono API Python, polling PSN,
SQLite, sessioni deduplicate, binding limitato alla LAN/loopback, messaggi
sanificati e credenziali escluse da API e log; la suite M2 ha rieseguito i test
M1. Installazione su Windows e prova su Android 8/9 restano non verificate come
già dichiarato. Le regole relative a Remote Play e comandi restano fuori ambito
M1/M2. AGENTS.md chiede inoltre una valutazione documentata delle librerie
candidate e delle alternative scartate: i report M0/M1 indicano PSNAWP e citano
psn-api, ma non contengono una comparazione completa di tutte le alternative
Remote Play. Quindi M1 soddisfa i requisiti del proprio milestone; non considero
verificate le voci di ricerca e compatibilità previste per milestone futuri.

## Riproduzione manuale

Avviare il server seguendo README, poi aprire `http://<IPv4-privato-Mac>:8765/`
dal browser sul Mac o da un telefono sulla stessa rete. Il test dimostrativo
desktop può usare `python -m tests.browser_fixture --port 8766`; la fixture è
vincolata a loopback e quindi non è raggiungibile dal telefono. Fermarla con
Ctrl+C.

**Milestone 2 concluso; in attesa di autorizzazione prima di Milestone 3.**
