#!/usr/bin/env python3
"""Entrypoint: copy the generated world-news poster to /output/entry.png.

The image is produced once by tools/make_image.py and committed to the repo at
assets/entry.png; this program copies those bytes unchanged so that every run
writes byte-identical output. Standard library only, no network, deterministic.
"""
import os
import shutil
import sys
from pathlib import Path

ASSET = Path(__file__).resolve().parent / "assets" / "entry.png"


def main() -> int:
    out_dir = os.environ.get("OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = Path(out_dir) / "entry.png"
    shutil.copyfile(ASSET, dest)
    data = dest.read_bytes()
    print(f"wrote {dest} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
