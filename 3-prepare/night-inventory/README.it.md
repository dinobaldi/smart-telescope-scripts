![night-inventory](../../docs/covers/it/night-inventory.png)

# night-inventory

*[Read in English](README.md)*

**Quante ore ho davvero su quella nebulosa?**

## Perché è utile

Dopo una stagione le pose sono sparse in tante cartelle. Questa tabella dice quale oggetto merita un'altra notte, e di quale colonna vergognarsi: `used_percent` è la parte di tempo in cui l'otturatore era davvero aperto.

## Come funziona

1. **Legge solo le intestazioni**: centinaia di pose in pochi secondi.
2. **Assegna la notte giusta**: le pose dopo mezzanotte appartengono alla sera prima.
3. **Ignora i doppioni**: la stessa posa in due cartelle conta una volta.

## Per cominciare

Niente da installare.

```bash
python night_inventory.py "E:/Astronomy"
python night_inventory.py frames --by object --csv inventory.csv
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: night_inventory.py [-h] [--by {night,object,total}] [--csv CSV] folders [folders ...]

List nights, frames and hours in folders of FITS files.

positional arguments:
  folders

options:
  -h, --help            show this help message and exit
  --by {night,object,total}
                        level of detail
  --csv CSV             write the table also in this file
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Le tue cartelle di pose FITS, così come sono.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo archivio è su più dischi | scrivi tutte le cartelle, una dopo l'altra |
| Lo stesso oggetto ha due nomi | passa prima da [sort-frames](../sort-frames/README.it.md), oppure correggi il nome nel programma di ripresa |
| Il tuo programma non scrive OBJECT nell'intestazione | quelle pose compaiono sotto `?`: tieni una cartella per oggetto ed esaminane una per volta |

**Come capisci che funziona.** Il numero di pose di una notte che ricordi bene è giusto.

Va bene ogni programma che scrive FITS standard. Nessun pacchetto da installare.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su 1364 pose vere.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
