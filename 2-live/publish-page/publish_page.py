#!/usr/bin/env python3
"""
publish_page.py - put a folder online for free, with no history behind it

Made for the live stack: every few minutes it sends the folder to a branch of a
GitHub repository, where GitHub Pages turns it into a web site. So friends can
follow the night from their sofa.

A normal "git push" every five minutes would keep every version of the picture
for ever: hundreds of megabytes in a few nights. Here the branch always contains
ONE commit, which is replaced each time.

    python publish_page.py live --repo git@github.com:you/my-live-page.git
    python publish_page.py live --repo ... --every 5       repeat every 5 minutes
    python publish_page.py live --repo ... --dry-run       show what would be sent

Because it replaces the branch, use a repository (or a branch) made for this
purpose. If the branch holds something it did not write, the script refuses.

Author: Dino Baldi - MIT license
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time

MARKER = ".published-by-publish_page"       # our signature, checked before replacing
PUBLIC = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".html", ".css", ".js", ".json", ".svg", ".mp4", ".txt")


def git(folder, *command, check=True):
    result = subprocess.run(["git", *command], cwd=folder, capture_output=True, text=True, timeout=300)
    if check and result.returncode:
        raise RuntimeError(f"git {command[0]}: {result.stderr.strip()[-300:]}")
    return result


def files_to_publish(folder):
    """Only the kinds of file that belong to a web page.

    A list of what is allowed is safer than a list of what is forbidden: raw
    frames carry the coordinates of your house, and a forgotten key or
    configuration file would be online in one minute.
    """
    for base, folders, names in os.walk(folder):
        folders[:] = [d for d in folders if not d.startswith(".")]
        for name in names:
            if name.lower().endswith(PUBLIC) and not name.startswith(".") and ".tmp." not in name:
                yield os.path.relpath(os.path.join(base, name), folder)


def check_branch(work, branch):
    """Refuse to replace a branch that we did not create."""
    listing = git(work, "ls-remote", "--heads", "origin", branch).stdout.strip()
    if not listing:
        return                              # it does not exist yet: nothing to lose
    git(work, "fetch", "-q", "--depth", "1", "origin", branch)
    names = git(work, "ls-tree", "--name-only", "FETCH_HEAD").stdout.split()
    if MARKER not in names:
        raise SystemExit(f"The branch '{branch}' contains something I did not write. I will not replace it: "
                         "choose another branch with --branch, or use an empty repository.")


def publish(folder, repo, branch):
    """Rebuild the branch from nothing in a temporary folder, then send it."""
    with tempfile.TemporaryDirectory() as work:
        git(work, "init", "-q")
        git(work, "remote", "add", "origin", repo)
        check_branch(work, branch)
        count = 0
        for name in files_to_publish(folder):
            target = os.path.join(work, name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(folder, name), target)
            count += 1
        if not count:
            raise RuntimeError(f"nothing to publish in {folder}")
        open(os.path.join(work, MARKER), "w").close()
        open(os.path.join(work, ".nojekyll"), "w").close()      # GitHub: serve the files as they are
        git(work, "checkout", "-q", "--orphan", branch)         # orphan = with no past
        git(work, "add", "-A")
        git(work, "commit", "-q", "-m", time.strftime("update %Y-%m-%d %H:%M"))
        git(work, "push", "-q", "--force", "origin", branch)
        return count


def main():
    parser = argparse.ArgumentParser(description="Publish a folder on GitHub Pages, one commit only.")
    parser.add_argument("folder")
    parser.add_argument("--repo", required=True, help="address of the repository, as for git clone")
    parser.add_argument("--branch", default="gh-pages", help="branch to replace (default gh-pages)")
    parser.add_argument("--every", type=float, help="repeat every N minutes")
    parser.add_argument("--dry-run", action="store_true", help="only list the files")
    args = parser.parse_args()
    if not os.path.isdir(args.folder):
        sys.exit(f"{args.folder} is not a folder")
    if args.dry_run:
        print("\n".join(sorted(files_to_publish(args.folder))) or "nothing to publish")
        return

    last = None
    while True:
        # the most recent modification tells whether there is anything new
        newest = max((os.path.getmtime(os.path.join(args.folder, n)) for n in files_to_publish(args.folder)), default=0)
        if newest != last:
            try:
                count = publish(args.folder, args.repo, args.branch)
                last = newest
                print(time.strftime("%H:%M:%S"), count, "files published", flush=True)
            except (RuntimeError, subprocess.TimeoutExpired) as e:
                print(time.strftime("%H:%M:%S"), "not published:", e, flush=True)
                if not args.every:
                    sys.exit(1)
        if not args.every:
            break
        time.sleep(args.every * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
