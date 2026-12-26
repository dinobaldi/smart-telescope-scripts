![sensor-gain](../../docs/covers/it/sensor-gain.png)

# sensor-gain

*[Read in English](README.md)*

**Quanti elettroni vale un'unità della mia camera?**

## Perché è utile

Conoscere il guadagno significa sapere quanti fotoni raccogli davvero, e se la posa è abbastanza lunga da coprire il rumore dell'elettronica. I produttori di smart telescope non lo scrivono, ma le pose lo sanno.

## Come funziona

1. **Prende coppie di pose consecutive**: sottraendole spariscono nebulosa e difetti: resta solo il rumore casuale.
2. **Disegna il rumore contro la luce**: la fisica dice che deve venire una retta.
3. **Legge la pendenza**: quello è il guadagno.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python sensor_gain.py frames --dark darks --plot curve.png
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: sensor_gain.py [-h] [--dark DARK] [--pairs PAIRS] [--plot PLOT] frames [frames ...]

Measure the gain of a camera from ordinary frames.

positional arguments:
  frames         folders with raw frames, all with the same gain setting

options:
  -h, --help     show this help message and exit
  --dark DARK    folder with darks: they add the black level and the readout noise
  --pairs PAIRS  pairs of frames to use (default 60)
  --plot PLOT    save the curve as a picture
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Pose grezze con lo stesso guadagno, ma con cielo di luminosità diversa.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo cielo non cambia mai | fai dieci pose al crepuscolo, mentre si fa buio: l'informazione sta lì |
| Pose già calibrate dal telescopio | la pendenza resta giusta, il punto di partenza no |
| Più impostazioni di guadagno | una cartella e una curva per ciascuna |
| Hai i flat | coppie di flat di durata diversa funzionano ancora meglio |

**Come capisci che funziona.** I punti seguono la retta. Se in alto piegano sei vicino alla saturazione; se sono tutti ammucchiati serve più varietà.

Vanno bene pose grezze con la stessa impostazione di guadagno ma con cieli di luminosità diversa: mettine alcune prese al crepuscolo. Se il livello è sempre uguale, lo script lo dice invece di inventare un numero.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su una notte vera (il grafico in copertina) e su una camera inventata con guadagno noto.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
