![caption-photo](../../docs/covers/it/caption-photo.png)

# caption-photo

*[Read in English](README.md)*

**Nome e dati tecnici sotto la foto, non sopra.**

## Perché è utile

Chi guarda la tua foto vuole sapere che cos'è e come è stata fatta. I dati sono già nello stack: questo script li scrive in una fascia sotto la foto e nelle proprietà del file. E non racconta al mondo dove abiti: l'intestazione di uno stack contiene spesso la posizione esatta del tuo giardino.

## Come funziona

1. **Legge lo stack**: oggetto, filtro, numero di pose, data.
2. **Aggiunge una fascia**: senza coprire un solo pixel di cielo.
3. **Scrive gli EXIF**: autore e copyright.
4. **Protegge l'indirizzo**: la posizione solo con `--gps`, e i vecchi metadati vengono eliminati.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python caption_photo.py photo.jpg --stack stack.fit --author "Your Name"
python caption_photo.py photo.jpg --object "M 42" --details "80 mm, 2 h" --author "Your Name"
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: caption_photo.py [-h] --author AUTHOR [--stack STACK] [--object OBJECT] [--details DETAILS]
                        [--note NOTE] [--out OUT] [--gps]
                        photo

Caption and metadata for an astronomy photo.

positional arguments:
  photo

options:
  -h, --help         show this help message and exit
  --author AUTHOR
  --stack STACK      FITS file of the stack: object, exposure and date are read from here
  --object OBJECT    name to write, instead of the one in the stack
  --details DETAILS  technical data, instead of those in the stack
  --note NOTE        small text at the bottom right, e.g. the programs used
  --out OUT          output file (default: photo_caption.jpg)
  --gps              write the exact position of the site in the file
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Una foto e, se possibile, lo stack FITS da cui è nata.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo nome | `--author` |
| Il tuo programma di somma scrive pochi dati | scrivili tu con `--details "rifrattore 80 mm, 2 h, L-eXtreme"` |
| Programmi usati | `--note` |
| Vuoi la posizione nel file | `--gps`, solo per copie private |

**Come capisci che funziona.** Leggi la fascia sotto la foto: ore e pose devono essere quelle della tua notte.

Va bene qualsiasi foto. Senza un FITS scrivi i dati a mano.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su foto vere, controllando che nel file non finisca nessuna posizione.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
