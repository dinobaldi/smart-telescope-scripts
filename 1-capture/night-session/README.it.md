![night-session](../../docs/covers/it/night-session.png)

# night-session

*[Read in English](README.md)*

**Una notte intera da sola, a partire da un piccolo file di testo.**

## Perché è utile

Scrivi che cosa vuoi («questa nebulosa fino alle 23:30, poi quell'altra») e vai a letto. Lo script si occupa dei piccoli disastri: una montatura che punta due gradi più in là, un oggetto senza stelle per il fuoco, le nuvole, un Wi-Fi che sparisce alle tre di notte.

## Come funziona

1. **Centra guardando**: fa una foto, la fa risolvere, misura l'errore e punta di nuovo spostandosi della stessa quantità. La montatura non deve per forza accettare correzioni.
2. **Ricorda l'errore**: l'oggetto successivo parte già quasi centrato.
3. **Mette a fuoco altrove**: se l'oggetto ha poche stelle, `focus_on` indica un campo ricco lì vicino.
4. **Sfrutta le nuvole**: mentre aspetta riprende i dark: non hanno bisogno del cielo.
5. **Chiude in ordine**: anche dopo un errore. NON parcheggia se non glielo chiedi: con il paraluce montato, chiudere il braccio può urtarlo.

## Per cominciare

Niente da installare.

```bash
python night_session.py example-plan.json --check    # legge il piano, non muove niente
python night_session.py example-plan.json
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: night_session.py [-h] [--check] plan

Run an imaging night from a JSON plan.

positional arguments:
  plan        the plan of the night (see example-plan.json)

options:
  -h, --help  show this help message and exit
  --check     only read the plan and print it
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Un computer Windows con N.I.N.A. e il plugin Advanced API, una montatura collegata a N.I.N.A. e l'astrometria già funzionante dentro N.I.N.A. (provala prima a mano).

| La tua situazione | Che cosa fare |
|---|---|
| I tuoi oggetti sono altri, naturalmente | copia `example-plan.json` e cambia `targets`: RA e Dec in **gradi** (RA in ore x 15) |
| I tuoi filtri sono in un altro ordine | `filter` è la posizione nella ruota a partire da 0: leggila con find-telescope. Niente ruota? Omettilo |
| La tua camera non ha Alpaca | `"capture": "nina"`: le pose le fa N.I.N.A., più lente ma con ogni camera |
| Il tuo focheggiatore è diverso | `"focus": {"step": ..., "points": 5}` con il passo trovato da [star-focus](../star-focus/README.it.md); senza motore: `"focus": {"enabled": false}` |
| Nessun filtro chiude la luce | togli `filter` da `darks`: niente dark alla fine. Falli a mano con il tappo |
| Altro guadagno o altra posa | `gain` ed `exposure` nel piano |
| Campo inquadrato piccolo | abbassa `centre_within_arcmin` a circa un decimo del lato corto del campo |
| N.I.N.A. è su un altro computer | `"nina": "http://INDIRIZZO:1888"` |
| Il tuo telescopio può parcheggiare senza rischi | `"park_at_end": true`, solo dopo aver provato il movimento a mano con tutti gli accessori montati |

**Come capisci che funziona.** `--check` mostra gli orari senza muovere niente. Poi prova un piano di venti minuti restando accanto al telescopio.

Per puntamento e astrometria usa [N.I.N.A.](https://nighttime-imaging.eu) con il plugin *Advanced API*, quindi va bene ogni montatura gestita da N.I.N.A. Con `"capture": "nina"` anche le pose le fa N.I.N.A., con qualsiasi camera.

**Il piano** è un file JSON. RA e Dec sono in gradi. `filter` è la posizione nella ruota, contata da 0. In `darks`, `filter` è la posizione che chiude la luce: se la ometti, niente dark. Tutto ciò che non scrivi prende i valori elencati in cima allo script.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato con un N.I.N.A. finto, con la montatura fuori di 3 gradi e la prima foto con le nuvole. Le mie notti vere con il Seestar S50 e N.I.N.A. usano gli script da cui nasce questo; la versione riordinata è stata provata solo in simulazione. La prima volta restale vicino.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
