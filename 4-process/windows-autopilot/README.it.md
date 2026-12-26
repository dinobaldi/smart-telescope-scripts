![windows-autopilot](../../docs/covers/it/windows-autopilot.png)

# windows-autopilot

*[Read in English](README.md)*

**Preme i pulsanti dei programmi che hanno solo pulsanti.**

## Perché è utile

Alcuni ottimi programmi di astronomia non hanno comandi e non si possono automatizzare. Questo modulo PowerShell fa ciò che faresti tu: legge lo schermo, fa clic, aspetta. I pulsanti vengono trovati dalla scritta e non da coordinate fisse, quindi spostare o ridimensionare la finestra non è un problema.

## Come funziona

1. **Legge**: l'OCR è già dentro Windows, niente da installare.
2. **Fa clic**: dopo mezzo secondo, così chi guarda capisce.
3. **Aspetta**: una parola («Finito») o che la finestra smetta di cambiare, sempre con un tempo massimo.
4. **È educato**: se qualcuno tocca mouse o tastiera si ferma, e riparte dopo un minuto di quiete.

## Per cominciare

Niente da installare.

```powershell
powershell -ExecutionPolicy Bypass -File example.ps1
```

## Adattalo al tuo setup

**Che cosa serve.** Windows 10 o 11, un utente collegato, lo schermo non bloccato, e installata in Windows la lingua OCR del programma.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo programma | cambia il titolo in `Wait-Window`: gli asterischi significano «qualsiasi cosa» |
| La tua lingua | scrivi le etichette come le vedi sul TUO schermo |
| Icone senza scritta | `Invoke-Click $window X Y`, con la distanza in pixel dall'angolo in alto a sinistra della finestra |
| Computer lento | alza `-Seconds` e `-Minutes` |
| Il programma non dice quando ha finito | `Wait-Still` al posto di `Wait-Text` |

**Come capisci che funziona.** Guardalo lavorare una volta dall'inizio alla fine prima di lasciarlo solo.

Windows 10 e 11 con Windows PowerShell 5.1. Guida qualsiasi programma con scritte visibili. Controlla che la licenza del programma permetta l'automazione.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Nasce dagli script che premono i pulsanti per me sul mio computer Windows. Di questa versione riordinata ho provato su Windows il caricamento e la lettura delle scritte, con le loro posizioni; **clic e attese non sono ancora stati ripetuti**: prova prima l'esempio con il Blocco note.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
