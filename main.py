#!/usr/bin/env python3
"""Build entry.png for the news-image-20261203 entry.

Runs gen_image.py (which renders the page) and copies its output to
entry.png. Standard library only; safe to run as `python3 -P -s main.py`.
"""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    subprocess.run([sys.executable, str(HERE / "gen_image.py")],
                   check=True)
    src = HERE / ".gen_entry.png"
    dst = HERE / "entry.png"
    shutil.copyfile(src, dst)
    data = dst.read_bytes()
    print(f"entry.png: {len(data)} bytes")
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
