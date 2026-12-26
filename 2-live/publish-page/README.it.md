![publish-page](../../docs/covers/it/publish-page.png)

# publish-page

*[Read in English](README.md)*

**La tua notte online per gli amici, gratis e senza server.**

## Perché è utile

GitHub Pages pubblica gratis una cartella come sito web. Ma una foto ogni cinque minuti, con i commit normali, riempie il repository in poche notti. Qui il ramo contiene sempre e soltanto l'ultima versione.

## Come funziona

1. **Sceglie**: online vanno solo i file web. Mai i FITS: nell'intestazione ci sono le coordinate di casa tua.
2. **Ricostruisce da zero**: un solo commit, senza storia.
3. **Nel dubbio rifiuta**: se il ramo contiene qualcosa che non ha scritto lui, si ferma.

## Per cominciare

Niente da installare.

```bash
python publish_page.py live --repo git@github.com:you/my-live-page.git --dry-run
python publish_page.py live --repo git@github.com:you/my-live-page.git --every 5
```

<details>
<summary>Tutte le opzioni (in inglese, come le mostra il programma)</summary>

```text
usage: publish_page.py [-h] --repo REPO [--branch BRANCH] [--every EVERY] [--dry-run] folder

Publish a folder on GitHub Pages, one commit only.

positional arguments:
  folder

options:
  -h, --help       show this help message and exit
  --repo REPO      address of the repository, as for git clone
  --branch BRANCH  branch to replace (default gh-pages)
  --every EVERY    repeat every N minutes
  --dry-run        only list the files
```

</details>

## Adattalo al tuo setup

**Che cosa serve.** Un account GitHub gratuito, git e un repository vuoto dedicato alla pagina.

| La tua situazione | Che cosa fare |
|---|---|
| Il tuo repository | cambia l'indirizzo dopo `--repo` |
| Usi già `gh-pages` per altro | scegli un nome nuovo con `--branch` o, meglio, un altro repository |
| Non usi live-stack | indica qualsiasi cartella che contenga un `index.html` |
| La vuoi aggiornata durante la notte | `--every 5` (minuti): GitHub non è più veloce di così |

**Come capisci che funziona.** `--dry-run` elenca ciò che andrebbe online. Leggi l'elenco: non deve contenere FITS.

Non dipende dal telescopio: pubblica qualsiasi cartella. Servono git con accesso al repository e Pages attivato sul ramo `gh-pages`.

È la prima volta? Compila la [scheda del tuo setup](../../SETUP.it.md): raccoglie in un posto solo i numeri che tutti questi script chiedono.

## Che cosa è stato provato

Provato con un repository git locale, compreso il rifiuto di sostituire il ramo di qualcun altro.

---

[Torna alla raccolta](../../README.it.md) · Autore: Dino Baldi · licenza MIT
