![publish-page](../../docs/covers/publish-page.png)

# publish-page

*[Leggi in italiano](README.it.md)*

**Your night online for friends, free and without a server.**

## Why it is useful

GitHub Pages publishes a folder as a web site for free. But a picture every five minutes, with normal commits, fills the repository in a few nights. Here the branch always contains only the last version.

## How it works

1. **Choose** - only web files go online. Never the FITS: their header contains the coordinates of your house.
2. **Rebuild from nothing** - one commit with no history.
3. **Refuse if in doubt** - if the branch contains something it did not write, it stops.

## Quick start

Nothing to install.

```bash
python publish_page.py live --repo git@github.com:you/my-live-page.git --dry-run
python publish_page.py live --repo git@github.com:you/my-live-page.git --every 5
```

<details>
<summary>All the options</summary>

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

## Make it work with your setup

**What you need.** A free GitHub account, git, and an empty repository only for the page.

| Your situation | What to do |
|---|---|
| Your repository | change the address after `--repo` |
| You already use `gh-pages` for something else | choose a new name with `--branch`, or better another repository |
| You do not use live-stack | give any folder that contains an `index.html` |
| You want it updated during the night | `--every 5` (minutes): GitHub is not faster than that |

**How you know that it works.** `--dry-run` lists what would go online. Read the list: it must contain no FITS.

It has nothing to do with the telescope: it publishes any folder. You need git with access to the repository, and Pages enabled on the `gh-pages` branch.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested with a local git repository, including the refusal to replace somebody else's branch.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
