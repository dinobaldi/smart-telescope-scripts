![sky-brightness](../../docs/covers/it/sky-brightness.png)

# sky-brightness

*[Read in English](README.md)*

**Quanto è buio il mio cielo? Lo strumento di misura è il telescopio.**

## Perché è utile

Un misuratore di cielo costa e guarda mezza volta celeste. Le tue pose contengono già la risposta, proprio nella direzione in cui puntavi. Puoi confrontare luoghi, stagioni, notti con e senza Luna.

## Come funziona

1. **Scarica le stelle di riferimento**: del satellite Gaia, e le conserva sul disco. Se un archivio è chiuso ne prova altri due.
2. **Le riconosce**: anche se la foto è ruotata, specchiata o centrata male.
3. **Calibra**: il segnale delle stelle contro la loro magnitudine nota.
4. **Misura il cielo**: meno il livello di nero del sensore, dato dai dark.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python sky_brightness.py frames --every 30 --dark darks --csv sky.csv
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: sky_brightness.py [-h] [--dark DARK] [--black BLACK] [--every EVERY] [--csv CSV]
                         [--focal FOCAL] [--pixel PIXEL] [--bayer BAYER]
                         frames

Sky brightness in magnitudes per square arcsecond.

positional arguments:
  frames         a raw frame, or a folder

options:
  -h, --help     show this help message and exit
  --dark DARK    darks with the same exposure: they give the black level
  --black BLACK  black level in ADU, if you know it (0 for frames already dark-subtracted)
  --every EVERY  in a folder, use one frame out of N
  --csv CSV      write the results also here
  --focal FOCAL  focal length in mm, if missing in the files
  --pixel PIXEL  pixel size in micron, if missing in the files
  --bayer BAYER  colour mosaic (RGGB, GRBG...), if missing or wrong in the files
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Pose grezze senza filtro o con IR-cut, e internet la prima volta in ogni zona del cielo.

| La tua situazione | Che cosa fare |
|---|---|
| Pose dell'app del Seestar | nient'altro: hanno già il dark sottratto |
| Qualsiasi altra camera | `--dark cartella`, oppure `--black` con il livello di un dark. Senza, il cielo sembra più chiaro di quello che è |
| L'intestazione non ha i dati dell'ottica | `--focal 400 --pixel 3.76` con i tuoi numeri |
| Filtro stretto | confronta solo con pose fatte con lo stesso filtro |
| Nei file mancano RA e Dec | risolvi una posa in Siril e salvala: basta quella |

**Come capisci che funziona.** Una città dà 18-19, la campagna 20-21, un posto davvero buio quasi 22. Un numero sopra 22 significa che il livello di nero è sbagliato.

Va bene qualsiasi posa grezza con RA, Dec, focale e dimensione dei pixel (oppure `--focal` e `--pixel`). Con un filtro stretto il numero non è confrontabile con quello dei misuratori, ma con le tue altre notti sì.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su un cielo inventato di magnitudine 20,00, misurato entro 0,1, e su sette pose vere che avevo già misurato con il mio script precedente: sei coincidono entro 0,1, una (filtro stretto, 45 stelle) differisce di 0,4. Quindi fidati della media di più pose, non di una sola. Gli archivi Gaia a volte sono chiusi: riprova più tardi, le stelle già scaricate restano sul disco.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
