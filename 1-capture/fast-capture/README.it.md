![fast-capture](../../docs/covers/it/fast-capture.png)

# fast-capture

*[Read in English](README.md)*

**Riprende la posa successiva mentre sta ancora scaricando la precedente.**

## Perché è utile

Uno smart telescope spedisce le pose via Wi-Fi, lentamente. I programmi normali aspettano la fine dello scaricamento prima di riaprire l'otturatore: con pose brevi si passa ad aspettare una buona parte della notte. Qui le due cose si sovrappongono. Non costa nulla e ti dà più luce sullo stesso oggetto, nella stessa notte.

## Come funziona

1. **Avvia la posa**: con un semplice comando Alpaca.
2. **Avvia subito la successiva**: appena arrivano i primi byte della foto vecchia: a quel punto il telescopio l'ha già copiata in memoria.
3. **Salva senza fretta**: il file FITS viene scritto in parallelo, con un nome provvisorio, così gli altri programmi non leggono mai un file a metà.
4. **Sopravvive al Wi-Fi**: uno scaricamento fallito costa una posa, non la notte.

## Per cominciare

Niente da installare.

```bash
python fast_capture.py --object "M 42" --exposure 10 --minutes 60 --out frames
python fast_capture.py --mode safe --count 5          # per una camera che non lo gradisce
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: fast_capture.py [-h] [--host HOST] [--port PORT] [--object OBJECT] [--exposure EXPOSURE]
                       [--gain GAIN] [--count COUNT] [--minutes MINUTES] [--until HH:MM]
                       [--out OUT] [--mode {fast,safe}] [--filter FILTER] [--ra RA] [--dec DEC]
                       [--focal FOCAL] [--pixel PIXEL] [--bayer BAYER]

Capture frames, exposing while the previous one downloads.

options:
  -h, --help           show this help message and exit
  --host HOST          address of the telescope (default: search the network)
  --port PORT          Alpaca port (default: the one found, or 32323)
  --object OBJECT      name of the target, written in the files
  --exposure EXPOSURE  seconds per frame (default 20)
  --gain GAIN          camera gain (default: leave it as it is)
  --count COUNT        stop after this number of frames
  --minutes MINUTES    stop after this time
  --until HH:MM        stop at this local time
  --out OUT            output folder
  --mode {fast,safe}   fast: expose while downloading. safe: one thing at a time, for cameras that
                       do not like it
  --filter FILTER      name of the filter (default: the one selected in the wheel)
  --ra RA              true centre in degrees, if you know it from plate solving
  --dec DEC
  --focal FOCAL        focal length in mm, if the telescope does not say it
  --pixel PIXEL        pixel size in micron, if the camera does not say it
  --bayer BAYER        colour mosaic, if the camera does not say it (RGGB, GRBG...)
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Una camera Alpaca. La montatura deve già puntare e inseguire: questo script si occupa solo delle pose.

| La tua situazione | Che cosa fare |
|---|---|
| Il telescopio non viene trovato | scrivi il suo indirizzo: `--host 192.168.1.40 --port 32323`. La porta è nell'app o nelle impostazioni del driver |
| La tua camera non è un Seestar | comincia con `--mode safe --count 5`, poi `--mode fast --count 10`. Se fast dà errori o pose ripetute, resta su safe |
| Hai una montatura equatoriale o una testa equatoriale | puoi fare pose più lunghe: trova le tue con [exposure-test](../exposure-test/README.it.md) e scrivile in `--exposure` |
| Hai una montatura altazimutale | resta fra 10 e 30 secondi: oltre, il campo ruota dentro la posa |
| Il telescopio non dichiara la sua ottica | aggiungi `--focal 400 --pixel 3.76 --bayer RGGB` con i tuoi numeri: servono a Siril e agli altri strumenti |
| Non hai la ruota portafiltri | ignora `--filter`; se vuoi ricordare il filtro, scrivilo nel nome della cartella |

**Come capisci che funziona.** L'ultima riga dice per quanto tempo l'otturatore è rimasto aperto. Poi apri una posa in Siril: le stelle devono essere rotonde e l'intestazione deve contenere la tua focale.

Prova prima `--mode fast` con dieci pose. Se la tua camera rifiuta di esporre durante lo scaricamento, `--mode safe` lavora nel modo classico. `--focal` e `--pixel` completano l'intestazione quando il telescopio non li dichiara. Nessun pacchetto da installare: basta Python.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

La tecnica lavora da giorni sul mio Seestar S50. Questa versione riordinata è stata provata con il telescopio finto della raccolta (`tests/fake_telescope.py`): la prima volta comincia con una serie breve.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
