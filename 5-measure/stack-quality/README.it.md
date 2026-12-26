![stack-quality](../../docs/covers/it/stack-quality.png)

# stack-quality

*[Read in English](README.md)*

**Quale stack è davvero migliore? Numeri invece di opinioni.**

## Perché è utile

Il filtro nuovo vale la spesa? Meglio pose da 10 o da 20 secondi? Le foto finite non possono rispondere, perché lo stiramento nasconde tutto. Il rapporto segnale/rumore sullo stack lineare sì. La colonna «per ora» toglie anche il vantaggio di chi ha semplicemente raccolto più luce.

## Come funziona

1. **Stessa zona di cielo**: indicata in RA e Dec, così inquadrature diverse non contano.
2. **Segnale**: nebulosa meno cielo vicino.
3. **Rumore**: misurato sul cielo vuoto, ignorando le stelle.
4. **Riporta a un'ora**: il rapporto cresce con la radice quadrata del tempo.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python stack_quality.py lp.fit ir.fit --object 85.235 -2.40 --sky 85.447 -2.42
python stack_quality.py stack.fit --object 520 830 --sky 200 300 --pixels
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: stack_quality.py [-h] --object RA DEC --sky RA DEC [--pixels] [--size SIZE]
                        stacks [stacks ...]

Compare the signal-to-noise ratio of linear stacks.

positional arguments:
  stacks           linear FITS files (not stretched)

options:
  -h, --help       show this help message and exit
  --object RA DEC
  --sky RA DEC
  --pixels         the numbers are x y, not RA Dec
  --size SIZE      side of the patches in pixels (default 60)
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Due o più stack LINEARI dello stesso oggetto, con lo stesso orientamento o con l'astrometria.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo oggetto | in Siril metti il mouse su una parte uniforme della nebulosa e copia RA e Dec in `--object`; fai lo stesso su una zona vuota per `--sky` |
| Stack senza astrometria | `--pixels` e coordinate x y, solo se le foto hanno la stessa inquadratura |
| Due telescopi diversi | i riquadri coprono aree di cielo diverse: scegli `--size` per quello con meno pixel e leggi il risultato con prudenza |
| Oggetto piccolo | abbassa `--size` |

**Come capisci che funziona.** Ripeti con un'altra zona di cielo: l'ordine degli stack non deve cambiare.

Va bene qualsiasi stack LINEARE, non stirato. Per usare RA e Dec deve avere l'astrometria.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su tre stack veri: dà gli stessi numeri delle mie misure precedenti.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
