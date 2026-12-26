![moon-sites](../../docs/covers/it/moon-sites.png)

# moon-sites

*[Read in English](README.md)*

**I luoghi degli sbarchi Apollo sulla TUA foto della Luna.**

## Perché è utile

Da qui nessuno può vedere le bandiere, ma mostrare a un bambino il punto in cui hanno camminato, su una foto fatta insieme la sera prima, vale più di un libro. La Luna dondola un poco e la tua camera è ruotata: lo script tiene conto di entrambe le cose.

## Come funziona

1. **Calcola la librazione**: com'era girata la Luna in quel minuto, vista da dove sei.
2. **Riconosce tre crateri**: di cui indichi la posizione in pixel.
3. **Calcola rotazione e dimensione**: con un solo passo di minimi quadrati, spiegato nel codice.
4. **Controlla**: l'errore di ogni cratere ti dice se ne hai scambiati due.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python moon_sites.py --list
python moon_sites.py moon.jpg --utc "2025-11-05 17:42:46" --lat 41.9 --lon 12.5 \
    --crater Tycho 540 1200 --crater Copernicus 270 930 --crater Plato 230 670
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: moon_sites.py [-h] [--utc UTC] [--crater NAME X Y] [--mirrored] [--show-craters]
                     [--out OUT] [--list] --lat LAT --lon LON [--height HEIGHT]
                     [photo]

Mark the Apollo landing sites on a photo of the Moon.

positional arguments:
  photo

options:
  -h, --help         show this help message and exit
  --utc UTC          time of the photo in UTC, "YYYY-MM-DD HH:MM:SS"
  --crater NAME X Y  where you see a crater in the photo, in pixels; at least three
  --mirrored         the photo is mirrored (diagonal mirror)
  --show-craters     also mark the craters, to check
  --out OUT          output picture (default: photo_apollo.jpg)
  --list             list the known craters
  --lat LAT          latitude in degrees, north positive
  --lon LON          longitude in degrees, EAST positive
  --height HEIGHT    height above sea level in metres
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Una foto della Luna, l'ora in cui è stata fatta e tre crateri che sai riconoscere.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo luogo | `--lat`, `--lon`, `--height` |
| La tua camera scrive l'ora locale | converti in UTC: un'ora di errore sposta poco i punti, un giorno molto |
| Specchio diagonale | `--mirrored` |
| Non conosci i crateri | `--list`, poi cerca Tycho, Copernicus e Plato su una mappa qualsiasi: sono i più facili |
| Focale lunga, solo una parte della Luna | va bene, purché dentro ci siano tre crateri dell'elenco |

**Come capisci che funziona.** `--show-craters` li disegna: devono cadere su quelli veri. Con più di tre crateri ottieni anche gli errori.

Va bene qualsiasi foto in cui si riconoscano i crateri, anche fatta con il telefono. L'ora è in UTC.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su una foto vera: con cinque crateri gli errori sono fra 1 e 4 pixel, su una Luna di 427 pixel di raggio. È la foto in copertina.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
