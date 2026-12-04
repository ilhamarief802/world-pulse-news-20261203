#!/usr/bin/env python3
"""Spherical projection of the Natural Earth land polygons, in pure stdlib.

Azimuthal-equidistant projection wrapped to a 2:1 rectangle: every land cell
keeps its true bearing and distance from the map centre, so story pins at their
real latitudes and longitudes land where a globe would put them, and the wrap
makes the whole world visible at once without an equirectangular stretch at the
poles. Output is a set of (x, y) grid cells, which the renderer paints.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GEOJSON = os.path.join(HERE, "..", "assets", "data", "land.geojson")

CLAT, CLON = 12.0, 10.0  # map centre: a little north, over Africa/Europe


def project(lat, lon, w, h):
    """Azimuthal equidistant from (CLAT, CLON), fitted to a w x h box."""
    lam = math.radians(lon - CLON)
    phi = math.radians(lat)
    p0 = math.radians(CLAT)
    cosc = math.sin(p0) * math.sin(phi) + math.cos(p0) * math.cos(phi) * math.cos(lam)
    cosc = max(-1.0, min(1.0, cosc))
    c = math.acos(cosc)
    k = 1.0 if c < 1e-9 else c / math.sin(c)
    x = k * math.cos(phi) * math.sin(lam)
    y = k * (math.cos(p0) * math.sin(phi) - math.sin(p0) * math.cos(phi) * math.cos(lam))
    return x, y


def build(w, h, samples_lat=520):
    land = json.load(open(GEOJSON))
    # find the projection's extent for the whole globe (antipode = max radius pi)
    rmax = math.pi
    # we clip to the rectangle, so scale by the largest |x| and |y| that fit
    sx = (w * 0.5) / rmax
    sy = (h * 0.5) / rmax
    s = min(sx, sy)
    cells = set()
    for feat in land["features"]:
        geom = feat["geometry"]
        gt = geom["type"]
        c = geom["coordinates"]
        if gt == "Polygon":
            polys = [c]                    # one polygon: its rings
        elif gt == "MultiPolygon":
            polys = c                      # each polygon: its rings
        else:
            continue
        for rings in polys:
            for ring in rings:             # every ring, holes included
                pts = []
                for lon, lat in ring:
                    x, y = project(lat, lon, w, h)
                    pts.append((x * s + w / 2, -y * s + h / 2))
            # scanline fill: for each grid row, fill between crossings
            ys = [p[1] for p in pts]
            y0, y1 = max(0, int(min(ys))), min(h - 1, int(max(ys)))
            for gy in range(y0, y1 + 1):
                cy = gy + 0.5
                xs = []
                n = len(pts)
                for i in range(n):
                    ax, ay = pts[i]
                    bx, by = pts[(i + 1) % n]
                    if (ay <= cy < by) or (by <= cy < ay):
                        t = (cy - ay) / (by - ay)
                        xs.append(ax + t * (bx - ax))
                xs.sort()
                for i in range(0, len(xs) - 1, 2):
                    a, b = xs[i], xs[i + 1]
                    for gx in range(max(0, int(a)), min(w, int(b) + 1)):
                        cells.add((gx, gy))
    return cells


if __name__ == "__main__":
    import sys
    w, h = int(sys.argv[1]), int(sys.argv[2])
    cells = build(w, h)
    print(len(cells), "cells of", w * h)
