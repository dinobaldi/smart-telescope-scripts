#!/usr/bin/env python3
"""
siril_catalogs.py - the Gaia star catalogues for Siril, on your own disk

Plate solving and colour calibration normally ask a server on the internet. When
it is slow or closed, the night's processing stops. With the catalogues on the
disk everything works offline, and much faster.

    python siril_catalogs.py D:/SirilCatalogs --what stars     1.5 GB, plate solving
    python siril_catalogs.py D:/SirilCatalogs --what colour    many files, for SPCC
    python siril_catalogs.py D:/SirilCatalogs --list           only show names and sizes

They are the official files of the Siril team, published on Zenodo. An
interrupted download starts again from where it was; each file is checked before
being used.

Author: Dino Baldi - MIT license
"""
import argparse
import bz2
import hashlib
import json
import os
import sys
import urllib.error

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.web import open_url, read_url

RECORDS = {"stars": (14692304, ""), "colour": (14738271, "spcc")}      # Zenodo number, subfolder


def download(url, path):
    """Download with resume: the server is asked only for the missing part."""
    partial = path + ".part"
    start = os.path.getsize(partial) if os.path.exists(partial) else 0
    try:
        answer = open_url(url, 300, {"Range": f"bytes={start}-"} if start else None)
    except urllib.error.HTTPError as e:
        if e.code != 416:           # 416 = "nothing left to send": it was complete
            raise
    else:
        # 206 = the server accepts the resume; 200 = it starts again from zero
        with answer, open(partial, "ab" if answer.status == 206 else "wb") as f:
            while chunk := answer.read(1 << 20):
                f.write(chunk)
    os.replace(partial, path)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def install(record, name, folder):
    final = os.path.join(folder, name[:-len(".bz2")])
    if os.path.exists(final):
        print("already there:", final)
        return True
    url = f"https://zenodo.org/records/{record}/files/{name}"
    expected = read_url(url + ".sha256sum").decode().split()[0]
    archive = os.path.join(folder, name)
    for _ in range(3):
        if not os.path.exists(archive):
            download(url, archive)
        if sha256(archive) == expected:
            break
        print("damaged download, trying again:", name)
        os.remove(archive)
    else:
        return False
    # decompress aside and rename at the end: Siril never sees half a catalogue
    with bz2.open(archive, "rb") as source, open(final + ".part", "wb") as target:
        while chunk := source.read(1 << 22):
            target.write(chunk)
    os.replace(final + ".part", final)
    os.remove(archive)
    print(f"ok: {final} ({os.path.getsize(final) / 1e6:.0f} MB)", flush=True)
    return True


def main():
    parser = argparse.ArgumentParser(description="Download the Gaia catalogues for Siril 1.4.")
    parser.add_argument("folder")
    parser.add_argument("--what", choices=("stars", "colour", "all"), default="stars")
    parser.add_argument("--list", action="store_true", help="show names and sizes, download nothing")
    args = parser.parse_args()
    failed = 0
    for what, (record, sub) in RECORDS.items():
        if args.what not in (what, "all"):
            continue
        files = [f for f in json.loads(read_url(f"https://zenodo.org/api/records/{record}"))["files"]
                 if f["key"].endswith(".dat.bz2")]
        print(f"{what}: {len(files)} files, {sum(f['size'] for f in files) / 1e9:.1f} GB compressed")
        for f in sorted(files, key=lambda f: f["key"]):
            if args.list:
                print(f"  {f['size'] / 1e6:8.0f} MB  {f['key']}")
                continue
            folder = os.path.join(args.folder, sub)
            os.makedirs(folder, exist_ok=True)
            failed += not install(record, f["key"], folder)
    if failed:
        sys.exit(f"{failed} files could not be downloaded: run me again")
    if not args.list:
        print(f"Now use: siril_stack.py ... --catalog \"{args.folder}\"")


if __name__ == "__main__":
    main()
