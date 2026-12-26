![sort-frames](../../docs/covers/it/sort-frames.png)

# sort-frames

*[Read in English](README.md)*

**Stessi nomi, stesse cartelle, stessa intestazione per ogni programma.**

## Perché è utile

Le pose della stessa nebulosa riprese con due programmi hanno nomi diversi, e a volte descrivono in due modi lo stesso mosaico di colori. Sommate insieme possono dare una foto verde o viola. Qui diventano tutte uguali.

## Come funziona

1. **Copia, non sposta**: gli originali restano dove sono e niente viene sovrascritto.
2. **Nomi in ordine**: `ngc281` e `NGC_281` diventano `NGC 281`.
3. **Un solo dialetto per i colori**: il mosaico viene descritto in un modo solo. I pixel non cambiano di un'unità.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python sort_frames.py download --out sorted --dry-run      # prima guarda
python sort_frames.py download --out sorted
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: sort_frames.py [-h] --out OUT [--dry-run] [--rename-filter OLD=NEW]
                      [--bayer {RGGB,BGGR,GRBG,GBRG}]
                      folder

Copy frames into a tidy tree with uniform names and headers.

positional arguments:
  folder

options:
  -h, --help            show this help message and exit
  --out OUT             where to put the tidy copies
  --dry-run             show what would happen, write nothing
  --rename-filter OLD=NEW
                        can be repeated, e.g. --rename-filter IR=IRCUT
  --bayer {RGGB,BGGR,GRBG,GBRG}
                        write the mosaic in this form (default: the real one, without offsets)
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Pose di uno o più programmi, e spazio libero per una copia.

| La tua situazione | Che cosa fare |
|---|---|
| I tuoi filtri hanno due nomi diversi | `--rename-filter "IR=IRCUT"`, anche più volte |
| Le tue vecchie foto a colori venivano verdi o viola | trova il mosaico giusto con una posa, poi `--bayer RGGB` (o un altro) per tutte |
| Vuoi altri nomi o altre cartelle | la funzione che costruisce il nome è di poche righe ed è commentata: cambiala come vuoi |

**Come capisci che funziona.** `--dry-run` mostra i nomi nuovi. Dopo la copia somma dieci pose: i colori devono essere normali.

Va bene qualsiasi FITS con una data. `--rename-filter VECCHIO=NUOVO` usa i nomi che preferisci.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su 92 pose vere, confrontando i pixel prima e dopo.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
