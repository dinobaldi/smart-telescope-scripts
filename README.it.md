![smart-telescope-scripts](docs/covers/collection.png)

# smart-telescope-scripts

*[Read in English](README.md)*

**32 piccoli programmi per ottenere di più da uno smart telescope.** Nati per un Seestar S50, pensati per funzionare anche con altri telescopi.

Uno smart telescope è bello perché fa tutto da solo. Dopo qualche mese, però, arrivano le domande: posso perdere meno tempo fra una posa e l'altra? Quanto è buio il mio cielo? Quale filtro è meglio? Questi script sono le mie risposte, raccolte in una stagione di notti e messe in ordine perché altri possano usarle, leggerle e cambiarle.

- **Uno strumento, un compito**: prendi solo quello che ti serve.
- **Fatti per essere letti**: i commenti (in inglese) spiegano soprattutto *perché* si fa così.
- **Non toccano gli originali**: le pose vengono solo lette.
- **Non legati a una marca**: le riprese usano ASCOM Alpaca, uno standard aperto; il resto lavora su normali FITS e foto.
- **Usati davvero**: nascono dagli script che guidano le mie notti con Seestar S50, N.I.N.A. e Siril 1.4; ogni pagina dice come sono stati provati.
- **Adattabili**: ogni pagina ha la tabella *Make it work with your setup*, e la [scheda del tuo setup](SETUP.md) raccoglie i numeri che servono.

Le pagine dei singoli strumenti sono in inglese.

## Gli strumenti

### 1. Riprese

Comandare il telescopio e sfruttare ogni minuto della notte.

| | |
|---|---|
| [**find-telescope**](1-capture/find-telescope/) | Trova il telescopio in rete e mostra che cosa sa fare |
| [**fast-capture**](1-capture/fast-capture/) | Riprende la posa successiva mentre scarica la precedente |
| [**star-focus**](1-capture/star-focus/) | Fuoco sulle stelle vere, con il filtro che stai usando |
| [**exposure-test**](1-capture/exposure-test/) | 10, 20 o 30 secondi? Lo decide il cielo |
| [**night-session**](1-capture/night-session/) | Una notte intera da sola, da un piccolo file di testo |
| [**alpaca-bridge**](1-capture/alpaca-bridge/) | Comanda dal divano il telescopio in giardino |

### 2. Diretta

Vedere e condividere la foto mentre cresce.

| | |
|---|---|
| [**live-stack**](2-live/live-stack/) | Guarda la foto crescere mentre il telescopio lavora |
| [**publish-page**](2-live/publish-page/) | La tua notte online per gli amici, gratis |

### 3. Preparazione

Mettere in ordine, scegliere le pose buone, pulirle.

| | |
|---|---|
| [**night-inventory**](3-prepare/night-inventory/) | Quante ore ho davvero su quella nebulosa? |
| [**sort-frames**](3-prepare/sort-frames/) | Stessi nomi, cartelle e intestazioni per ogni programma |
| [**prepare-night**](3-prepare/prepare-night/) | Via le pose brutte e i difetti del sensore, anche senza dark |

### 4. Elaborazione

Dalle pose alla foto finita.

| | |
|---|---|
| [**siril-stack**](4-process/siril-stack/) | Dalla cartella di pose alla foto finita con un comando |
| [**siril-catalogs**](4-process/siril-catalogs/) | Cataloghi di stelle sul disco: Siril lavora senza internet |
| [**cover-crop**](4-process/cover-crop/) | Taglia i bordi rovinati dello stack, e solo quelli |
| [**siril-starless**](4-process/siril-starless/) | Stelle da una parte, nebulosa dall'altra |
| [**starless-finish**](4-process/starless-finish/) | La rifinitura, fatta sempre allo stesso modo |
| [**gentle-nebula**](4-process/gentle-nebula/) | Tiene la foto naturale e aggiunge solo la luce della nebulosa |
| [**local-contrast**](4-process/local-contrast/) | Più profondità alla nebulosa, niente aloni sulle stelle |
| [**gimp-nebula**](4-process/gimp-nebula/) | Ritocco automatico in GIMP, a livelli modificabili |
| [**job-queue**](4-process/job-queue/) | Lavori lunghi tutta la notte, uno dopo l'altro |
| [**windows-autopilot**](4-process/windows-autopilot/) | Preme i pulsanti dei programmi che hanno solo pulsanti |

### 5. Misure

Numeri per capire che cosa migliorare.

| | |
|---|---|
| [**night-report**](5-measure/night-report/) | La cartella clinica della notte, posa per posa |
| [**stack-quality**](5-measure/stack-quality/) | Quale stack è davvero migliore? Numeri, non opinioni |
| [**sky-brightness**](5-measure/sky-brightness/) | Quanto è buio il mio cielo? Lo misura il telescopio |
| [**sensor-gain**](5-measure/sensor-gain/) | Quanti elettroni vale un'unità della mia camera? |

### 6. Presentazione

Confrontare e mostrare i risultati.

| | |
|---|---|
| [**align-pictures**](6-present/align-pictures/) | Due foto dello stesso oggetto, una sopra l'altra |
| [**caption-photo**](6-present/caption-photo/) | Nome e dati tecnici sotto la foto, non sopra |

### 7. Cielo

Pianeti, eclissi, Luna, nuvole.

| | |
|---|---|
| [**planet-planner**](7-sky/planet-planner/) | Quando conviene puntare un pianeta, e quanto sarà grande |
| [**eclipse-calculator**](7-sky/eclipse-calculator/) | L'eclissi di Sole minuto per minuto, da casa tua |
| [**moon-sites**](7-sky/moon-sites/) | I siti Apollo sulla TUA foto della Luna |
| [**allsky-timelapse**](7-sky/allsky-timelapse/) | Timelapse pulito dalla camera all-sky |
| [**cloud-map**](7-sky/cloud-map/) | Le nuvole vere sopra la tua zona, ogni dieci minuti |

## Per cominciare

```bash
pip install -r requirements.txt
python 1-capture/find-telescope/find_telescope.py
```

Serve Python 3.9 o successivo. Gli script di ripresa non richiedono nessun pacchetto. Se piove c'è un telescopio finto per provare: `python tests/fake_telescope.py`.

## Da sapere

- Un file FITS contiene spesso le **coordinate di casa tua**: pensaci prima di pubblicare le pose.
- **Mai puntare il Sole** senza un filtro solare certificato davanti all'obiettivo.
- Una notte automatica muove dei motori: la prima volta resta vicino.

---

Autore: **Dino Baldi** · licenza MIT
