![find-telescope](../../docs/covers/it/find-telescope.png)

# find-telescope

*[Read in English](README.md)*

**Chi c'è? Trova il telescopio in rete e mostra che cosa sa fare.**

## Perché è utile

Prima di automatizzare qualsiasi cosa servono tre informazioni: l'indirizzo del telescopio, i dispositivi che offre e i nomi dei suoi filtri. Invece di cercarle nel router e nei manuali, chiedile al telescopio. Se funziona questo script, funzionano tutti quelli di ripresa.

## Come funziona

1. **Chiama a voce alta**: un piccolo messaggio arriva a tutta la rete («c'è un telescopio Alpaca?») e i telescopi rispondono con la loro porta.
2. **Chiede l'elenco**: camera, montatura, focheggiatore, ruota portafiltri.
3. **Legge lo stato**: dimensioni del sensore, posizione, temperatura, filtri. Solo domande: non si muove niente.

## Per cominciare

Niente da installare.

```bash
python find_telescope.py
python find_telescope.py --host 192.168.1.40 --port 32323   # se la rete blocca la ricerca
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: find_telescope.py [-h] [--host HOST] [--port PORT]

Find Alpaca telescopes on the local network.

options:
  -h, --help   show this help message and exit
  --host HOST  address of the telescope (default: search the network)
  --port PORT  Alpaca port (default: the one found, or 32323)
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Un telescopio che parla Alpaca, sulla stessa rete del computer.

| La tua situazione | Che cosa fare |
|---|---|
| Hai un Seestar | attiva Alpaca nelle impostazioni avanzate dell'app |
| Hai un DWARF 3 | avvia il server `dwarfalp` creato dalla comunità e usa l'indirizzo del computer su cui gira |
| Hai una montatura o una camera classica | installa il driver ASCOM/Alpaca del produttore, oppure ASCOM Remote per portare in rete un driver ASCOM esistente |
| Il telescopio non viene trovato | scrivi il suo indirizzo: `--host 192.168.1.40 --port 32323`. La porta è nell'app o nelle impostazioni del driver |
| Il computer ha due reti (cavo e Wi-Fi) | spegni quella che il telescopio non usa, oppure indica `--host` |

**Come capisci che funziona.** Vedi almeno una camera. Annota dimensioni del sensore, posizione del focheggiatore e ordine dei filtri: te li chiederanno gli altri script.

Va bene qualsiasi telescopio o driver che parli [ASCOM Alpaca](https://ascom-standards.org): è uno standard aperto, non una marca.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato con il telescopio finto della raccolta (`tests/fake_telescope.py`).

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
