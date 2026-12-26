![alpaca-bridge](../../docs/covers/it/alpaca-bridge.png)

# alpaca-bridge

*[Read in English](README.md)*

**Comanda dal divano il telescopio in giardino.**

## Perché è utile

Un telescopio in modalità Wi-Fi crea una sua piccola rete, e il computer di casa non la vede. Un piccolo computer collegato a entrambe le reti può passare i messaggi da una parte all'altra. I programmi non si accorgono di nulla: credono che il ponte sia il telescopio.

## Come funziona

1. **Finge**: risponde ai messaggi di ricerca al posto del telescopio.
2. **Passa i byte**: nei due sensi, senza interpretarli: per questo funziona con ogni modello.
3. **Resta acceso**: riparte da solo dopo ogni interruzione.

## Per cominciare

Niente da installare.

```bash
python alpaca_bridge.py 10.0.0.1 --port 32323
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: alpaca_bridge.py [-h] [--port PORT] [--listen LISTEN] [--listen-port LISTEN_PORT]
                        [--no-discovery]
                        telescope

Forward Alpaca traffic to a telescope, with patience.

positional arguments:
  telescope             address of the real telescope

options:
  -h, --help            show this help message and exit
  --port PORT           its Alpaca port (default 32323, Seestar)
  --listen LISTEN       address to listen on (default: all of them)
  --listen-port LISTEN_PORT
  --no-discovery        do not answer the Alpaca discovery
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Un piccolo computer (Raspberry Pi, vecchio portatile) che veda entrambe le reti: quella del telescopio e quella di casa.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo telescopio ha un altro indirizzo | è la prima parola dopo il nome dello script |
| La sua porta Alpaca non è 32323 | `--port`, e se verso casa ne vuoi una diversa `--listen-port` |
| Il computer di casa non deve trovarlo da solo | `--no-discovery`, e scrivi l'indirizzo a mano nel tuo programma |
| Vuoi che parta da solo | fanne un servizio (systemd) o un'attività pianificata: lo script non ha bisogno di nessuno davanti |

**Come capisci che funziona.** Dal computer di casa, `find_telescope.py --host INDIRIZZO-DEL-PONTE` mostra la tua camera.

Va bene ogni dispositivo Alpaca. **Sicurezza:** Alpaca non ha password. Chi raggiunge il ponte può muovere il telescopio: usalo solo nella rete di casa e non aprire mai la porta sul router.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato con il telescopio finto della raccolta (`tests/fake_telescope.py`) dietro il ponte; l'originale lavora già fra casa mia e il telescopio. La ricerca automatica su due reti diverse non è stata provata in questa versione.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
