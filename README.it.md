![smart-telescope-scripts](docs/covers/it/collection.png)

# smart-telescope-scripts

*[Read in English](README.md)*

**32 piccoli programmi per ottenere di più da uno smart telescope.** Scritti per un Seestar S50, pensati per essere usati anche con altri telescopi.

Uno smart telescope è bello perché fa tutto da solo. Dopo qualche mese, però, cominciano le domande: posso perdere meno tempo fra una posa e l'altra? Quanto è buio il mio cielo? Quale filtro è meglio? Questi script sono le mie risposte, raccolte in una stagione di notti e messe in ordine perché altri possano usarle, leggerle e cambiarle.

## Perché potrebbero piacerti

- **Uno strumento, un compito.** Ogni script lavora da solo. Prendi solo quello che ti serve.
- **Fatti per essere letti.** I commenti (in inglese) spiegano soprattutto *perché* una cosa è fatta così, spesso perché il modo semplice non funzionava.
- **Non toccano gli originali.** Le pose vengono solo lette; i risultati vanno altrove.
- **Non legati a una marca.** Le riprese parlano [ASCOM Alpaca](https://ascom-standards.org), uno standard aperto. Tutto il resto lavora su normali file FITS e foto.
- **Usati davvero.** Nascono dagli script che guidano le mie notti: Seestar S50, N.I.N.A., Siril 1.4, un computer Windows e un Mac. Riordinandoli li ho provati di nuovo, e ogni pagina dice come.
- **Fatti anche per il tuo setup.** Ogni pagina ha una tabella, *Adattalo al tuo setup*, e la [scheda del setup](SETUP.it.md) raccoglie i numeri che ti servono.

## Gli strumenti

### 1. Riprese

Comandare il telescopio e sfruttare ogni minuto della notte.

| | |
|---|---|
| [**find-telescope**](1-capture/find-telescope/README.it.md) | Chi c'è? Trova il telescopio in rete e mostra che cosa sa fare. |
| [**fast-capture**](1-capture/fast-capture/README.it.md) | Riprende la posa successiva mentre sta ancora scaricando la precedente. |
| [**star-focus**](1-capture/star-focus/README.it.md) | Mette a fuoco sulle stelle vere, con il filtro che stai davvero usando. |
| [**exposure-test**](1-capture/exposure-test/README.it.md) | 10, 20 o 30 secondi? Lascia rispondere il cielo, non i forum. |
| [**night-session**](1-capture/night-session/README.it.md) | Una notte intera da sola, a partire da un piccolo file di testo. |
| [**alpaca-bridge**](1-capture/alpaca-bridge/README.it.md) | Comanda dal divano il telescopio in giardino. |

### 2. Diretta

Vedere e condividere la foto mentre cresce.

| | |
|---|---|
| [**live-stack**](2-live/live-stack/README.it.md) | Guarda la foto crescere mentre il telescopio lavora. |
| [**publish-page**](2-live/publish-page/README.it.md) | La tua notte online per gli amici, gratis e senza server. |

### 3. Preparazione

Mettere in ordine, scegliere le pose buone, pulirle.

| | |
|---|---|
| [**night-inventory**](3-prepare/night-inventory/README.it.md) | Quante ore ho davvero su quella nebulosa? |
| [**sort-frames**](3-prepare/sort-frames/README.it.md) | Stessi nomi, stesse cartelle, stessa intestazione per ogni programma. |
| [**prepare-night**](3-prepare/prepare-night/README.it.md) | Via le pose brutte e i difetti del sensore. Anche senza dark. |

### 4. Elaborazione

Dalle pose alla foto finita.

| | |
|---|---|
| [**siril-stack**](4-process/siril-stack/README.it.md) | Dalla cartella di pose alla foto finita, con un solo comando. |
| [**siril-catalogs**](4-process/siril-catalogs/README.it.md) | I cataloghi di stelle sul tuo disco: Siril lavora anche senza internet. |
| [**cover-crop**](4-process/cover-crop/README.it.md) | Taglia i bordi rovinati dello stack, e solo quelli. |
| [**siril-starless**](4-process/siril-starless/README.it.md) | Stelle da una parte, nebulosa dall'altra: a ciascuna il suo stiramento. |
| [**starless-finish**](4-process/starless-finish/README.it.md) | La rifinitura, fatta sempre allo stesso modo. |
| [**gentle-nebula**](4-process/gentle-nebula/README.it.md) | Tieni la tua foto naturale. Aggiungi solo la luce della nebulosa. |
| [**local-contrast**](4-process/local-contrast/README.it.md) | Più profondità alla nebulosa, niente anelli neri intorno alle stelle. |
| [**gimp-nebula**](4-process/gimp-nebula/README.it.md) | Un ritocco automatico in GIMP, che puoi ancora aprire e cambiare. |
| [**job-queue**](4-process/job-queue/README.it.md) | Lavori lunghi per tutta la notte, uno dopo l'altro, senza fare la guardia. |
| [**windows-autopilot**](4-process/windows-autopilot/README.it.md) | Preme i pulsanti dei programmi che hanno solo pulsanti. |

### 5. Misure

Numeri per capire che cosa migliorare.

| | |
|---|---|
| [**night-report**](5-measure/night-report/README.it.md) | La cartella clinica di una notte, posa per posa. |
| [**stack-quality**](5-measure/stack-quality/README.it.md) | Quale stack è davvero migliore? Numeri invece di opinioni. |
| [**sky-brightness**](5-measure/sky-brightness/README.it.md) | Quanto è buio il mio cielo? Lo strumento di misura è il telescopio. |
| [**sensor-gain**](5-measure/sensor-gain/README.it.md) | Quanti elettroni vale un'unità della mia camera? |

### 6. Presentazione

Confrontare e mostrare i risultati.

| | |
|---|---|
| [**align-pictures**](6-present/align-pictures/README.it.md) | Due foto dello stesso oggetto, esattamente una sopra l'altra. |
| [**caption-photo**](6-present/caption-photo/README.it.md) | Nome e dati tecnici sotto la foto, non sopra. |

### 7. Cielo

Pianeti, eclissi, Luna, nuvole.

| | |
|---|---|
| [**planet-planner**](7-sky/planet-planner/README.it.md) | Quando conviene puntare un pianeta, e quanto sarà grande. |
| [**eclipse-calculator**](7-sky/eclipse-calculator/README.it.md) | L'eclissi di Sole minuto per minuto, da casa tua. |
| [**moon-sites**](7-sky/moon-sites/README.it.md) | I luoghi degli sbarchi Apollo sulla TUA foto della Luna. |
| [**allsky-timelapse**](7-sky/allsky-timelapse/README.it.md) | Un timelapse pulito dalla camera all-sky, senza lampi. |
| [**cloud-map**](7-sky/cloud-map/README.it.md) | Le nuvole vere sopra la tua zona, aggiornate ogni dieci minuti. |

## Comincia da qui

```bash
git clone https://github.com/dinobaldi/smart-telescope-scripts.git
cd smart-telescope-scripts
pip install -r requirements.txt
```

Serve Python 3.9 o successivo. Gli script di ripresa non hanno bisogno di nessun pacchetto, quindi girano anche su un piccolo computer accanto al telescopio.

**Non hai il telescopio sottomano, o piove?** Ce n'è uno finto:

```bash
python tests/fake_telescope.py --port 32323
# in un'altra finestra
python 1-capture/fast-capture/fast_capture.py --host 127.0.0.1 --port 32323 --count 5 --exposure 2 --out prova
```

### Una serata tipica

```bash
python 1-capture/find-telescope/find_telescope.py
python 1-capture/star-focus/star_focus.py --exposure 10
python 1-capture/fast-capture/fast_capture.py --object "M 42" --exposure 10 --minutes 90 --out pose
python 2-live/live-stack/live_stack.py pose --out diretta            # intanto, in un'altra finestra
python 3-prepare/prepare-night/prepare_night.py pose --out pulite
python 4-process/siril-stack/siril_stack.py pulite --out risultato
```

## Con quali telescopi?

| Che cosa hai | Che cosa funziona |
|---|---|
| Seestar, o qualsiasi telescopio con Alpaca | tutto |
| DWARF | i gruppi 2-7 sui suoi file FITS; il gruppo 1 solo con un driver Alpaca creato dalla comunità |
| Un altro smart telescope senza Alpaca | i gruppi 2-7, se salva file FITS |
| Un telescopio tradizionale | i gruppi 2-7; il gruppo 1 con driver Alpaca, `night-session` con N.I.N.A. |
| Solo una macchina fotografica o un telefono | `align-pictures`, `caption-photo`, `local-contrast`, `gimp-nebula` e il gruppo 7 |

Comincia dalla [scheda del tuo setup](SETUP.it.md): dieci minuti per scrivere focale, pixel, filtri e indirizzi, poi ogni pagina ti dice dove usarli.

Io ho solo un Seestar S50: se li provi con altro, fammi sapere come va. Quando nell'intestazione dei tuoi file manca qualche dato, `--focal`, `--pixel` e `--bayer` colmano il vuoto.

## Se stai imparando Python

Leggili in quest'ordine, dal più facile:

1. `night_inventory.py`: file, dizionari, date
2. `find_telescope.py` e `common/alpaca.py`: parlare con un dispositivo in rete
3. `common/stars.py`: le immagini come tabelle di numeri, cioè rumore, stelle, allineamento
4. `live_stack.py`: mettere insieme i pezzi
5. `fast_capture.py`: fare due cose nello stesso momento

Le parti comuni sono in [`common/`](common), le prove automatiche in [`tests/`](tests).

## Da sapere

- Un file FITS contiene spesso le **coordinate di casa tua**. Pensaci prima di pubblicare le pose grezze.
- **Mai puntare il Sole** senza un filtro solare certificato davanti all'obiettivo.
- Una notte automatica muove dei motori: la prima volta resta vicino, e controlla che niente (paraluce, filtro, cavo) possa incastrarsi.
- Il software è fornito senza garanzie, vedi [LICENSE](LICENSE).

---

Autore: **Dino Baldi** · licenza MIT

Seestar, DWARF, N.I.N.A., Siril, StarNet, GraXpert e GIMP appartengono ai rispettivi proprietari. Questo è un progetto indipendente.
