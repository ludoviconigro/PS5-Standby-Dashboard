# API locale e dashboard — Milestone 2

Server HTTP JSON, vincolato a un singolo IPv4 privato selezionato dall'utente o
dal rilevamento LAN. Porta predefinita `8765`; nessun accesso Internet previsto.
I timestamp sono UTC ISO 8601 (`Z`). Tutte le risposte includono
`Cache-Control: no-store`; non è previsto CORS.

## Dashboard web

`GET /` serve l'interfaccia italiana. `GET /layout.json` fornisce la
configurazione JSON delle pagine e dei widget; HTML, CSS e JavaScript sono
serviti localmente sotto `/assets/`. Queste risorse non usano CDN. I file statici
sono limitati alla directory `frontend/`; i percorsi che tentano di uscirne
rispondono `404`. Le risposte includono Content Security Policy e
`X-Content-Type-Options: nosniff`.

Il layout ha le pagine `Ora` e `Controlli`. L'applicazione aggiorna l'endpoint
`/stato` ogni 10 secondi per presentare errori o variazioni prima del successivo
poll PSN. L'interfaccia non deduce lo stato di alimentazione dalla presenza
PSN; i comandi restano disabilitati finché il backend non li implementa.

## `GET /stato`

Risponde `200 application/json` con:

- `psn.status`: `not_checked`, `available` oppure `unavailable`.
- `psn.last_attempt_at`, `psn.last_success_at`: timestamp o `null`.
- `psn.error`: `null` o `{ "code", "message" }` senza dettagli segreti.
- `console.status`: sempre `unknown` in questo milestone; non viene inferito
  dallo stato PSN o dalla mancanza di attività.
- `activity.status`: `unknown`, `idle`, `playing` oppure `metadata_incomplete`.
- `activity.game`: ID, titolo, piattaforma e URL icona quando presenti; `null`
  quando l'attività non è corrente o non c'è un gioco attivo.
- `activity.session_id`: ID SQLite per il gioco tracciato, altrimenti `null`.
- `activity.session_started_at`: inizio UTC della sessione corrente, altrimenti
  `null` (usato dal timer frontend).
- `storage.status` e `storage.error`: condizione del salvataggio sessioni.
- `poll_interval_seconds`: intervallo attivo (default 45 secondi).

L'endpoint restituisce stato `200` anche se l'integrazione PSN è indisponibile;
il campo `psn.status` descrive quel problema. Dopo errori di rete o
autenticazione, non viene servito il gioco dell'ultimo poll come attività
corrente. Un'attività esplicitamente vuota è `idle`; la risposta senza presenza
è `unknown`. Una sessione aperta non viene terminata per una risposta incerta.

## Controlli riservati

`POST /ps5/accendi` e `POST /ps5/riposo` rispondono `501` con
`{"codice":"not_implemented"}`. Non eseguono alcuna azione. Non accettano body.

## Errori HTTP

- `400`: body non ammesso.
- `404`: percorso sconosciuto.
- `405`: metodo non ammesso; include `Allow`.
- `501`: comando console non implementato.

Le eccezioni interne e i dati di autenticazione non vengono restituiti ai client.
Le richieste HTTP non vengono registrate per evitare che dati arbitrari nelle
richieste finiscano nei log.
