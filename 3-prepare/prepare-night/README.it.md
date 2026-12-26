![prepare-night](../../docs/covers/it/prepare-night.png)

# prepare-night

*[Read in English](README.md)*

**Via le pose brutte e i difetti del sensore. Anche senza dark.**

## Perché è utile

Il miglior programma di somma del mondo non fa miracoli con le pose mosse. E se hai dimenticato i dark, il sensore lascia la sua impronta: righe sottili che nessuna quantità di ore cancella. Questo script sceglie le pose e toglie l'impronta.

## Come funziona

1. **Dà un voto a ogni posa**: numero, rotondità e dimensione delle stelle, in parallelo su tutti i core.
2. **Giudizio relativo**: «sfocata» vuol dire molto peggio della posa tipica di quella notte: così va bene per ogni focale.
3. **I dark, se ci sono**: una media senza gli estremi, per non perdere i decimali.
4. **Altrimenti un trucco**: nella mediana di molte pose NON allineate le stelle spariscono e i difetti del sensore restano.
5. **Spiega**: `report.csv` dice perché ogni posa è stata scartata.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python prepare_night.py frames --report-only
python prepare_night.py frames --dark darks --out clean
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: prepare_night.py [-h] [--dark DARK] [--out OUT] [--object OBJECT] [--no-calibration]
                        [--report-only] [--min-stars MIN_STARS] [--max-elongation MAX_ELONGATION]
                        [--max-radius MAX_RADIUS] [--bayer BAYER] [--jobs JOBS]
                        frames

Select the good frames and remove the defects of the sensor.

positional arguments:
  frames                folder with the light frames

options:
  -h, --help            show this help message and exit
  --dark DARK           folder with the darks (same exposure)
  --out OUT             folder for the good frames
  --object OBJECT       use only the frames of this object
  --no-calibration      only select: for frames already calibrated by the telescope
  --report-only         only write the report
  --min-stars MIN_STARS
  --max-elongation MAX_ELONGATION
  --max-radius MAX_RADIUS
                        default: 1.6 times the median of the night
  --bayer BAYER         colour mosaic, if missing or wrong in the files
  --jobs JOBS           parallel processes (default: all the cores but two)
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Le pose di una notte con un solo filtro e una sola durata. I dark sono benvenuti ma non necessari.

| La tua situazione | Che cosa fare |
|---|---|
| Pose salvate dall'app del Seestar | `--no-calibration`: hanno già il dark sottratto |
| Hai i dark | `--dark cartella`: stessa durata, stesso guadagno, temperatura simile |
| Niente dark | niente da fare, ma fra una posa e l'altra il telescopio deve essersi spostato un poco (dithering, o una montatura che deriva) |
| Montatura precisissima che non deriva | i dark ti servono: altrimenti la nebulosa finirebbe nell'impronta del sensore |
| Focale lunga o poche stelle | abbassa `--min-stars` |
| Risulta tutto mosso | alza `--max-elongation` di 0,1 per volta |
| I tuoi FITS non dicono il mosaico dei colori, o i colori sono assurdi | prova `--bayer RGGB`, `GRBG`, `GBRG`, `BGGR`: uno dei quattro è giusto, e vale per sempre |

**Come capisci che funziona.** Comincia con `--report-only`, apri tre pose scartate e controlla di essere d'accordo. Poi lascialo lavorare.

Va bene qualsiasi posa grezza, a colori o monocromatica. **Le pose salvate dall'app del Seestar hanno già il dark sottratto: usa `--no-calibration`.** Con le focali lunghe, se viene scartato tutto, alza un poco `--max-elongation`.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su due notti vere, con e senza dark. Nella seconda ha scartato 59 pose su 92: ne ho guardata una parte, erano nuvole.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
