![siril-catalogs](../../docs/covers/it/siril-catalogs.png)

# siril-catalogs

*[Read in English](README.md)*

**I cataloghi di stelle sul tuo disco: Siril lavora anche senza internet.**

## Perché è utile

Astrometria e calibrazione dei colori chiedono le stelle a server lontani. Sono servizi gratuiti, a volte lenti o chiusi: la sera in cui ho scritto questa pagina l'archivio principale era fermo. Con i cataloghi ufficiali di Siril sul disco il problema sparisce.

## Come funziona

1. **Chiede l'elenco a Zenodo**: l'archivio pubblico dove li pubblica il gruppo di Siril.
2. **Riprende**: uno scaricamento interrotto riparte da dove era arrivato.
3. **Controlla**: l'impronta (SHA-256) di ogni file, prima di usarlo.

## Per cominciare

Niente da installare.

```bash
python siril_catalogs.py D:/Catalogs --list
python siril_catalogs.py D:/Catalogs --what stars
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: siril_catalogs.py [-h] [--what {stars,colour,all}] [--list] folder

Download the Gaia catalogues for Siril 1.4.

positional arguments:
  folder

options:
  -h, --help            show this help message and exit
  --what {stars,colour,all}
  --list                show names and sizes, download nothing
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Spazio sul disco: un paio di GB per `stars`, molto di più per `colour`.

| La tua situazione | Che cosa fare |
|---|---|
| Vuoi solo l'astrometria senza internet | `--what stars` |
| Vuoi i colori SPCC senza internet | `--what all` |
| Il disco è su un altro computer | scarica una volta e copia la cartella: i file sono uguali per ogni sistema |
| Usi Siril a mano | scrivi i due percorsi nelle preferenze di Siril, dove chiede i cataloghi Gaia locali |

**Come capisci che funziona.** Lancia siril-stack con `--catalog cartella` e `--sensor`: con il catalogo `colour` l'ultima riga dice "Colour: SPCC".

Non dipende dal telescopio. A quasi tutti basta `stars`.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Uso da giorni questi cataloghi, scaricati con lo script da cui nasce questo. Con questa versione ho provato l'elenco sull'archivio vero, su macOS e Windows, ma non ho ripetuto lo scaricamento completo.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
