#!/usr/bin/env python3
"""Two candidate world projections, both pure stdlib, to compare readability."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GEOJSON = os.path.join(HERE, "..", "assets", "data", "land.geojson")

LAT_MIN, LAT_MAX = -56.0, 84.0     # editoral crop: drop Antarctica, keep the Arctic rim
LON_MIN, LON_MAX = -180.0, 180.0


def eq_project(lat, lon):
    """Equirectangular, cropped to the editorial latitude band."""
    x = (lon - LON_MIN) / (LON_MAX - LON_MIN)
    y = (LAT_MAX - lat) / (LAT_MAX - LAT_MIN)
    return x, y


def robinson_project(lat, lon):
    """Robinson's table-interpolated projection: the classic newsroom world map."""
    X = [1.0000, 0.9986, 0.9954, 0.9900, 0.9822, 0.9730, 0.9600, 0.9427, 0.9216,
         0.8962, 0.8679, 0.8350, 0.7986, 0.7597, 0.7186, 0.6732, 0.6213, 0.5722,
         0.5322]
    Y = [0.0000, 0.0620, 0.1240, 0.1860, 0.2480, 0.3100, 0.3720, 0.4340, 0.4958,
         0.5571, 0.6176, 0.6769, 0.7346, 0.7903, 0.8435, 0.8936, 0.9394, 0.9761,
         1.0000]
    i = min(17, int(abs(lat) / 5.0))
    f = (abs(lat) / 5.0) - i
    xr = X[i] + (X[i + 1] - X[i]) * f
    yr = Y[i] + (Y[i + 1] - Y[i]) * f
    x = 0.5 + 0.5 * xr * (lon / 180.0)
    y = 0.5 - 0.5 * yr * (1 if lat >= 0 else -1)
    return x, y


def build(w, h, kind="eq", samples=1):
    land = json.load(open(GEOJSON))
    proj = eq_project if kind == "eq" else robinson_project
    if kind == "eq":
        # normalise the cropped band: eq_project already returns 0..1
        def to_px(lat, lon):
            x, y = eq_project(lat, lon)
            return x * w, y * h
    else:
        def to_px(lat, lon):
            x, y = robinson_project(lat, lon)
            return x * w, y * h
    cells = set()
    for feat in land["features"]:
        geom = feat["geometry"]
        gt, c = geom["type"], geom["coordinates"]
        if gt == "Polygon":
            polys = [c]
        elif gt == "MultiPolygon":
            polys = c
        else:
            continue
        for rings in polys:
            for ring in rings:
                pts = [to_px(lat, lon) for lon, lat in ring]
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


def pin(w, h, lat, lon, kind="eq"):
    if kind == "eq":
        x, y = eq_project(lat, lon)
    else:
        x, y = robinson_project(lat, lon)
        # robinson y is 0..1 over the full globe; our band is inside it
    if kind == "rob":
        # rescale the robinson band to the crop
        _, y0 = robinson_project(LAT_MAX, 0)
        _, y1 = robinson_project(LAT_MIN, 0)
        y = (y - y0) / (y1 - y0)
    return x * w, y * h
