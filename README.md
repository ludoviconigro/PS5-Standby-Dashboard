# PS5 Standby Dashboard — Milestone 2

Dashboard web locale in italiano per browser desktop e smartphone in
orizzontale, con API Python, polling PSN e storico sessioni SQLite. I comandi
PS5 sono ancora disabilitati; Remote Play non è implementato.

## Requisiti

- Python 3.11 o superiore; verificato qui con Python 3.12.10 su macOS.
- Dipendenza gratuita `psnawp==3.1.0` (MIT).
- Connessione Internet per le richieste a PSN.

PSNAWP è un wrapper non ufficiale e reverse-engineered. PSN può cambiare le API,
limitare le richieste o richiedere una nuova autenticazione. NPSSO equivale a una
password: resta nel `.env` locale, escluso da Git; non viene restituito dall'API
né scritto nei log. Se scade, genera un nuovo token con l'accesso a PlayStation
nel browser e l'endpoint Sony `https://ca.account.sony.com/api/v1/ssocookie`, poi
sostituisci localmente il valore `NPSSO` e riavvia il server.

## Installazione ed esecuzione — macOS (Apple Silicon incluso)

Dal Terminale, nella cartella del progetto:

```sh
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
if [ ! -f .env ]; then cp .env.example .env; fi
```

Modifica `.env` localmente e inserisci il token sulla riga `NPSSO=`. Per
permettere allo smartphone sulla stessa rete di raggiungere il Mac, specifica
l'indirizzo IPv4 privato del Mac (in Impostazioni di Sistema > Rete):

```sh
python -m dashboard --host 192.168.1.20
```

Apri `http://192.168.1.20:8765/` su Mac o smartphone collegato alla stessa
rete. La pagina `/` e i file HTML, CSS, JavaScript e `layout.json` vengono
serviti localmente dal server Python; non sono usati CDN. Il telefono non deve
installare un'app. Per visualizzare la dashboard, ruota lo schermo in
orizzontale. Arresta il server con `Ctrl+C`.

In assenza di `--host` o `DASHBOARD_HOST`, il server individua l'indirizzo privato
selezionato per la rete. L'indirizzo e la porta possono essere cambiati con
`DASHBOARD_HOST`, `DASHBOARD_PORT` o con gli argomenti `--host` e `--port`.
L'applicazione rifiuta indirizzi pubblici e ascolta su un singolo IPv4 privato o
loopback, mai su `0.0.0.0`. Se macOS mostra una richiesta del firewall, consenti
il traffico solo sulla rete privata prevista.

Per un test solo sul computer host si può usare `--host 127.0.0.1`; in quel caso
il telefono non potrà collegarsi.

## Installazione ed esecuzione — Windows (PowerShell)

Apri PowerShell nella cartella del progetto:

```powershell
py -3 --version
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Inserisci NPSSO nel `.env` locale. Trova l'IPv4 privato del PC con `ipconfig`,
quindi avvia, sostituendo l'indirizzo di esempio:

```powershell
python -m dashboard --host 192.168.1.20
```

Apri `http://192.168.1.20:8765/` in un browser sul PC o nel telefono sulla
stessa rete Wi-Fi. Il firewall deve consentire la porta scelta solo sul profilo
di rete privata.

Se PowerShell blocca l'attivazione, usa direttamente
`.venv\Scripts\python.exe -m dashboard --host 192.168.1.20`. Consenti il
traffico in Windows Defender Firewall solo sul profilo di rete privata. Arresta
con `Ctrl+C`. L'installazione Windows è documentata ma non è stata eseguita in
questo ambiente.

## Configurazione

| Variabile | Default | Significato |
|---|---|---|
| `NPSSO` | nessuno | Token segreto richiesto da PSNAWP |
| `DASHBOARD_HOST` | rilevamento LAN | IPv4 privato o `127.0.0.1` |
| `DASHBOARD_PORT` | `8765` | Porta HTTP, da 1024 a 65535 |
| `POLL_INTERVAL_SECONDS` | `45` | Intervallo PSN configurabile, da 30 a 60 secondi |
| `DATABASE_PATH` | `data/sessions.sqlite3` | Percorso SQLite; relativo alla radice del progetto |

Gli argomenti `--host`, `--port` e `--interval` prevalgono sulle variabili
corrispondenti. `.env.example` contiene solo segnaposto. Database, journal SQLite,
`.env`, ambienti virtuali e cache Python sono esclusi da Git.

## API HTTP

L'API ascolta sull'indirizzo IPv4 privato scelto. L'endpoint di stato risponde
sempre con JSON valido, anche quando PSN non è raggiungibile. I timestamp sono
UTC in ISO 8601 con suffisso `Z`.

| Metodo e percorso | Risposta | Descrizione |
|---|---:|---|
| `GET /stato` | `200` | Stato PSN, attività, sessione associata e stato console non dedotto |
| `POST /ps5/accendi` | `501` | Funzione non implementata |
| `POST /ps5/riposo` | `501` | Funzione non implementata |
| altri percorsi | `404` | Non trovato |
| metodo non consentito | `405` | Include intestazione `Allow` |
| richiesta con body | `400` | Il servizio non accetta body |

Esempio:

```sh
curl http://192.168.1.20:8765/stato
```

Campi principali della risposta:

```json
{
  "psn": {
    "status": "available",
    "last_attempt_at": "2026-12-13T20:00:00Z",
    "last_success_at": "2026-12-13T20:00:01Z",
    "error": null
  },
  "console": {"status": "unknown"},
  "activity": {
    "status": "playing",
    "game": {"game_id": "...", "title": "...", "platform": "PS5", "icon_url": null},
    "session_id": 1,
    "session_started_at": "2026-12-13T20:00:00Z"
  },
  "storage": {"status": "available", "error": null},
  "poll_interval_seconds": 45
}
```

`psn.status` è `not_checked`, `available` o `unavailable`. `activity.status`
può essere `unknown`, `idle`, `playing` o `metadata_incomplete`. Un errore di
rete/autenticazione marca PSN non disponibile e rimuove il gioco corrente dalla
risposta, evitando di presentare dati vecchi come correnti. Un'attività
esplicitamente vuota è idle; una risposta presenza assente o incompleta resta
unknown. Nessuno di questi casi conferma lo spegnimento o la modalità riposo:
`console.status` resta `unknown` perché PSN presence non fornisce una conferma
affidabile dello stato di alimentazione.

Codici errore PSN includono `credentials_missing`, `authentication_failed`,
`network_error` e `psn_request_failed`; messaggi e log non contengono l'eccezione
integrale della libreria. Le route di controllo non inviano comandi.

L'API non ha autenticazione applicativa né TLS in questo milestone: usala solo
sulla rete privata attendibile e non configurare port forwarding Internet. Chi è
collegato alla stessa rete può leggere il titolo di gioco corrente.

## Database e sessioni

SQLite crea `data/sessions.sqlite3` al primo avvio. Tabella `gaming_sessions`:

- `id`: chiave primaria.
- `game_id`: ID PSN, se disponibile.
- `title`: titolo gioco.
- `platform`: piattaforma restituita da PSN.
- `started_at`, `ended_at`, `last_seen_at`: timestamp UTC.
- `metadata_json`: metadati disponibili serializzati in JSON.

Una sessione aperta viene aggiornata dai poll consecutivi dello stesso gioco.
Un cambio di gioco chiude la sessione precedente; una risposta idle esplicita la
chiude al momento del poll. Un errore PSN, attività sconosciuta o metadati
insufficienti non la chiudono. Dopo un'interruzione, se PSN restituisce lo stesso
gioco, il record aperto viene ripreso; altrimenti il termine della sessione può
risultare approssimato all'ora del successivo poll valido.

## Verifiche

Lanciare i test automatici dalla radice del progetto:

```sh
python -m unittest discover -v
```

Il report del milestone riporta risultati esatti, test manuali possibili e
limitazioni dell'ambiente: [docs/reports/milestone-2.md](docs/reports/milestone-2.md).

## Struttura

- `dashboard/`: configurazione, adattatore PSN, poller, SQLite, server e avvio.
- `frontend/`: dashboard italiana, moduli widget, stile e layout JSON.
- `scripts/psn_probe.py`: probe terminale del Milestone 0.
- `tests/`: test offline con provider PSN simulato e API su loopback.
- `docs/api.md`: riferimento compatto per API e stati.
- `docs/reports/`: rapporti per milestone, incluso [Milestone 2](docs/reports/milestone-2.md).
