![starless-finish](../../docs/covers/it/starless-finish.png)

# starless-finish

*[Read in English](README.md)*

**La rifinitura, fatta sempre allo stesso modo.**

## Perché è utile

Prende i due file lineari di [siril-starless](../siril-starless/README.it.md) e fa in pochi secondi ciò che richiede una serata di maschere e livelli. L'idea è semplice: decidere dov'è la nebulosa, e trattare cielo e nebulosa in modo diverso.

## Come funziona

1. **Appiana**: con una superficie morbida calcolata solo sul cielo.
2. **Mappa la nebulosa**: 0 = cielo, 1 = nebulosa: la usano tutti i passaggi seguenti.
3. **Toglie il rumore**: molto dal colore, poco dalla luce, quasi niente dalla nebulosa.
4. **Stira**: il cielo arriva esattamente alla luminosità che chiedi.
5. **Ripara le stelle**: chiude i piccoli anelli lasciati da StarNet.

## Per cominciare

```bash
pip install -r ../../requirements.txt     # solo la prima volta
```

```bash
python starless_finish.py starless_base.fit starmask_base.fit --out final
python starless_finish.py starless_base.fit starmask_base.fit --out final --sky 0.10 --strength 1.3
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: starless_finish.py [-h] --out OUT [--sky SKY] [--strength STRENGTH]
                          [--trim TOP BOTTOM LEFT RIGHT]
                          starless stars

Combine a starless nebula and its stars into a finished picture.

positional arguments:
  starless              linear FITS without stars
  stars                 linear FITS with only the stars

options:
  -h, --help            show this help message and exit
  --out OUT             output name without extension (.tif and .jpg are written)
  --sky SKY             brightness of the sky, 0-1 (default 0.13)
  --strength STRENGTH   more than 1 = stronger stretch
  --trim TOP BOTTOM LEFT RIGHT
                        pixels to cut from the borders, where few frames overlap
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Due FITS lineari della stessa dimensione: uno senza stelle, uno con le sole stelle.

| La tua situazione | Che cosa fare |
|---|---|
| Usi un altro programma per togliere le stelle | va bene, purché i file siano lineari: non stirati |
| Il tuo cielo è più chiaro o più scuro | `--sky` è la luminosità che vuoi, non quella che hai |
| Poca luce in totale (meno di un'ora) | lo stiramento si addolcisce da solo; se vedi ancora grana, `--strength 0.8` |
| Molte ore di luce | `--strength 1.2` o più |
| Bordi brutti | `--trim sopra sotto sinistra destra`, in pixel |

**Come capisci che funziona.** Il cielo deve avere ovunque lo stesso colore, e intorno alle stelle brillanti non devono esserci anelli.

Va bene qualsiasi coppia senza stelle/stelle in FITS lineare, anche fatta con altri programmi.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato su stack veri, da quattro minuti a diverse ore di luce. Con poca luce lo stiramento si addolcisce da solo: con quattro minuti la prima versione mostrava più grana che nebulosa.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
