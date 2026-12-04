#!/usr/bin/env python3
"""WORLD PULSE — the map layer.

Natural Earth land polygons rasterised through an equirectangular or Robinson
projection, then tinted as a premium atlas plate: deep sea, a faint graticule,
a soft landmass with a lighter coastline.  Deterministic; pixels come from data.
"""
import json
import os

from PIL import Image, ImageDraw

from . import theme

HERE = os.path.dirname(os.path.abspath(__file__))
GEOJSON = os.path.join(HERE, "..", "..", "assets", "data", "land.geojson")

LAT_MAX, LAT_MIN = 84.0, -56.0
CENTRAL_LON = 10.0          # newsroom meridian: Africa/Europe centred, Pacific split

_ROB_X = [1.0000, 0.9986, 0.9954, 0.9900, 0.9822, 0.9730, 0.9600, 0.9427, 0.9216,
          0.8962, 0.8679, 0.8350, 0.7986, 0.7597, 0.7186, 0.6732, 0.6213, 0.5722,
          0.5322]
_ROB_Y = [0.0000, 0.0620, 0.1240, 0.1860, 0.2480, 0.3100, 0.3720, 0.4340, 0.4958,
          0.5571, 0.6176, 0.6769, 0.7346, 0.7903, 0.8435, 0.8936, 0.9394, 0.9761,
          1.0000]


def _robinson_band(lat):
    i = min(17, int(abs(lat) / 5.0))
    f = (abs(lat) / 5.0) - i
    xr = _ROB_X[i] + (_ROB_X[i + 1] - _ROB_X[i]) * f
    yr = _ROB_Y[i] + (_ROB_Y[i + 1] - _ROB_Y[i]) * f
    return xr, yr * (1 if lat >= 0 else -1)


_Y0 = _robinson_band(LAT_MAX)[1]
_Y1 = _robinson_band(LAT_MIN)[1]


def _wrap_lon(lon):
    """Shift a longitude so the plate is centred on CENTRAL_LON."""
    v = lon - CENTRAL_LON
    while v > 180.0:
        v -= 360.0
    while v < -180.0:
        v += 360.0
    return v


def make_projector(kind):
    """Return project(lat, lon) -> (u, v) in 0..1 over the cropped band."""
    if kind == "eq":
        def project(lat, lon):
            return (_wrap_lon(lon) + 180.0) / 360.0, (LAT_MAX - lat) / (LAT_MAX - LAT_MIN)
        return project

    def project(lat, lon):
        xr, yr = _robinson_band(lat)
        u = 0.5 + 0.5 * xr * (_wrap_lon(lon) / 180.0)
        v = (yr - _Y0) / (_Y1 - _Y0)
        return u, v
    return project


_mask_cache = {}


def land_mask(w, h, kind="eq"):
    """A set of (x, y) land cells for the given plate size."""
    key = (w, h, kind)
    if key in _mask_cache:
        return _mask_cache[key]
    project = make_projector(kind)
    land = json.load(open(GEOJSON))
    cells = set()
    for feat in land["features"]:
        geom = feat["geometry"]
        gt, c = geom["type"], geom["coordinates"]
        polys = [c] if gt == "Polygon" else (c if gt == "MultiPolygon" else [])
        for rings in polys:
            for ring in rings:
                pts = []
                for lon, lat in ring:
                    u, v = project(lat, lon)
                    pts.append((u * w, v * h))
                ys = [p[1] for p in pts]
                y0, y1 = max(0, int(min(ys))), min(h - 1, int(max(ys)))
                n = len(pts)
                for gy in range(y0, y1 + 1):
                    cy = gy + 0.5
                    xs = []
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
    _mask_cache[key] = cells
    return cells


def draw_graticule(draw, x, y, w, h, project, step_lon=30, step_lat=20,
                   fill=theme.RULE_SOFT):
    """Faint meridians and parallels, drawn as thin paths."""
    lon = -180
    while lon <= 180:
        pts = []
        lat = LAT_MIN
        while lat <= LAT_MAX:
            u, v = project(lat, lon)
            pts.append((x + u * w, y + v * h))
            lat += 4
        draw.line(pts, fill=fill, width=1)
        lon += step_lon
    lat = -40
    while lat <= LAT_MAX:
        pts = []
        lon_p = -180
        while lon_p <= 180:
            u, v = project(lat, lon_p)
            pts.append((x + u * w, y + v * h))
            lon_p += 6
        draw.line(pts, fill=fill, width=1)
        lat += step_lat


def draw_plate(img, box, kind="eq", sea=(11, 24, 42), land=(28, 52, 78),
               coast=(58, 88, 116), graticule=theme.RULE_SOFT, coastline=True):
    """Paint the map plate into `box` = (x, y, w, h) on `img`.

    Returns project(lat, lon) -> absolute (px, py) so callers can pin stories.
    """
    x, y, w, h = box
    draw = ImageDraw.Draw(img)
    draw.rectangle([x, y, x + w, y + h], fill=sea)

    project = make_projector(kind)

    def to_px(lat, lon):
        u, v = project(lat, lon)
        return x + u * w, y + v * h

    draw_graticule(draw, x, y, w, h, project, fill=graticule)

    cells = land_mask(w, h, kind)
    px = img.load()
    for (cx, cy) in cells:
        px[x + cx, y + cy] = land

    if coastline:
        edge = []
        for (cx, cy) in cells:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (cx + dx, cy + dy) not in cells:
                    edge.append((x + cx, y + cy))
                    break
        for (ex, ey) in edge:
            px[ex, ey] = coast

    return to_px


def dot(draw, px, py, r, fill, ring=None, ring_w=2):
    """A pin. Radii are rounded so callers may pass floats."""
    px, py, r, ring_w = int(round(px)), int(round(py)), int(round(r)), int(round(ring_w))
    draw.ellipse([px - r, py - r, px + r, py + r], fill=fill)
    if ring:
        draw.ellipse([px - r - ring_w, py - r - ring_w,
                      px + r + ring_w, py + r + ring_w], outline=ring, width=ring_w)
