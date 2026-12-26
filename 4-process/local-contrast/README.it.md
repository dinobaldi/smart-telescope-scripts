![local-contrast](../../docs/covers/it/local-contrast.png)

# local-contrast

*[Read in English](README.md)*

**Più profondità alla nebulosa, niente anelli neri intorno alle stelle.**

## Perché è utile

Il cursore «chiarezza» dei programmi di fotografia non è fatto per il cielo: disegna un anello scuro intorno a ogni stella ed esalta la grana del fondo. Questo misura il contrasto su una copia senza stelle e lo applica solo alla nebulosa.

## Come funziona

1. **Toglie le stelle**: da una copia di lavoro, con un'apertura morfologica.
2. **Trova la nebulosa**: e costruisce una maschera morbida.
3. **Lavora a due scale**: grandi nubi e filamenti sottili.
4. **Calma il cielo**: la grana si ammorbidisce, le stelle piccole restano.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python local_contrast.py photo.tif --compare
python local_contrast.py photo.tif --amount 0.6
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: local_contrast.py [-h] [--amount AMOUNT] [--star-size STAR_SIZE] [--compare]
                         photos [photos ...]

Local contrast for nebulae and galaxies, safe for the stars.

positional arguments:
  photos

options:
  -h, --help            show this help message and exit
  --amount AMOUNT       0 = nothing, 1 = normal, 1.5 = a lot
  --star-size STAR_SIZE
                        diameter in pixels of the stars to protect (default 11, more for long
                        focal lengths)
  --compare             also save a before/after picture
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Una foto finita, possibilmente in TIFF.

| La tua situazione | Che cosa fare |
|---|---|
| Focale lunga o stelle grandi | misura in pixel il diametro di una stella media e scrivilo in `--star-size` (numero dispari) |
| Focale corta, stelle minuscole | abbassalo a 7 |
| Foto rumorosa | `--amount 0.6` |
| Galassie | prova `--amount 0.5`: il nucleo si brucia facilmente |

**Come capisci che funziona.** `--compare` affianca il prima e il dopo: cerca anelli scuri intorno alle stelle. Se li vedi, alza `--star-size`.

Va bene qualsiasi foto finita, anche di galassie. Con le focali lunghe le stelle sono più grandi: alza `--star-size`.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su foto vere. In copertina: prima e dopo, NGC 281.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
