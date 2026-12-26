![live-stack](../../docs/covers/it/live-stack.png)

# live-stack

*[Read in English](README.md)*

**Guarda la foto crescere mentre il telescopio lavora.**

## Perché è utile

Metà del divertimento di uno smart telescope è vedere comparire la nebulosa. Quando riprendi con i tuoi script lo perdi: questo te lo restituisce, migliorato. E alla prima occhiata sai se inquadratura, fuoco e filtro sono giusti, quando c'è ancora tempo per cambiarli.

## Come funziona

1. **Giudica**: le pose mosse o con le nuvole non entrano nella somma.
2. **Riconosce le stelle**: e calcola rotazione e spostamento, senza cataloghi.
3. **Somma**: tenendo una mappa di quante pose coprono ogni pixel.
4. **Abbellisce**: via il gradiente, colori bilanciati sulle stelle, stiramento delicato.
5. **Mostra**: `live.jpg` e una pagina web che si aggiorna da sola.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python live_stack.py frames --out live
python -m http.server --directory live     # poi apri http://localhost:8000
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: live_stack.py [-h] [--out OUT] [--object OBJECT] [--fetch FETCH] [--every EVERY] [--once]
                     [--fits FITS] [--max-elongation MAX_ELONGATION] [--min-stars MIN_STARS]
                     [--bayer BAYER]
                     frames

Live stacking of the frames that arrive in a folder.

positional arguments:
  frames                folder where the sub-frames arrive

options:
  -h, --help            show this help message and exit
  --out OUT             output folder (default: live)
  --object OBJECT       title (default: the name written in the frames)
  --fetch FETCH         command to run before every look, e.g. an rsync from another computer
  --every EVERY         seconds between two looks (default 30)
  --once                stack the frames already there, then stop
  --fits FITS           when finished, save also the linear stack here
  --max-elongation MAX_ELONGATION
                        above this a frame is trailed
  --min-stars MIN_STARS
  --bayer BAYER         colour mosaic, if missing or wrong in the files
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Una cartella in cui arrivano nuove pose FITS, chiunque le scriva.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo programma salva altrove | scrivi quella cartella come prima parola. Guarda i file di quella cartella soltanto, non le sottocartelle |
| Le pose sono su un altro computer | `--fetch "rsync -a utente@altro:pose/ pose/"`: il comando viene eseguito prima di ogni occhiata |
| I tuoi FITS non dicono il mosaico dei colori, o i colori sono assurdi | prova `--bayer RGGB`, `GRBG`, `GBRG`, `BGGR`: uno dei quattro è giusto, e vale per sempre |
| Focale lunga, poche stelle | abbassa `--min-stars` |
| Ogni posa risulta mossa | le tue stelle sono allungate di natura (inclinazione, coma): alza `--max-elongation` |
| Camera monocromatica | niente da fare: un filtro per volta, una cartella per ciascuno |

**Come capisci che funziona.** Il numero di pose buone cresce, e il rumore cala sotto i tuoi occhi.

Va bene qualsiasi FITS, a colori o monocromatico. Se i colori sembrano assurdi, il mosaico scritto nell'intestazione è sbagliato: prova `--bayer GRBG`, `RGGB`, `GBRG`, `BGGR`. Se le tue pose sono allungate di natura, alza `--max-elongation`.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su pose vere: la foto in copertina nasce da 75 pose di 20 secondi del mio Seestar S50 (altre 10 sono state scartate), sommate in 17 secondi.

La foto serve per guardare, non per i concorsi: per quella definitiva usa gli strumenti del gruppo 4.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
