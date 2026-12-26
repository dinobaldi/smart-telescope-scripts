![job-queue](../../docs/covers/job-queue.png)

# job-queue

*[Leggi in italiano](README.it.md)*

**Long jobs all night long, one after the other, without babysitting.**

## Why it is useful

Processing ten objects takes hours, and the program always hangs on the second one, two minutes after you go to bed. With a time limit for each job the others go on, and in the morning a table tells you what happened.

## How it works

1. **One line per job** - name, time limit, command.
2. **Stop what hangs** - together with the programs it had started.
3. **Try again at the end** - many errors are temporary.
4. **Keep the computer awake** - on Windows, macOS and Linux.

## Quick start

Nothing to install.

```bash
python job_queue.py tonight.txt
```

<details>
<summary>All the options</summary>

```text
usage: job_queue.py [-h] [--no-retry] [--wait-for-more] queue

Run a list of long jobs, one at a time.

positional arguments:
  queue            text file: name | limit in minutes | command

options:
  -h, --help       show this help message and exit
  --no-retry       do not try the failed jobs again
  --wait-for-more  when the queue is empty wait for new lines
```

</details>

## Make it work with your setup

**What you need.** Nothing special: only commands that already work when written by hand.

| Your situation | What to do |
|---|---|
| Your jobs last longer | the limit is the second column: write about three times the normal duration |
| Windows paths with spaces | put them in double quotes, as on the command line |
| One graphics card for everything | that is why the jobs run one at a time |
| You want to add jobs during the night | `--wait-for-more`, then add lines to the file |

**How you know that it works.** Put a very short job first (`test | 1 | python --version`) and look at `results.csv`.

It runs any command, also outside astronomy. Example of queue:

```text
# name | limit in minutes | command
IC 434 | 60 | python ../siril-stack/siril_stack.py frames/IC434 --out results/IC434
M 33   | 90 | python ../siril-stack/siril_stack.py frames/M33 --out results/M33
```

The commands are executed as they are written: only use queues written by you.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on macOS and Windows with jobs that succeed, fail and hang. Not tried on Linux.

The times on the cover are an example.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
