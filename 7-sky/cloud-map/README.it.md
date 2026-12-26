![cloud-map](../../docs/covers/it/cloud-map.png)

# cloud-map

*[Read in English](README.md)*

**Le nuvole vere sopra la tua zona, aggiornate ogni dieci minuti.**

## Perché è utile

Una previsione è un'opinione, una foto da satellite è un fatto. Un'occhiata e sai se la schiarita sta arrivando o se ne va. Di notte le nubi basse e la nebbia, le grandi nemiche, si vedono in azzurro sopra le luci delle città.

## Come funziona

1. **Chiede a EUMETSAT**: l'immagine del satellite Meteosat, con uno standard pubblico (WMS).
2. **Aggiunge confini e coste**: e un cerchio sulla tua zona.
3. **Protegge l'indirizzo**: le coordinate inviate sono arrotondate a circa 10 km.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python cloud_map.py --lat 41.9 --lon 12.5 --out clouds.jpg
python cloud_map.py --lat 41.9 --lon 12.5 --out clouds.jpg --every 10
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: cloud_map.py [-h] --lat LAT --lon LON [--size SIZE] [--pixels PIXELS] [--out OUT]
                    [--every EVERY]

Latest Meteosat picture around your site.

options:
  -h, --help       show this help message and exit
  --lat LAT
  --lon LON        east positive
  --size SIZE      side of the area in km (default 300)
  --pixels PIXELS
  --out OUT
  --every EVERY    refresh every N minutes (10 is enough: the satellite is no faster)
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Internet, e un luogo visto da Meteosat (Europa, Africa, Medio Oriente, Atlantico).

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo luogo | `--lat`, `--lon`: est positivo |
| Vuoi vedere arrivare le nuvole da lontano | `--size 1000` (chilometri) |
| Vivi in America, Asia o Oceania | questo satellite non ti vede: l'indirizzo del servizio e il nome dello strato sono in cima allo script, da cambiare con quelli della tua regione |
| La vuoi su un monitor a parete | `--every 10` e qualsiasi programma che mostri una foto che cambia |

**Come capisci che funziona.** Coste e confini sono quelli della tua zona, e l'ora sull'immagine è recente.

Non serve un telescopio. Copre Europa, Africa e Atlantico.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato sul servizio vero. In copertina: l'Italia centrale, in una sera serena. Immagini © EUMETSAT.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
