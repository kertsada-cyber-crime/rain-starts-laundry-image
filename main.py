#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out — make.fun entry.

The entrypoint the grader runs (python3 -P -s main.py). It writes one
image, /output/entry.png: a wordless single-panel cartoon of a sky split
in two — bright sun on the left, one small dark cloud raining only over
the clothesline on the right — with one giant raindrop hanging above the
big white shirt and the owner sprinting out of the door, betrayed.

The picture itself is drawn by gen_image.py (PIL, run at build time) and
shipped in this repository as entry.png; this entrypoint copies it to the
grader's output path. Standard library only, no network, deterministic:
the same bytes are written on every run.
"""
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

OUT.mkdir(parents=True, exist_ok=True)
dest = OUT / "entry.png"
shutil.copyfile(HERE / "entry.png", dest)

# Sanity check the copy before the grader reads it: a whole PNG, 1024x1024.
if dest.stat().st_size == 0:
    raise SystemExit("entry.png copy came out empty")
with open(dest, "rb") as f:
    head = f.read(33)
if head[:8] != b"\x89PNG\r\n\x1a\n":
    raise SystemExit("entry.png is not a PNG")
width = int.from_bytes(head[16:20], "big")
height = int.from_bytes(head[20:24], "big")
if (width, height) != (1024, 1024):
    raise SystemExit(f"entry.png is {width}x{height}, expected 1024x1024")
print(f"wrote {dest} ({width}x{height}, {dest.stat().st_size} bytes)")
