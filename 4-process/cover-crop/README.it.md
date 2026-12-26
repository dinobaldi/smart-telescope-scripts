![cover-crop](../../docs/covers/it/cover-crop.png)

# cover-crop

*[Read in English](README.md)*

**Taglia i bordi rovinati dello stack, e solo quelli.**

## Perché è utile

Con un telescopio altazimutale il campo ruota durante la notte: gli angoli dello stack sono fatti di poche pose e pieni di rumore. Se restano, la rimozione del gradiente e lo stiramento automatico sbagliano su tutta la foto. A occhio è facile per una foto, non per cinquanta.

## Come funziona

1. **Misura la grana**: in piccoli quadrati, guardando la differenza fra pixel vicini.
2. **Confronta con il centro**: che è sempre la parte coperta meglio.
3. **Non si fa ingannare dalle stelle**: una zona brutta circondata da zone buone è una stella brillante, non un buco.
4. **Trova il rettangolo più grande**: con un algoritmo classico, spiegato nel codice.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python cover_crop.py stack.fit                      # x y larghezza altezza, pronti per Siril
python cover_crop.py stack.fit --save cropped.fit
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: cover_crop.py [-h] [--limit LIMIT] [--save SAVE] stack

Find the well covered rectangle of a stack.

positional arguments:
  stack

options:
  -h, --help     show this help message and exit
  --limit LIMIT  noise allowed, compared with the centre (default 1.6; 2.5-3.3 for many nights or
                 mosaics)
  --save SAVE    write the cropped stack in this new file
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Uno stack lineare in FITS, prima di togliere il gradiente.

| La tua situazione | Che cosa fare |
|---|---|
| Montatura equatoriale, inquadratura sempre uguale | probabilmente non ti serve: i bordi sono già buoni |
| Montatura altazimutale, una notte | il valore predefinito è fatto per te |
| Più notti o mosaico | `--limit 2.5`, fino a 3.3 |
| Taglia troppo | alza `--limit` di 0,3 per volta; se taglia troppo poco, abbassalo |

**Come capisci che funziona.** Apri la foto ritagliata con uno stiramento forte: la grana deve essere la stessa al centro e negli angoli.

Va bene qualsiasi stack lineare in FITS. `--limit` decide quanto è severo: 1,6 per una notte, 2,5-3,3 per i mosaici.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su stack veri e su uno inventato con la risposta nota. La cornice gialla in copertina è il suo risultato.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
