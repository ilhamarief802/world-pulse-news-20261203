#!/usr/bin/env python3
"""WORLD PULSE — shared design system: palette, type scale, text metrics.

Everything here is deterministic: fixed strings, fixed order, no clock, no
random.  The renderer draws from these tokens so both candidates stay
typographically consistent.
"""
import os

from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "assets", "fonts")

W = H = 1024

# ---------------------------------------------------------------- palette
NAVY_DEEP = (8, 18, 33)
NAVY = (13, 28, 48)
NAVY_CARD = (18, 36, 60)
NAVY_CARD_2 = (22, 43, 70)
RULE = (46, 66, 92)
RULE_SOFT = (32, 50, 74)

CYAN = (45, 212, 191)
CYAN_DIM = (28, 128, 122)
AMBER = (245, 166, 35)
AMBER_DIM = (168, 116, 26)
WHITE = (242, 245, 247)
SOFT = (176, 191, 208)
MUTE = (120, 138, 160)
RED = (232, 90, 88)
GREEN = (94, 200, 140)
BLUE_TAG = (96, 156, 224)

VERIFY_COLOR = {
    "CONFIRMED": GREEN,
    "REPORTED": BLUE_TAG,
    "DISPUTED": AMBER,
    "CLAIM": RED,
}

_cache = {}


def font(style, size):
    """Inter for UI/label text, Noto Serif for editorial headlines."""
    key = (style, size)
    if key in _cache:
        return _cache[key]
    names = {
        "sans": "Inter-Regular.ttf",
        "sans-mid": "Inter-SemiBold.ttf",
        "sans-bold": "Inter-Bold.ttf",
        "serif": "NotoSerif-Regular.ttf",
        "serif-bold": "NotoSerif-Bold.ttf",
    }
    f = ImageFont.truetype(os.path.join(FONT_DIR, names[style]), size)
    _cache[key] = f
    return f


def tw(draw, text, f, track=0):
    """Text width, with optional letter tracking (px between glyphs)."""
    if not text:
        return 0
    w = draw.textlength(text, font=f)
    if track:
        w += track * (len(text) - 1)
    return w


TRACE = None    # set to a list to record every drawn string's bbox


RIGHT = ("ra", "rm", "re")
CENTER = ("ma", "cm", "mm", "mc")


def _anchor(a):
    """Normalise an anchor: 'ra'/'rm' right, 'ma'/'cm' centre, else left."""
    return "ra" if a in RIGHT else ("ma" if a in CENTER else None)


def text(draw, xy, s, f, fill, track=0, anchor=None):
    """Draw text, optionally letter-spaced, honouring right / centre anchors."""
    if not s:
        return 0
    a = _anchor(anchor)
    x, y = xy
    if not track:
        draw.text((x, y), s, font=f, fill=fill, anchor=a)
        w = draw.textlength(s, font=f)
        if TRACE is not None:
            x0 = x - w if a == "ra" else (x - w / 2 if a == "ma" else x)
            TRACE.append((x0, y, x0 + w, y + f.size, s))
        return w
    total = sum(draw.textlength(ch, font=f) for ch in s) + track * (len(s) - 1)
    if a == "ra":
        x -= total
    elif a == "ma":
        x -= total / 2
    cx = x
    for ch in s:
        draw.text((cx, y), ch, font=f, fill=fill)
        cx += draw.textlength(ch, font=f) + track
    if TRACE is not None:
        TRACE.append((x, y, x + total, y + f.size, s))
    return total


def wrap(draw, s, f, max_w, max_lines=99):
    """Greedy word wrap to max_w. Returns list of lines, ellipsised if clamped."""
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if tw(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines:
        # clamp the last line to fit with an ellipsis
        last = lines[-1]
        while last and tw(draw, last + "\u2026", f) > max_w:
            last = last[:-1]
        lines[-1] = last.rstrip() + "\u2026"
    return lines


def para(draw, xy, s, f, fill, max_w, leading, max_lines=99):
    """Wrapped paragraph. Returns the y after the last line."""
    x, y = xy
    for line in wrap(draw, s, f, max_w, max_lines):
        draw.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def hairline(draw, x0, y0, x1, y1, fill=RULE, width=1):
    draw.line([(x0, y0), (x1, y1)], fill=fill, width=width)


def chip(draw, x, y, label, f, fg, bg=None, pad_x=5, pad_y=3, radius=3):
    """Small status chip. Returns (width, height)."""
    w = tw(draw, label, f) + pad_x * 2
    h = f.size + pad_y * 2 - 1
    if bg:
        draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), label, font=f, fill=fg)
    return w, h
