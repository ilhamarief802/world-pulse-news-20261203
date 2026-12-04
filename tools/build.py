#!/usr/bin/env python3
"""Draw the WORLD PULSE plate (needs Pillow — run in the venv, never in the grader).

    ../.venv/bin/python tools/build.py                 # writes entry.png in the root
    ../.venv/bin/python tools/build.py --candidate a --out /tmp/a

Deterministic: fixed data, fixed fonts, no clock, no network.  Two runs must give
the same SHA-256 — that is checked by tools/verify.py.
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from worldpulse import layout_a, layout_c, layout_final  # noqa: E402

CANDIDATES = {"a": layout_a, "c": layout_c, "final": layout_final}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default="final", choices=sorted(CANDIDATES))
    ap.add_argument("--out", default=ROOT)
    args = ap.parse_args(argv)

    mod = CANDIDATES[args.candidate]
    news, nt = mod.load()
    if len(news["stories"]) < 30 or len(nt["rows"]) < 3:
        print(f"build: data is short ({len(news['stories'])} stories, "
              f"{len(nt['rows'])} context rows) — refusing to draw", file=sys.stderr)
        return 2
    img = mod.render(news, nt)
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "entry.png")
    img.save(path, format="PNG", optimize=True)
    print(f"wrote {path} ({img.size[0]}x{img.size[1]}, {os.path.getsize(path)} bytes, "
          f"candidate {args.candidate})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
