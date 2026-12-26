![star-focus](../../docs/covers/it/star-focus.png)

# star-focus

*[Read in English](README.md)*

**Mette a fuoco sulle stelle vere, con il filtro che stai davvero usando.**

## Perché è utile

L'autofocus integrato a volte usa un suo filtro e una posa breve. Se aggiungi davanti all'obiettivo un filtro stretto, trova poche stelle e rinuncia, oppure mette a fuoco per un altro colore. Questo script fa pose identiche a quelle della tua notte e cerca le stelle più piccole.

## Come funziona

1. **Fa una posa**: con il tuo tempo e il tuo filtro.
2. **Misura le stelle**: il raggio che contiene metà della luce: più affidabile della larghezza del picco.
3. **Si sposta e ripete**: arrivando sempre dallo stesso lato, così il gioco degli ingranaggi non conta.
4. **Rifinisce**: un secondo giro con mezzi passi intorno alla posizione migliore.

## Per cominciare

Niente da installare.

```bash
python star_focus.py --exposure 10
python star_focus.py --measure-only     # com'è il fuoco adesso?
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: star_focus.py [-h] [--host HOST] [--port PORT] [--exposure EXPOSURE] [--gain GAIN]
                     [--start START] [--step STEP] [--points POINTS] [--measure-only]

Focus on the brightest stars through Alpaca.

options:
  -h, --help           show this help message and exit
  --host HOST          address of the telescope (default: search the network)
  --port PORT          Alpaca port (default: the one found, or 32323)
  --exposure EXPOSURE  seconds per test frame (default 10)
  --gain GAIN          camera gain (default: leave it as it is)
  --start START        centre of the search (default: current position)
  --step STEP          distance between the tests (default 30, good for a Seestar S50: other
                       focusers need other numbers)
  --points POINTS      number of tests in the wide search (default 5)
  --measure-only       measure and do not move anything
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Una camera e un focheggiatore Alpaca, puntati su un campo ricco di stelle (la Via Lattea è perfetta).

| La tua situazione | Che cosa fare |
|---|---|
| Il telescopio non viene trovato | scrivi il suo indirizzo: `--host 192.168.1.40 --port 32323`. La porta è nell'app o nelle impostazioni del driver |
| Il tuo focheggiatore non è quello del Seestar S50 | il valore predefinito `--step 30` non fa per te. Leggi la posizione massima con find-telescope e comincia da circa l'1% |
| Le misure sono quasi tutte uguali | il passo è troppo piccolo: raddoppialo |
| Si vedono stelle in una sola posizione | il passo è troppo grande: dimezzalo, e parti con `--start` da una posizione già quasi giusta |
| Usi un filtro stretto o un telescopio poco luminoso | aumenta `--exposure` finché una posa mostra almeno venti stelle |
| Metti a fuoco a mano | usa `--measure-only`, gira la manopola, ripeti: vince il numero più piccolo |

**Come capisci che funziona.** I raggi scendono e poi risalgono, come una valle. Ripeti la prova: i due risultati devono differire di meno di un passo.

Va bene ogni focheggiatore Alpaca. Il `--step` giusto dipende dal telescopio: comincia da circa l'1% della corsa. Non funziona con la maschera di Bahtinov montata.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Il metodo lavora da giorni sul mio Seestar S50. Questa versione riordinata è stata provata con il telescopio finto della raccolta (`tests/fake_telescope.py`), dove la posizione giusta è nota.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
