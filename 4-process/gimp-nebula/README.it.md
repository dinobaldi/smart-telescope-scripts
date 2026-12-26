![gimp-nebula](../../docs/covers/it/gimp-nebula.png)

# gimp-nebula

*[Read in English](README.md)*

**Un ritocco automatico in GIMP, che puoi ancora aprire e cambiare.**

## Perché è utile

Un processo automatico ti dà una foto da prendere o lasciare. Questo ti dà un file GIMP con i livelli in ordine: originale, cielo pulito, nebulosa con la sua maschera. Il novanta per cento è fatto; il gusto è tuo.

## Come funziona

1. **Cielo pulito**: un livello con meno grana.
2. **Nebulosa**: contrasto a due scale, una curva ancorata al cielo, più colore.
3. **Maschera**: disegnata dalla nebulosa stessa, senza stelle.
4. **Solo schiarire**: il livello della nebulosa può aggiungere luce, mai toglierla.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python gimp_nebula.py photo.tif
python gimp_nebula.py photo.tif --lift 0.18 --saturation 1.8
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: gimp_nebula.py [-h] [--out OUT] [--lift LIFT] [--contrast CONTRAST]
                      [--saturation SATURATION] [--denoise DENOISE] [--mask FROM TO] [--gimp GIMP]
                      photo

Layered GIMP retouch of a nebula photo.

positional arguments:
  photo                 finished picture, 16 bit TIFF if possible

options:
  -h, --help            show this help message and exit
  --out OUT             output name without extension (default: photo_gimp)
  --lift LIFT           light added to the faint parts (default 0.12)
  --contrast CONTRAST   local contrast (default 0.9)
  --saturation SATURATION
  --denoise DENOISE     grain removal (default 6, 0 = nearly none)
  --mask FROM TO        part of the picture that is sky, and where the effect is full (default 0.6
                        0.97)
  --gimp GIMP           path of gimp-console
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** GIMP 3 (non 2.10: i comandi sono diversi) e una foto finita.

| La tua situazione | Che cosa fare |
|---|---|
| GIMP non viene trovato | `--gimp percorso/di/gimp-console` |
| La nebulosa riempie tutta la foto | abbassa il primo numero di `--mask`, per esempio `--mask 0.3 0.9`: dice quanta parte della foto è cielo |
| Oggetto piccolo in un campo grande | alzalo: `--mask 0.85 0.99` |
| La tua foto è già contrastata | `--lift 0.06 --contrast 0.5` |
| Preferisci finire a mano | apri il file `.xcf` e cambia l'opacità dei livelli |

**Come capisci che funziona.** Accendendo e spegnendo il livello della nebulosa, il cielo non deve cambiare.

Va bene qualsiasi foto finita. Serve [GIMP 3](https://www.gimp.org) (gratuito). `gimp_steps.py` contiene i passaggi: è un buon inizio per scrivere i tuoi script per GIMP.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su foto vere con GIMP 3.2 su macOS. In copertina: prima e dopo, NGC 281.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
