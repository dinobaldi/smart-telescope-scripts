![siril-starless](../../docs/covers/it/siril-starless.png)

# siril-starless

*[Read in English](README.md)*

**Stelle da una parte, nebulosa dall'altra: a ciascuna il suo stiramento.**

## Perché è utile

Una nebulosa debole vuole uno stiramento forte, ma allora le stelle diventano palle di neve. Separandole non devi più scegliere. Per i filtri a doppia banda c'è anche la tavolozza HOO, con l'idrogeno in rosso e l'ossigeno in verde-azzurro.

## Come funziona

1. **Separa**: con StarNet, chiamato da Siril.
2. **Stira**: le due immagini con curve diverse.
3. **Ricompone**: con la formula «screen», che non brucia mai i bianchi.

## Per cominciare

Niente da installare.

```bash
python siril_starless.py cleaned.fit --out variants --starnet /path/to/starnet2
python siril_starless.py cleaned.fit --out variants --versions nebula hoo
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: siril_starless.py [-h] --out OUT
                         [--versions {natural,nebula,hoo} [{natural,nebula,hoo} ...]]
                         [--starnet STARNET] [--calibrate] [--sky SKY] [--dry-run] [--siril SIRIL]
                         [--catalog CATALOG] [--sensor SENSOR] [--filter FILTER] [--memory MEMORY]
                         [--cpu CPU]
                         stack

Starless versions of a linear stack, with Siril and StarNet.

positional arguments:
  stack                 linear stack, gradient already removed (cleaned.fit of siril_stack.py)

options:
  -h, --help            show this help message and exit
  --out OUT
  --versions {natural,nebula,hoo} [{natural,nebula,hoo} ...]
  --starnet STARNET     path of the StarNet program, if not already set in Siril
  --calibrate           also calibrate the colours (best with --catalog, --sensor and --filter)
  --sky SKY             brightness of the sky (default 0.20)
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

**Che cosa serve.** Siril 1.4, StarNet e lo stack lineare senza gradiente (`cleaned.fit` di siril-stack è perfetto).

| La tua situazione | Che cosa fare |
|---|---|
| Siril non conosce ancora StarNet | `--starnet percorso/di/starnet2`, oppure impostalo una volta nelle preferenze di Siril |
| Filtro a doppia banda (LP, L-eXtreme, SV220...) | aggiungi `hoo` a `--versions` |
| Filtro normale o IR-cut | usa solo `natural` e `nebula`: senza la riga dell'ossigeno HOO sarebbe inventato |
| I colori non sono ancora calibrati | `--calibrate --catalog cartella --sensor "..." --filter "..."`, con gli stessi nomi usati in siril-stack |
| Cielo inquinato | abbassa `--sky` (0,12-0,15): un fondo scuro nasconde il gradiente rimasto |
| Galassie e ammassi | c'è poco da guadagnare: qui le stelle fanno parte del soggetto |

**Come capisci che funziona.** Apri `starless_base.fit`: niente stelle, e niente buchi scuri al loro posto.

Va bene qualsiasi stack lineare. `hoo` ha senso solo con un filtro a doppia banda (H-alfa + OIII).

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Con Siril 1.4.5 e StarNet 2 su Windows, tutte e tre le versioni, su uno stack vero di NGC 281. Con l'archivio internet dei colori chiuso, è andato avanti da solo.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
