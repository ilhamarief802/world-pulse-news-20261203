#!/usr/bin/env python3
"""Mechanical layout audit: nothing may leave the canvas or collide with text.

    audit.py [layout_module]        default worldpulse.layout_final

Renders with tracing on and reports, with exit code 1, every string that
  * crosses the canvas margin, or
  * overlaps another string's box by more than a thin tolerance.
The eye cannot see an 8.6 px overlap; this can.
"""
import importlib
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from worldpulse import theme as T

MARGIN = 6          # px of safe margin inside the canvas
OVERLAP_X = 2.0     # horizontal tolerance for two strings sharing a line
OVERLAP_Y = 1.0


def main(argv):
    mod_name = argv[0] if argv else "worldpulse.layout_final"
    mod = importlib.import_module(mod_name)
    news, nt = mod.load()
    T.TRACE = []
    mod.render(news, nt)
    trace = T.TRACE
    T.TRACE = None

    bad = []
    for (x0, y0, x1, y1, s) in trace:
        if x0 < MARGIN or x1 > T.W - MARGIN or y0 < 0 or y1 > T.H - MARGIN:
            bad.append(f"OUT OF CANVAS  y={y0:.0f} x={x0:.0f}..{x1:.0f}  {s[:64]!r}")

    # pairwise collisions, bucketed by row so this stays fast
    rows = {}
    for box in trace:
        rows.setdefault(round(box[1] / 4), []).append(box)
    flat = list(rows.items())
    for i in range(len(flat)):
        for j in range(i, min(i + 4, len(flat))):
            for a in flat[i][1]:
                for b in flat[j][1]:
                    if a is b:
                        continue
                    ox = min(a[2], b[2]) - max(a[0], b[0])
                    oy = min(a[3], b[3]) - max(a[1], b[1])
                    if ox > OVERLAP_X and oy > OVERLAP_Y:
                        # same line of different columns is legitimate only if
                        # the boxes really intersect; report the worst first
                        bad.append(f"OVERLAP {ox:.0f}x{oy:.0f}px  {a[4][:38]!r} <> {b[4][:38]!r}")

    print(f"strings traced: {len(trace)}")
    if bad:
        seen = set()
        n = 0
        for line in bad:
            if line in seen:
                continue
            seen.add(line)
            print(" " + line)
            n += 1
            if n >= 30:
                print(f" ... {len(bad) - n} more")
                break
        return 1
    print("layout audit: clean (no canvas overflow, no text collision)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
