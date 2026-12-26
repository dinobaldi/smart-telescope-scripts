![siril-stack](../../docs/covers/it/siril-stack.png)

# siril-stack

*[Read in English](README.md)*

**Dalla cartella di pose alla foto finita, con un solo comando.**

## Perché è utile

[Siril](https://siril.org) è gratuito ed eccellente, ma ripetere gli stessi venti clic per ogni oggetto è noioso, e le impostazioni non si ricordano mai. Qui la ricetta è scritta una volta sola. Quando un passaggio fallisce c'è sempre un piano B, così puoi lasciarlo solo per la notte.

## Come funziona

1. **Sceglie come allineare**: sulle stelle per una notte, sulle coordinate celesti per più notti o per i mosaici.
2. **Somma**: le pose migliori pesano di più, i satelliti vengono scartati.
3. **Pulisce**: con GraXpert se ce l'hai, altrimenti con Siril.
4. **Calibra i colori**: SPCC, poi PCC, poi niente: il primo che funziona.
5. **Lascia gli script**: i file `.ssf` restano nella cartella di lavoro: aprili, sono una buona lezione.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python siril_stack.py clean --out result
python siril_stack.py night1 night2 --out result          # più notti
python siril_stack.py clean --out result --dry-run        # scrive solo gli script di Siril
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: siril_stack.py [-h] --out OUT [--dark DARK] [--flat FLAT] [--align {auto,stars,sky}]
                      [--mosaic] [--mono] [--keep KEEP] [--crop CROP] [--graxpert GRAXPERT]
                      [--no-gpu] [--brightness BRIGHTNESS] [--saturation SATURATION] [--keep-work]
                      [--dry-run] [--siril SIRIL] [--catalog CATALOG] [--sensor SENSOR]
                      [--filter FILTER] [--memory MEMORY] [--cpu CPU]
                      frames [frames ...]

Stack and process a folder of frames with Siril 1.4.

positional arguments:
  frames                one or more folders of light frames (one per night, for example)

options:
  -h, --help            show this help message and exit
  --out OUT             folder for the results
  --dark DARK           master dark (a FITS file, not a folder)
  --flat FLAT           master flat
  --align {auto,stars,sky}
                        stars = one night; sky = many nights or mosaics (default: auto)
  --mosaic              keep the whole canvas
  --mono                monochrome camera
  --keep KEEP           best frames to keep, in % (default 90)
  --crop CROP           noise limit for the borders, 0 = never (default: automatic)
  --graxpert GRAXPERT   path of GraXpert, if you want to use it
  --no-gpu              GraXpert on the processor (graphics card busy or missing)
  --brightness BRIGHTNESS
                        brightness of the sky (default 0.12)
  --saturation SATURATION
  --keep-work           do not delete the intermediate frames
  --dry-run             write the Siril scripts without running them
  --siril SIRIL         path of siril-cli, if not in the usual place
  --catalog CATALOG     folder with the Gaia catalogues (see siril_catalogs.py)
  --sensor SENSOR       for SPCC, e.g. "ZWO Seestar S50" (names: command spcc_list in Siril)
  --filter FILTER       for SPCC, e.g. "UV/IR Block" or "ZWO Seestar LP"
  --memory MEMORY       part of the free memory for Siril (default 0.5)
  --cpu CPU             cores for Siril (default: all but two, so you can still use the computer)
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Siril 1.4. Per i colori migliori, anche i cataloghi di [siril-catalogs](../siril-catalogs/README.it.md).

| La tua situazione | Che cosa fare |
|---|---|
| La tua camera non è un Seestar | scrivi `spcc_list oscsensor` nella console di Siril, trova il tuo sensore e copia il nome esatto in `--sensor` |
| Il tuo filtro | `spcc_list oscfilter` dà i nomi per `--filter`. Nessun filtro: omettilo |
| La tua camera non è nell'elenco | ometti `--sensor`: i colori vengono calibrati con PCC, che non ha bisogno del nome. Con `--catalog` funziona anche senza internet |
| Camera monocromatica | `--mono`, un filtro per volta |
| Hai master dark e master flat | `--dark master_dark.fit --flat master_flat.fit` |
| Più notti, o inquadratura che cambia | indica una cartella per notte: l'allineamento sul cielo viene scelto da solo. Le pose devono avere nell'intestazione coordinate approssimative, focale e dimensione dei pixel |
| Mosaico | `--mosaic` |
| Hai GraXpert | `--graxpert percorso`; aggiungi `--no-gpu` se la scheda video è piccola o occupata |
| Computer poco potente | `--cpu 4 --memory 0.3`, e tieni circa 100 MB liberi sul disco per ogni posa. Siril ricorda l'impostazione della memoria: se vuoi, ripristinala nelle sue preferenze |
| Siril in un posto insolito | `--siril percorso/di/siril-cli` |

**Come capisci che funziona.** Prova prima con venti pose: bastano pochi minuti. Alla fine lo script dice quale metodo ha calibrato i colori: SPCC è il migliore.

Va bene ogni camera che Siril sa leggere. Per i colori migliori digli sensore e filtro, per esempio `--sensor "ZWO Seestar S50" --filter "ZWO Seestar LP"` (i nomi li elenca il comando `spcc_list` di Siril), con i cataloghi di [siril-catalogs](../siril-catalogs/README.it.md).

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Con Siril 1.4.5 su Windows, su pose vere del mio Seestar: una notte (con GraXpert 3.1), due notti a un anno di distanza allineate sul cielo, e un mosaico di M 42. La foto in copertina è la prima delle tre: 20 pose di 20 secondi, neanche sette minuti di luce. Colori calibrati con SPCC e con PCC dal catalogo locale.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
