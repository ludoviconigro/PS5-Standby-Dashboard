# Report Milestone 0 — Autenticazione PSN e gioco corrente

## Esito

**Completato: test reale positivo su PS5.** L'autenticazione PSN e il recupero
dell'attività di gioco corrente hanno avuto esito positivo nella prova reale
riportata dall'utente.

## Risultato del test reale

```text
Autenticazione PSN: riuscita (richiesta autenticata completata).
Attività corrente: gioco restituito.
Titolo disponibile: sì.
Gioco: Grand Theft Auto VI.
Piattaforma: PS5.
ID titolo disponibile: sì.
URL icona artwork disponibile: no.
```

Il risultato è stato ottenuto dall'utente su PS5; non è stato riprodotto
localmente. Il recupero del gioco corrente è verificato per questa prova.

## Artwork

Il test non ha restituito un URL per l'icona artwork. Il recupero dell'artwork
non è ancora verificato e **non è bloccante per il completamento del Milestone
0**. Il probe controlla il campo documentato `npTitleIconUrl`; l'icona del
titolo non è necessariamente una copertina editoriale.

## Implementazione del milestone

- Libreria selezionata: `psnawp==3.1.0`, wrapper Python non ufficiale delle API
  PSN, con supporto documentato per NPSSO e presenza PS4/PS5.
- Probe terminale: `scripts/psn_probe.py`.
- Credenziale letta solo dal `.env` locale; `.env` è escluso da Git e
  `.env.example` contiene solo un segnaposto.
- Dipendenze e istruzioni macOS/Windows documentate in `requirements.txt` e
  `README.md`.
- Nessun server, database, dashboard o Remote Play è stato avviato in questo
  milestone.

## Verifiche e limiti

- **Verificato nel test reale riferito:** autenticazione, attività corrente,
  titolo, piattaforma PS5 e ID titolo.
- **Non restituito:** URL dell'icona artwork.
- **Non verificato:** recupero artwork; non blocca il milestone.
- Il risultato PS5 non costituisce un test separato su PS4.
- PSNAWP usa API Sony non ufficiali e reverse-engineered, che possono cambiare
  o limitare le richieste.

## Riferimenti

- [PSNAWP su PyPI](https://pypi.org/project/psnawp/)
- [Documentazione PSNAWP: client e presenze](https://psnawp.readthedocs.io/en/latest/generated/psnawp_api.models.client.html)
- [Documentazione PSNAWP: dati presenza utente](https://psnawp.readthedocs.io/en/latest/generated/psnawp_api.models.user.html)
- [Documentazione PSNAWP: autenticazione](https://psnawp.readthedocs.io/en/latest/generated/psnawp_api.core.authenticator.html)
- [Alternativa esaminata: psn-api](https://www.npmjs.com/package/psn-api)
