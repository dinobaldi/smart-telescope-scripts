![gentle-nebula](../../docs/covers/it/gentle-nebula.png)

# gentle-nebula

*[Read in English](README.md)*

**Tieni la tua foto naturale. Aggiungi solo la luce della nebulosa.**

## Perché è utile

A volte la foto va già bene e vorresti solo una nebulosa meno timida. Stirare di nuovo tutto risveglierebbe il rumore e gonfierebbe le stelle. Qui si aggiunge luce, e solo dove c'è un segnale.

## Come funziona

1. **Riempie i buchi**: lasciati da StarNet dove c'erano le stelle.
2. **Pulisce per scale**: particolari di 1, 2, 4, 8, 16 pixel, ciascuno confrontato con il rumore del posto.
3. **Comincia piano**: sotto il rumore non aggiunge niente, poi sempre di più.
4. **Rispetta gli angoli**: dove ci sono poche pose l'effetto sfuma.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python gentle_nebula.py final.tif starless_base.fit --out gentle
python gentle_nebula.py final.tif starless_base.fit --out gentle --amount 0.5
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: gentle_nebula.py [-h] --out OUT [--amount AMOUNT] [--threshold THRESHOLD] photo starless

Add the cleaned light of a starless nebula to a finished photo.

positional arguments:
  photo                 the finished picture (16 bit TIFF is best)
  starless              linear FITS without stars, from the same stack

options:
  -h, --help            show this help message and exit
  --out OUT             output name without extension
  --amount AMOUNT       how much light to add, 0-1 (default 0.35)
  --threshold THRESHOLD
                        severity of the noise cleaning (default 3)
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Una foto finita che ti piace, e il file lineare senza stelle dello stesso stack.

| La tua situazione | Che cosa fare |
|---|---|
| Le due dimensioni sono diverse | usa file della stessa elaborazione, prima di qualsiasi ritaglio |
| Stack rumoroso | alza `--threshold` a 4 o 5 |
| Nebulosa debolissima | alza `--amount` lentamente, 0,1 per volta |
| Altro telescopio o altra camera | niente da cambiare: rumore e scala vengono misurati sulla tua foto |

**Come capisci che funziona.** Alterna velocemente le due foto: devi vedere accendersi la nebulosa, non il cielo.

Foto e file senza stelle devono venire dallo stesso stack (stessa dimensione). Se uno dei due è capovolto lo capisce da solo.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su foto vere.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
