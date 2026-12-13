# Report Milestone 1 — Server Python, SQLite e API locale

## Esito

**Criteri di implementazione del Milestone 1 soddisfatti e verifiche automatiche
superate.** L'applicazione è stata eseguita e testata su macOS arm64 con Python
3.12.10. Non è stato effettuato un nuovo accesso reale a PSN in questa fase: il
risultato live del Milestone 0 è documentato separatamente in
[`milestone-0.md`](milestone-0.md).

## Implementato

- Server HTTP JSON basato sulla libreria standard Python.
- API `GET /stato`; le route `POST /ps5/accendi` e `POST /ps5/riposo` rispondono
  esplicitamente `501 not_implemented` e non inviano comandi.
- Adattatore PSN che riusa `psnawp==3.1.0` e il flusso autenticato del Milestone
  0. NPSSO è letto dal `.env` locale; non è restituito dall'API né scritto nei
  log. Non è stata modificata la dipendenza.
- Poller background configurabile tra 30 e 60 secondi, default 45 secondi.
- Database SQLite con sessioni di gioco deduplicate fra poll consecutivi;
  sessioni riprese dopo il riavvio se la stessa attività viene riconfermata.
- Stato PSN, attività, storage e console riportati distintamente. Lo stato
  console resta `unknown`: nessuna assenza di dati viene interpretata come
  console spenta o in modalità riposo.
- In caso di errore PSN, l'attività vecchia è rimossa dalla risposta corrente;
  gli errori non chiudono una sessione come se fosse stata osservata inattività.
- Binding su un solo IPv4 privato selezionato o rilevato; indirizzi pubblici e
  `0.0.0.0` sono rifiutati. API e installazione sono documentate in italiano per
  macOS e Windows.

## File

- `dashboard/config.py`, `dashboard/psn.py`, `dashboard/poller.py`,
  `dashboard/database.py`, `dashboard/api.py`, `dashboard/main.py`,
  `dashboard/__main__.py`
- `tests/test_backend.py`, `tests/test_api.py`
- `docs/api.md`, `README.md`, `.env.example`, `.gitignore`

## Dipendenze e riferimenti

- Nessuna nuova dipendenza oltre a `psnawp==3.1.0` già selezionata al Milestone
  0; HTTP, thread, configurazione env semplice e SQLite usano la libreria
  standard Python.
- La pagina PyPI indica versione 3.1.0 e Python >=3.11:
  [PSNAWP su PyPI](https://pypi.org/project/psnawp/).
- La documentazione PSNAWP descrive `PSNAWP(npsso_cookie)`, il client
  autenticato e `get_presences(account_ids)` con campi presenza PS4/PS5:
  [API client](https://psnawp.readthedocs.io/en/latest/generated/psnawp_api.models.client.html),
  [API autenticazione](https://psnawp.readthedocs.io/en/latest/generated/psnawp_api.psnawp.html).
- La documentazione indica il limite predefinito PSNAWP di una richiesta ogni
  tre secondi; il poller aspetta almeno 30 secondi tra i poll:
  [configurazione PSNAWP e rate limit](https://psnawp.readthedocs.io/en/stable/generated/psnawp_api.psnawp.html).

PSNAWP resta un'integrazione non ufficiale e reverse-engineered: compatibilità
e accesso ai servizi Sony possono cambiare.

## Verifiche eseguite

Comando finale:

```text
python3 -m py_compile dashboard/*.py tests/*.py && python3 -m unittest discover -v
```

Esito finale: **16 test passati, 0 falliti, 0 saltati** (`Ran 16 tests in
3.677s`, `OK`). I test coprono:

- avvio server HTTP su loopback e risposta JSON `GET /stato`;
- route sconosciute, metodi errati, body rifiutato e comandi non implementati;
- accessibilità HTTP tramite l'IPv4 privato LAN rilevato;
- rifiuto del binding su indirizzo IP pubblico;
- creazione schema SQLite, inserimento sessione, deduplicazione, cambio gioco,
  chiusura su inattività esplicita e persistenza riaprendo il database;
- campi di attività assenti o incompleti, credenziali assenti/scadute simulate,
  errori di rete simulati e comportamento senza inferenza dello stato console.

La prova LAN è stata eseguita sul Mac di sviluppo, raggiungendo il servizio
all'indirizzo privato rilevato. La suite automatica non ha effettuato chiamate
esterne a PSN; l'adattatore è stato testato anche con risposte ed errori
simulati.

### Polling reale successivo sul Mac

Dopo l'avvio locale, l'utente ha fornito questa risposta di `GET /stato`:

```json
{
  "psn": {
    "status": "available",
    "last_attempt_at": "2026-12-13T21:45:55Z",
    "last_success_at": "2026-12-13T21:45:55Z",
    "error": null
  },
  "console": {"status": "unknown"},
  "activity": {
    "status": "playing",
    "game": {
      "game_id": "PPSA01547_00",
      "title": "Grand Theft Auto VI",
      "platform": "PS5",
      "icon_url": null
    },
    "session_id": 1
  },
  "storage": {"status": "available", "error": null},
  "poll_interval_seconds": 45
}
```

Questo conferma, nella prova reale locale riportata dall'utente, la richiesta PSN
riuscita, il rilevamento del titolo e la creazione/associazione della sessione
SQLite. Non conferma lo stato di alimentazione della console; l'icona artwork
non è stata restituita.

Le prime prove nel sandbox non potevano aprire socket locali e fallivano con
`PermissionError: [Errno 1] Operation not permitted`. Con autorizzazione per
test locali, la prima suite ha trovato anche un mapping errato di `POST /stato`
(404 invece di 405). Il mapping è stato corretto; la suite finale è passata.

## Non eseguito e limitazioni

- Windows non disponibile: istruzioni fornite ma installazione e test Windows
  non verificati.
- Nessun telefono Android 8/9 usato. Il frontend non appartiene a questo
  milestone, quindi la compatibilità browser e le pagine italiane non sono
  verificabili qui.
- Nessuna credenziale reale usata durante la suite automatica; il polling reale
  successivo è riportato sopra.
- Il recupero artwork resta non verificato come indicato nel report del
  Milestone 0.
- L'API HTTP non offre autenticazione o TLS: va mantenuta sulla LAN privata
  attendibile, senza port forwarding Internet. I client della LAN possono
  leggere il gioco attivo.
- `console.status` resta sempre `unknown`; accensione, riposo e Remote Play non
  sono implementati.

## Documentazione e avvio

I passaggi macOS/Windows, la struttura SQLite, configurazione, avvio/arresto,
network binding, sicurezza, API ed errori sono in [`README.md`](../../README.md)
e [`api.md`](../api.md). Test ripetibili: `python -m unittest discover -v`.

**Milestone 1 concluso. Milestone 2 non avviato.**
