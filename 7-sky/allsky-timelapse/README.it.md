![allsky-timelapse](../../docs/covers/it/allsky-timelapse.png)

# allsky-timelapse

*[Read in English](README.md)*

**Un timelapse pulito dalla camera all-sky, senza lampi.**

## Perché è utile

L'esposizione automatica di una camera all-sky sbaglia all'alba e al tramonto, e in un filmato ogni errore è un lampo negli occhi. Lo script li riconosce, e non li confonde con i veri cambi di luce.

## Come funziona

1. **Giudica i colori**: via le immagini bruciate, illeggibili o assurde.
2. **Guarda prima e dopo**: un'immagine è sbagliata solo se è diversa da entrambe: così una nuvola che arriva e resta viene tenuta.
3. **Copre l'orizzonte**: fuori dal cerchio tutto è nero: i tetti, e le finestre degli altri.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python allsky_timelapse.py images --check-only
python allsky_timelapse.py images --out night.mp4 --circle 1036 778 400
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: allsky_timelapse.py [-h] [--out OUT] [--circle X Y RADIUS] [--fps FPS] [--jump JUMP]
                           [--check-only] [--jobs JOBS] [--ffmpeg FFMPEG]
                           folder

Timelapse of an all-sky camera without the wrong frames.

positional arguments:
  folder               pictures whose alphabetical order is the time order

options:
  -h, --help           show this help message and exit
  --out OUT
  --circle X Y RADIUS  show only the sky inside this circle (pixels)
  --fps FPS
  --jump JUMP          largest jump allowed between frames (default 0.22)
  --check-only         only list the frames that would be discarded
  --jobs JOBS
  --ffmpeg FFMPEG      path of ffmpeg
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Una cartella di immagini in ordine di tempo, e ffmpeg (oppure `pip install imageio-ffmpeg`).

| La tua situazione | Che cosa fare |
|---|---|
| La tua camera ha un altro cerchio | apri un'immagine, leggi centro e raggio in pixel e scrivili in `--circle` |
| Macchina normale, niente cerchio | ometti `--circle` |
| I nomi non sono in ordine di tempo | rinominale prima con data e ora |
| Scarta immagini buone | alza `--jump`; se restano dei lampi, abbassalo |
| Poche immagini | `--fps 12` |

**Come capisci che funziona.** `--check-only` elenca ciò che verrebbe scartato: aprine due o tre.

Va bene qualsiasi serie di immagini con i nomi in ordine di tempo, anche di una macchina fotografica normale. Serve ffmpeg.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su 60 immagini inventate con due sbagliate, filmato compreso. Il metodo è quello che gira ogni notte sulla mia camera.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
