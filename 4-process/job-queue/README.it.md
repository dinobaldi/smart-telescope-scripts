![job-queue](../../docs/covers/it/job-queue.png)

# job-queue

*[Read in English](README.md)*

**Lavori lunghi per tutta la notte, uno dopo l'altro, senza fare la guardia.**

## Perché è utile

Elaborare dieci oggetti richiede ore, e il programma si blocca sempre sul secondo, due minuti dopo che sei andato a letto. Con un tempo massimo per ogni lavoro gli altri vanno avanti, e al mattino una tabella ti dice che cosa è successo.

## Come funziona

1. **Una riga per lavoro**: nome, tempo massimo, comando.
2. **Ferma ciò che si blocca**: insieme ai programmi che aveva avviato.
3. **Riprova alla fine**: molti errori sono passeggeri.
4. **Tiene sveglio il computer**: su Windows, macOS e Linux.

## Per cominciare

Niente da installare.

```bash
python job_queue.py tonight.txt
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: job_queue.py [-h] [--no-retry] [--wait-for-more] queue

Run a list of long jobs, one at a time.

positional arguments:
  queue            text file: name | limit in minutes | command

options:
  -h, --help       show this help message and exit
  --no-retry       do not try the failed jobs again
  --wait-for-more  when the queue is empty wait for new lines
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Niente di speciale: solo comandi che funzionano già quando li scrivi a mano.

| La tua situazione | Che cosa fare |
|---|---|
| I tuoi lavori durano di più | il limite è la seconda colonna: scrivi circa il triplo della durata normale |
| Percorsi Windows con spazi | mettili fra virgolette doppie, come nella riga di comando |
| Una sola scheda video per tutto | è il motivo per cui i lavori vanno uno per volta |
| Vuoi aggiungere lavori durante la notte | `--wait-for-more`, poi aggiungi righe al file |

**Come capisci che funziona.** Metti per primo un lavoro brevissimo (`prova | 1 | python --version`) e guarda `results.csv`.

Esegue qualsiasi comando, anche fuori dall'astronomia. Esempio di coda:

```text
# nome | limite in minuti | comando
IC 434 | 60 | python ../siril-stack/siril_stack.py pose/IC434 --out risultati/IC434
M 33   | 90 | python ../siril-stack/siril_stack.py pose/M33 --out risultati/M33
```

I comandi vengono eseguiti così come sono scritti: usa solo code scritte da te.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su macOS e Windows con lavori che riescono, falliscono e si bloccano. Non provato su Linux.

I tempi in copertina sono un esempio.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
