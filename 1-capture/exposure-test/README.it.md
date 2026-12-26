![exposure-test](../../docs/covers/it/exposure-test.png)

# exposure-test

*[Read in English](README.md)*

**10, 20 o 30 secondi? Lascia rispondere il cielo, non i forum.**

## Perché è utile

Le pose lunghe sprecano meno tempo ma vengono mosse più spesso, soprattutto con una montatura altazimutale. L'equilibrio giusto dipende dalla montatura, dal vento e da dove si trova l'oggetto. Lo script misura l'unico numero che conta: quanti minuti BUONI di luce porti a casa in un'ora.

## Come funziona

1. **Riprende**: alcune pose per ogni durata, una serie dopo l'altra.
2. **Giudica**: quanto sono rotonde le stelle.
3. **Fa i conti**: durata x pose buone / tempo reale, tempi morti compresi.
4. **Confronta**: una riga per ogni durata.

## Per cominciare

Niente da installare.

```bash
python exposure_test.py --exposures 10,20,30 --frames 20
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: exposure_test.py [-h] [--host HOST] [--port PORT] [--exposures EXPOSURES] [--frames FRAMES]
                        [--gain GAIN] [--mode {fast,safe}] [--trailed TRAILED] [--out OUT]

Compare exposure times on the real sky.

options:
  -h, --help            show this help message and exit
  --host HOST           address of the telescope (default: search the network)
  --port PORT           Alpaca port (default: the one found, or 32323)
  --exposures EXPOSURES
                        durations to try, in seconds
  --frames FRAMES       frames for each duration (default 4)
  --gain GAIN
  --mode {fast,safe}
  --trailed TRAILED     elongation above which a frame is lost
  --out OUT             where to keep the test frames
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Una camera Alpaca puntata su un campo ricco di stelle, in una notte normale (non la migliore dell'anno).

| La tua situazione | Che cosa fare |
|---|---|
| Il telescopio non viene trovato | scrivi il suo indirizzo: `--host 192.168.1.40 --port 32323`. La porta è nell'app o nelle impostazioni del driver |
| Montatura altazimutale | `--exposures 10,20,30` |
| Montatura equatoriale senza guida | `--exposures 30,60,120` |
| Montatura con autoguida | `--exposures 60,180,300` |
| La tua ottica dà stelle leggermente allungate ovunque | alza un poco `--trailed`, altrimenti ogni posa risulterà mossa |
| Camera che non può esporre mentre scarica | `--mode safe`: i tempi morti fanno parte della risposta |

**Come capisci che funziona.** Una delle durate vince nei minuti buoni ogni ora. Con meno di 20 pose per durata è solo un indizio, non un verdetto.

Va bene ogni camera Alpaca. Ripeti la prova in zone diverse del cielo: vicino allo zenit una montatura altazimutale soffre di più.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato con il telescopio finto della raccolta (`tests/fake_telescope.py`).

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
