![night-report](../../docs/covers/it/night-report.png)

# night-report

*[Read in English](README.md)*

**La cartella clinica di una notte, posa per posa.**

## Perché è utile

«È stata una notte così così» non è una diagnosi. Qui vedi il momento esatto in cui sono arrivate le nuvole, il fuoco che deriva mentre il tubo si raffredda, la montatura che fatica quando l'oggetto è alto. E la prossima volta sai che cosa cambiare.

## Come funziona

1. **Misura ogni posa**: stelle, rotondità, dimensione, cielo, altezza, temperatura.
2. **Disegna l'andamento**: una mediana mobile, così una posa brutta non confonde la linea.
3. **Ti dà i numeri**: anche in CSV.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python night_report.py frames --out report.png
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: night_report.py [-h] [--out OUT] [--title TITLE] [--every EVERY] [--bayer BAYER]
                       [--jobs JOBS]
                       frames

Charts of the quality of the frames during the night.

positional arguments:
  frames

options:
  -h, --help     show this help message and exit
  --out OUT
  --title TITLE
  --every EVERY  use one frame out of N
  --bayer BAYER  colour mosaic, if missing or wrong in the files
  --jobs JOBS
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Le pose FITS di una notte.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo programma non scrive altezza o temperatura | quei due grafici mancano, gli altri funzionano |
| Centinaia di pose, computer lento | `--every 3`, `--jobs 2` |
| I tuoi FITS non dicono il mosaico dei colori, o i colori sono assurdi | prova `--bayer RGGB`, `GRBG`, `GBRG`, `BGGR`: uno dei quattro è giusto, e vale per sempre |
| Due oggetti nella stessa notte | un rapporto per ciascuno: il numero di stelle non è confrontabile |

**Come capisci che funziona.** Sul grafico ritrovi qualcosa che ricordi: la nuvola, il nuovo fuoco, il passaggio al meridiano.

Va bene qualsiasi FITS con una data. Altezza e temperatura compaiono solo se il tuo programma le scrive.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su 270 pose vere: è il grafico in copertina.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
