# PS5 Standby Dashboard — Milestone 0

Probe terminale per verificare l'accesso a PlayStation Network e leggere
l'attività di gioco corrente del proprio account. In questo milestone non sono
presenti server, database, dashboard o integrazione Remote Play.

## Requisiti

- Python 3.11 o superiore (richiesto da PSNAWP 3.1.0).
- Connessione Internet.
- NPSSO ottenuto dopo l'accesso a PlayStation Network.

PSNAWP è un wrapper non ufficiale e reverse-engineered delle API Sony. Le API
possono cambiare o limitare le richieste; NPSSO e i token derivati sono credenziali
sensibili. Il probe non stampa NPSSO né messaggi d'errore di terze parti.

## Installazione ed esecuzione — macOS

Dal terminale, nella cartella del progetto:

```sh
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Apri `.env` con un editor locale e inserisci il token sulla riga `NPSSO=`.
Ottienilo accedendo a PlayStation nel browser e visitando, nello stesso browser,
`https://ca.account.sony.com/api/v1/ssocookie`. Non inviare il token in chat,
issue o log. Poi esegui:

```sh
python scripts/psn_probe.py
```

Per uscire dall'ambiente virtuale: `deactivate`.

## Installazione ed esecuzione — Windows (PowerShell)

Apri PowerShell nella cartella del progetto:

```powershell
py -3 --version
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Se PowerShell blocca l'attivazione, è possibile usare direttamente
`.venv\Scripts\python.exe` senza modificare la policy di sistema. Inserisci il
token in `.env` come descritto sopra e lancia:

```powershell
python scripts\psn_probe.py
```

Per uscire dall'ambiente virtuale: `deactivate`.

## Risultato del probe

Un'autenticazione e una richiesta presenza riuscite sono riportate distintamente
da un'assenza di gioco attivo. Un'assenza di gioco può significare console
inattiva oppure attività non visibile nelle impostazioni del profilo; non prova
lo spegnimento della console. Quando PSN restituisce un titolo, il probe indica
se titolo, ID e URL dell'icona associata sono disponibili. L'icona del titolo
non è garantita essere una copertina editoriale.

## Dipendenza e riferimenti consultati

- `psnawp==3.1.0`, licenza MIT, Python >=3.11; versione corrente verificata su
  [PyPI](https://pypi.org/project/psnawp/).
- La documentazione PSNAWP descrive `PSNAWP(npsso).me()` e il recupero delle
  presenze, inclusi `titleName`, `launchPlatform`, `npTitleId` e
  `npTitleIconUrl`: [client API](https://psnawp.readthedocs.io/en/latest/generated/psnawp_api.models.client.html),
  [user presence API](https://psnawp.readthedocs.io/en/latest/generated/psnawp_api.models.user.html),
  [autenticazione](https://psnawp.readthedocs.io/en/latest/generated/psnawp_api.core.authenticator.html).
- L'alternativa `psn-api` è mantenuta su npm e documenta lo scambio NPSSO,
  ma è una libreria Node.js; per questo test terminale in Python non è stata
  selezionata: [psn-api su npm](https://www.npmjs.com/package/psn-api).

La documentazione dichiara presenza PS4/PS5 e i campi di gioco citati; non
garantisce che Sony restituisca sempre attività. Il recupero dell'artwork resta
da verificare, ma non è bloccante per il completamento del Milestone 0.

## Verifica live — test reale positivo su PS5

Esecuzione del probe con account PSN autenticato e console PS5:

```text
Autenticazione PSN: riuscita (richiesta autenticata completata).
Attività corrente: gioco restituito.
Titolo disponibile: sì
Gioco: Grand Theft Auto VI
Piattaforma: PS5
ID titolo disponibile: sì
URL icona artwork disponibile: no
```

Esito: test reale positivo su PS5. Il flusso NPSSO e il recupero del gioco
corrente hanno funzionato; il test conferma che PSN ha restituito titolo e ID
gioco. L'URL dell'icona artwork non è stato restituito: il recupero dell'artwork
non è ancora verificato e non è bloccante per il completamento del Milestone 0.
Il risultato è stato eseguito dall'utente; non è stato riprodotto localmente.
