#!/usr/bin/env python3
"""
job_queue.py - long jobs one after the other, all night, without babysitting

Write one command per line in a text file; the queue runs them in order. If a
job hangs it is stopped after its time limit, if it fails it is tried once more
at the end, and in the morning a CSV tells you how it went. The computer does
not fall asleep in the meantime.

    # tonight.txt         name | limit in minutes | command
    IC 434 | 60 | python siril_stack.py frames/IC434 --out results/IC434
    M 33   | 90 | python siril_stack.py frames/M33 --out results/M33

    python job_queue.py tonight.txt

You can add lines while it runs: the file is read again after each job. To stop
after the current job create a file called STOP next to the queue.

Author: Dino Baldi - MIT license
"""
import argparse
import csv
import datetime as dt
import os
import signal
import subprocess
import sys
import time

WINDOWS = os.name == "nt"


def read_queue(path, reported=set()):
    # `reported` lives between one call and the next: each wrong line is
    # announced only once, although the file is read again after every job
    jobs = []
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split("|", 2)]
            if len(parts) != 3 or not parts[1].replace(".", "", 1).isdigit():
                if line not in reported:
                    print(f"line {number} ignored, I expected: name | minutes | command", flush=True)
                reported.add(line)
                continue
            jobs.append((parts[0], float(parts[1]), parts[2]))
    return jobs


def stay_awake():
    """Ask the computer not to sleep. Returns something to keep alive.

    A Mac that fell asleep on its own made me lose five hours of processing.
    """
    try:
        if WINDOWS:
            import ctypes                               # "continuous" + "system required"
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
        elif sys.platform == "darwin":
            return subprocess.Popen(["caffeinate", "-is", "-w", str(os.getpid())])
        else:
            return subprocess.Popen(["systemd-inhibit", "--what=sleep", "--why=job queue",
                                     "tail", f"--pid={os.getpid()}", "-f", "/dev/null"])
    except OSError as e:
        print("I cannot keep the computer awake:", e)


def stop_everything(process):
    """Stop the job and the programs it started, not only the first one."""
    if WINDOWS:
        subprocess.run(["taskkill", "/f", "/t", "/pid", str(process.pid)], capture_output=True)
    else:
        try:
            os.killpg(process.pid, signal.SIGTERM)
            process.wait(10)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait()


def run(name, minutes, command, log_folder):
    """Run one job. Returns (result, minutes used)."""
    began = time.time()
    safe = "".join(c if c.isalnum() else "_" for c in name)
    # Its own process group (or console group): this way a hung job can be
    # stopped together with all its children.
    group = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {"start_new_session": True}
    with open(os.path.join(log_folder, f"{safe}.log"), "a", encoding="utf-8") as log:
        log.write(f"\n=== {dt.datetime.now():%Y-%m-%d %H:%M} {command}\n")
        log.flush()
        # shell=True: the queue is written by you, and you may want pipes and variables
        process = subprocess.Popen(command, shell=True, stdout=log, stderr=subprocess.STDOUT,
                                   stdin=subprocess.DEVNULL, **group)
        try:
            code = process.wait(minutes * 60)
            result = "ok" if code == 0 else f"error {code}"
        except subprocess.TimeoutExpired:
            stop_everything(process)
            result = "stopped, too long"
        except KeyboardInterrupt:
            stop_everything(process)
            raise
    return result, (time.time() - began) / 60


def main():
    parser = argparse.ArgumentParser(description="Run a list of long jobs, one at a time.")
    parser.add_argument("queue", help="text file: name | limit in minutes | command")
    parser.add_argument("--no-retry", action="store_true", help="do not try the failed jobs again")
    parser.add_argument("--wait-for-more", action="store_true", help="when the queue is empty wait for new lines")
    args = parser.parse_args()
    folder = os.path.dirname(os.path.abspath(args.queue))
    stop, logs = os.path.join(folder, "STOP"), os.path.join(folder, "logs")
    os.makedirs(logs, exist_ok=True)
    awake = stay_awake()        # noqa: F841 - it must stay alive until the end

    done, failed, seen = [], [], set()
    with open(os.path.join(folder, "results.csv"), "a", newline="", encoding="utf-8") as f:
        table = csv.writer(f)
        if f.tell() == 0:
            table.writerow(["when", "job", "attempt", "limit_min", "used_min", "result"])
        while True:
            if os.path.exists(stop):
                os.remove(stop)
                print("STOP found: I finish here")
                break
            job = next((j for j in read_queue(args.queue) if j not in seen), None)
            attempt = 1
            if job:
                seen.add(job)
            elif failed and not args.no_retry:
                # The second attempt comes when all the others are finished: often
                # the cause was temporary (network, memory), and time cures it.
                job, attempt = failed.pop(0), 2
            elif args.wait_for_more:
                time.sleep(20)
                continue
            else:
                break
            name, minutes, command = job
            print(f"{dt.datetime.now():%H:%M} {name} (attempt {attempt}, limit {minutes:g} min)", flush=True)
            result, used = run(name, minutes, command, logs)
            print(f"      {result}, {used:.1f} min", flush=True)
            table.writerow([f"{dt.datetime.now():%Y-%m-%d %H:%M}", name, attempt, minutes, round(used, 1), result])
            f.flush()                                   # readable at any moment, also after a blackout
            if result == "ok":
                done.append(name)
            elif attempt == 1:
                failed.append(job)
            else:
                print(f"      look at {os.path.join(logs, '')} to understand why")
    print(f"{len(done)} jobs finished well out of {len(seen)}")
    sys.exit(0 if len(done) == len(seen) else 1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Interrupted")
