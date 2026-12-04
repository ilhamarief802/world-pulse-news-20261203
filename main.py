#!/usr/bin/env python3
"""WORLD PULSE — entrypoint (Python 3.13, standard library only).

The plate is drawn ahead of time by tools/build.py and committed as entry.png
beside this file; this program copies it to the output directory and then checks
its own work against the gate's limits.  Nothing here reads the network, the
clock or the environment beyond MAKEFUN_OUTPUT_DIR, so both graded runs write
identical bytes.

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

MAX_BYTES = 1048576      # the gate's cap
MAX_DIM = 1024           # the gate's cap, both axes
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def inspect(data):
    """Return (width, height) from the IHDR chunk, or raise ValueError."""
    if len(data) < 33 or data[:8] != PNG_SIG:
        raise ValueError("not a PNG (signature missing)")
    if data[12:16] != b"IHDR":
        raise ValueError("first chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if not data.rstrip().endswith(b"IEND\xaeB`\x82"):
        raise ValueError("no IEND chunk: the file is truncated")
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        with open(SOURCE, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        print(f"main.py: cannot read {SOURCE}: {exc}", file=sys.stderr)
        return 2

    try:
        width, height = inspect(data)
    except ValueError as exc:
        print(f"main.py: entry.png is unusable: {exc}", file=sys.stderr)
        return 1

    if len(data) > MAX_BYTES:
        print(f"main.py: entry.png is {len(data)} bytes, over the {MAX_BYTES} cap",
              file=sys.stderr)
        return 1
    if width > MAX_DIM or height > MAX_DIM:
        print(f"main.py: entry.png is {width}x{height}, over the {MAX_DIM}px cap",
              file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as fh:
        fh.write(data)

    print(f"wrote {target} — {width}x{height}, {len(data)} bytes, "
          f"verified PNG (IHDR + IEND)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
