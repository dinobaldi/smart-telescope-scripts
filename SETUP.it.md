# La scheda del tuo setup

*[Read in English](SETUP.md)*

Ho scritto questi script per il mio telescopio: un Seestar S50, con N.I.N.A. per le notti automatiche e Siril per l'elaborazione. Il tuo è diverso, e va bene così. Tutto ciò che cambia da un setup all'altro è un'**opzione** della riga di comando, oppure una riga del piano di [night-session](1-capture/night-session/README.it.md): il codice non va toccato.

Dedica dieci minuti a compilare questa scheda, una volta sola. Poi ogni pagina della raccolta ha una tabella, *Adattalo al tuo setup*, che ti dice dove scrivere questi numeri.

| Che cosa | Il mio Seestar S50 | Il tuo | Come trovarlo | Dove si usa |
|---|---|---|---|---|
| Focale (mm) | 250 | | scritta sul tubo; moltiplica per il riduttore o la Barlow | `--focal` |
| Dimensione dei pixel (micron) | 2.9 | | scheda tecnica del sensore; raddoppiala in bin 2 | `--pixel` |
| Mosaico dei colori | GRBG nei file dell'app | | intestazione di un FITS (`BAYERPAT`), o prova tutti e quattro | `--bayer` |
| Nome del sensore in Siril | ZWO Seestar S50 | | `spcc_list oscsensor` nella console di Siril | `--sensor` |
| Nome del filtro in Siril | ZWO Seestar LP | | `spcc_list oscfilter` | `--filter` di siril-stack |
| Ordine dei filtri | 0 = chiuso, 1 = IR-cut, 2 = LP | | [find-telescope](1-capture/find-telescope/README.it.md) | piano di night-session |
| Indirizzo e porta Alpaca | trovato da solo, 32323 | | [find-telescope](1-capture/find-telescope/README.it.md), o l'app | `--host`, `--port` |
| Focheggiatore: posizione abituale e passo | circa 1600, passo 30 | | [star-focus](1-capture/star-focus/README.it.md): comincia dall'1% della corsa | `--start`, `--step` |
| Montatura | altazimutale, o equatoriale con testa inclinata | | | durata delle pose |
| Posa migliore | 10-20 s | | [exposure-test](1-capture/exposure-test/README.it.md) | `--exposure` |
| Le pose hanno già il dark sottratto? | sì dall'app, no da N.I.N.A. | | un dark grezzo ha un livello ben sopra lo zero | `--dark` o `--no-calibration` |
| Latitudine e longitudine | | | qualsiasi mappa; est è positivo | `--lat`, `--lon` |

## Controlla il primo numero: la scala

    secondi d'arco per pixel = 206,265 x dimensione del pixel (micron) / focale (mm)

Per il Seestar S50: 206,265 x 2,9 / 250 = 2,39. Fai l'astrometria di una tua posa in Siril e confronta: se i due valori differiscono di oltre qualche per cento, uno dei tuoi numeri è sbagliato (spesso un riduttore dimenticato).

## Tre tipi di setup

**Seestar.** Attiva Alpaca nelle impostazioni avanzate dell'app e comincia da `find-telescope`. Tutti i valori predefiniti sono fatti per te.

**Un altro smart telescope.** Se parla Alpaca, comincia con `fast-capture --mode safe`. Se non lo parla, riprendi con la sua app, copia i file FITS sul computer e parti dal gruppo 3. Due cose da controllare: il mosaico dei colori, e se le pose sono già calibrate.

**Telescopio tradizionale con camera astronomica.** Continua a usare il tuo programma di ripresa. Il gruppo 1 serve solo se i tuoi dispositivi hanno driver Alpaca; `night-session` funziona con tutto ciò che N.I.N.A. sa comandare. Dal gruppo 3 in poi bastano i file FITS: indica `--focal` e `--pixel` se il tuo programma non li scrive.

## Un modo sicuro per cominciare

1. Copia dieci pose in una cartella di prova. Mai fare esperimenti sull'unica copia.
2. Usa `--dry-run`, `--check`, `--report-only` o `--list` dove esistono: mostrano che cosa succederebbe.
3. Cambia un'opzione per volta, e annota quella che funziona.
4. Tutto ciò che muove un motore provalo di giorno, o restando accanto al telescopio, senza niente che possa incastrarsi.
