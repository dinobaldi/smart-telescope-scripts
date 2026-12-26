![planet-planner](../../docs/covers/it/planet-planner.png)

# planet-planner

*[Read in English](README.md)*

**Quando conviene puntare un pianeta, e quanto sarà grande.**

## Perché è utile

Con un telescopio corto Giove è grande come una parola su una pagina: circa venti pixel. Meglio saperlo prima di prendere freddo, e scegliere la settimana in cui è più grande e più alto. La colonna che conta è l'ultima.

## Come funziona

1. **Segue la notte**: ogni cinque minuti da mezzogiorno a mezzogiorno.
2. **Tiene le ore buone**: cielo buio e pianeta abbastanza alto.
3. **Converte in pixel**: con la tua focale e il tuo sensore.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python planet_planner.py --lat 41.9 --lon 12.5 --focal 250 --pixel 2.9
python planet_planner.py --lat 41.9 --lon 12.5 --nights 90 --step 10
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: planet_planner.py [-h] --lat LAT --lon LON [--height HEIGHT] [--focal FOCAL]
                         [--pixel PIXEL] [--date DATE] [--nights NIGHTS] [--step STEP]
                         [--min-altitude MIN_ALTITUDE]

When, how high and how large the planets are.

options:
  -h, --help            show this help message and exit
  --lat LAT             latitude in degrees, north positive
  --lon LON             longitude in degrees, EAST positive
  --height HEIGHT       height above sea level in metres
  --focal FOCAL         focal length in mm (default 250)
  --pixel PIXEL         pixel size in micron (default 2.9)
  --date DATE           YYYY-MM-DD, the evening
  --nights NIGHTS
  --step STEP           look at one night out of N
  --min-altitude MIN_ALTITUDE
                        lower than this the air ruins everything (default 15 degrees)
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** La tua posizione, la focale e la dimensione dei pixel della camera.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo luogo | `--lat`, `--lon`: est positivo, ovest negativo. Basta un decimale |
| La tua ottica | `--focal`, compresi Barlow o riduttore: 1000 mm con una Barlow 2x fanno 2000 |
| La tua camera | `--pixel`, moltiplicato per 2 se usi il bin 2 |
| Alberi o palazzi | `--min-altitude 30` |
| Prepari un viaggio | cambia `--lat`, `--lon` e `--date` |

**Come capisci che funziona.** La riga in alto dice quanti secondi d'arco vede un pixel: deve essere uguale alla scala data dall'astrometria.

Va bene qualsiasi telescopio: cambia `--focal` e `--pixel`. Funziona senza internet.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

La risposta in copertina è vera.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
