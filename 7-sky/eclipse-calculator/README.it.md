![eclipse-calculator](../../docs/covers/it/eclipse-calculator.png)

# eclipse-calculator

*[Read in English](README.md)*

**L'eclissi di Sole minuto per minuto, da casa tua.**

## Perché è utile

Gli orari dei giornali sono quelli della città più vicina. Per preparare un timelapse, o scegliere dove andare per la totalità, servono quelli del tuo posto esatto, e quanto è alto il Sole in quel momento.

## Come funziona

1. **Guarda da dove sei tu**: e non dal centro della Terra: per la Luna fa quasi un grado di differenza.
2. **Confronta i due dischi**: distanza e dimensione apparente, ogni cinque secondi.
3. **Dice la verità sull'orizzonte**: se il Sole tramonta durante lo spettacolo, lo segnala.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python eclipse_calculator.py --lat 41.9 --lon 12.5 --date 2027-08-02 --table 10
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: eclipse_calculator.py [-h] --lat LAT --lon LON [--height HEIGHT] --date DATE
                             [--table MINUTES]

Local circumstances of a solar eclipse.

options:
  -h, --help       show this help message and exit
  --lat LAT        latitude in degrees, north positive
  --lon LON        longitude in degrees, EAST positive
  --height HEIGHT  height above sea level in metres
  --date DATE
  --table MINUTES  also print a table every N minutes
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Solo posizione e data.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo luogo | `--lat`, `--lon` (est positivo) e, se sei in montagna, `--height`. Vicino al bordo della totalità usa tre decimali |
| Sei in viaggio | gli orari sono nel fuso del computer: impostalo su quello del posto, o fai la conversione |
| Montagne all'orizzonte | confronta "Sun at" con l'altezza vera del tuo orizzonte in quella direzione |

**Come capisci che funziona.** Confronta il massimo con quello pubblicato per la città più vicina: al massimo pochi minuti di differenza.

Non serve un telescopio. **Mai guardare il Sole, né puntarlo con un telescopio, senza un filtro solare certificato davanti all'obiettivo.**

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Per Luxor, il 2 agosto 2027, dà 6 minuti e 20 secondi di totalità, in accordo con i valori pubblicati.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
