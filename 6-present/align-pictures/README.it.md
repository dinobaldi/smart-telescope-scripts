![align-pictures](../../docs/covers/it/align-pictures.png)

# align-pictures

*[Read in English](README.md)*

**Due foto dello stesso oggetto, esattamente una sopra l'altra.**

## Perché è utile

Per confrontare due elaborazioni, due telescopi o due anni bisogna prima sovrapporli. Qui dimensione, rotazione e perfino lo specchio non contano: i triangoli disegnati dalle stelle sono gli stessi. La GIF che lampeggia è anche il modo in cui si cercano le supernove.

## Come funziona

1. **Trova le stelle**: nelle foto finite: i FITS non servono.
2. **Confronta i triangoli**: la loro forma non cambia con rotazione e dimensione.
3. **Vota**: la trasformazione giusta è quella su cui concordano più stelle.
4. **Rifinisce**: con centinaia di stelle, fino a una frazione di pixel.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python align_pictures.py mine.jpg other.jpg --out compare.jpg
python align_pictures.py before.tif after.jpg --out blink.gif
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: align_pictures.py [-h] [--out OUT] [--aligned ALIGNED] [--height HEIGHT] first second

Align two photos of the same piece of sky on their stars.

positional arguments:
  first              this one stays still
  second             this one is moved, turned and resized

options:
  -h, --help         show this help message and exit
  --out OUT          side by side (.jpg, .png) or animation (.gif)
  --aligned ALIGNED  save the second photo in the geometry of the first
  --height HEIGHT    height of the comparison in pixels
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Due foto con almeno una trentina di stelle in comune.

| La tua situazione | Che cosa fare |
|---|---|
| Telescopi diversi | niente da fare, ma il campo più stretto deve contenere abbastanza stelle |
| Foto con didascalia o cornice | ritagliala prima: le lettere sembrano stelle |
| Poche stelle in comune | usa versioni con uno stiramento più forte |

**Come capisci che funziona.** Viene stampato il numero di stelle in comune: sopra venti ti puoi fidare.

JPEG, PNG e TIFF di qualsiasi provenienza.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su coppie vere e su una foto ruotata, ridotta e specchiata. In copertina: M 27 elaborata con due programmi.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
