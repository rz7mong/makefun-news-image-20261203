#!/usr/bin/env python3
"""Copy the pre-rendered entry.png to the grader output directory.

The competition contract is: the program writes one image to
$MAKEFUN_OUTPUT_DIR/entry.png. The image is committed in this repo, so
this script only copies it -- standard library only, no image
generation, and no writes into this directory (which is read-only
under the grader). Safe to run as `python3 -P -s main.py` from any
working directory.
"""
import hashlib
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or HERE)
    src = HERE / "entry.png"
    dst = out_dir / "entry.png"
    if src.resolve() != dst.resolve():
        shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    data = dst.read_bytes()
    print(f"entry.png: {len(data)} bytes")
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
