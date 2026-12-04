#!/usr/bin/env python3
"""WORLD PULSE — Candidate C: GLOBAL INFORMATION DENSITY.

Same identity and map plate, but the page carries twelve drawn stories, a
regional tally, and an editorial lede — the fullest honest summary of the day.
"""
import json
import os

from PIL import Image, ImageDraw

from . import map as wmap
from . import theme as T

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

PAD = 26
COL_R = T.W - PAD

PIN_LABEL = {
    "ua-strikes": (-13, -8, "rm"),
    "kim-beijing": (0, -19, "ma"),
    "mauritania-boat": (-12, 12, "ra"),
    "el-nino": (0, 17, "ma"),
    "nepal-floods": (13, 2, "lm"),
}

# twelve stories, in reading order; number == pin number when pinned
GRID = ["ua-strikes", "kim-beijing", "mauritania-boat", "el-nino", "nepal-floods",
        "nvidia-hearing", "gaza-flood", "november-heat", "india-delimitation",
        "israel-coalition", "hormuz-tanker", "encryption-warning", "nobel-chair",
        "eu-deepfake-ban", "syria-general", "sudan-guesthouse"]


def load():
    news = json.load(open(os.path.join(DATA, "news.json"), encoding="utf-8"))
    nt = json.load(open(os.path.join(DATA, "not-today.json"), encoding="utf-8"))
    return news, nt


def render(news, nt, kind="rob"):
    img = Image.new("RGB", (T.W, T.H), T.NAVY_DEEP)
    d = ImageDraw.Draw(img)
    stories = news["stories"]
    by_id = {s["id"]: s for s in stories}
    rc = {}
    cats = {}
    for s in stories:
        rc[s["region"]] = rc.get(s["region"], 0) + 1
        cats[s["category"]] = cats.get(s["category"], 0) + 1

    # ------------------------------------------------------------- masthead
    f_brand = T.font("sans-bold", 34)
    T.text(d, (PAD, 16), "WORLD", f_brand, T.WHITE, track=2.2)
    wW = T.tw(d, "WORLD", f_brand) + 2.2 * 4
    d.rectangle([PAD + wW + 8, 27, PAD + wW + 16, 50], fill=T.AMBER)
    T.text(d, (PAD + wW + 24, 16), "PULSE", f_brand, T.CYAN, track=2.2)
    T.text(d, (PAD, 62), "ONE DAY. ONE WORLD.  \u00b7  A GLOBAL NEWS VISUAL ATLAS",
           T.font("sans-mid", 9.6), T.CYAN, track=2.6)
    T.text(d, (COL_R, 18), news["edition_label"], T.font("serif-bold", 25), T.WHITE, anchor="ra")
    T.text(d, (COL_R, 50), f"{len(stories)} STORIES  \u00b7  {len(rc)} REGIONS  \u00b7  "
           f"37 SOURCES  \u00b7  ALL TIMES UTC", T.font("sans-mid", 8), T.MUTE,
           track=1.5, anchor="ra")
    d.line([PAD, 82, COL_R, 82], fill=T.RULE, width=2)

    # ------------------------------------------------------------ map plate
    box = (PAD, 92, T.W - 2 * PAD, 262)
    to_px = wmap.draw_plate(img, box, kind, sea=(9, 21, 38), land=(29, 53, 79),
                            coast=(72, 108, 140), graticule=(27, 43, 65))
    for i, sid in enumerate(GRID[:5], start=1):
        s = by_id[sid]
        px, py = to_px(s["lat"], s["lon"])
        wmap.dot(d, px, py, 9.5, (14, 32, 54), ring=T.CYAN, ring_w=1.6)
        T.text(d, (px, py - 4.4), str(i), T.font("sans-bold", 9), T.CYAN, anchor="ma")
        dx, dy, al = PIN_LABEL.get(sid, (11, 0, "lm"))
        T.text(d, (px + dx, py + dy - 5.5), s["pin"].upper(), T.font("sans-mid", 7.6),
               (168, 186, 204), track=1.2, anchor=al)

    T.text(d, (PAD, box[1] + box[3] + 4),
           "PLATE NATURAL EARTH 1:110M  \u00b7  ROBINSON  \u00b7  MERIDIAN 10\u00b0E  \u00b7  "
           "PINS 1\u20135 MATCH THE NUMBERED CARDS", T.font("sans", 6.6), T.MUTE, track=1.0)

    # ---------------------------------------------------------- editorial lede
    ly = box[1] + box[3] + 16
    T.text(d, (PAD, ly), "WHAT THE DAY ASKED", T.font("sans-bold", 8.6), T.AMBER, track=2.4)
    T.text(d, (PAD, ly + 15),
           "A capital buried 24 of its own; 100+ went down with one boat;",
           T.font("serif-bold", 15.4), T.WHITE)
    T.text(d, (PAD, ly + 33),
           "22,500 tents drowned in Gaza; Nepal wrote off 4,000 as dead.",
           T.font("serif-bold", 15.4), T.WHITE)
    T.text(d, (PAD, ly + 54),
           "Each figure is drawn from a named outlet, not from a summary of one.",
           T.font("sans", 8), T.SOFT)

    # ------------------------------------------- region tally (right of lede)
    tx = 470
    T.text(d, (tx, ly), "WHERE IT HAPPENED", T.font("sans-bold", 8.6), T.AMBER, track=2.2)
    order = sorted(rc.items(), key=lambda kv: (-kv[1], kv[0]))
    mx = max(rc.values())
    for i, (reg, n) in enumerate(order):
        ry = ly + 15 + i * 12.2
        T.text(d, (tx, ry), reg.title(), T.font("sans-mid", 7.6), T.SOFT, track=0.8)
        d.rectangle([tx + 118, ry + 2, tx + 118 + int(n / mx * 96), ry + 8],
                    fill=T.CYAN_DIM if n < mx else T.CYAN)
        T.text(d, (tx + 118 + int(n / mx * 96) + 6, ry), str(n), T.font("sans-bold", 7.6), T.WHITE)

    # ------------------------------------------------ not-today (honesty block)
    nx = 700
    d.rounded_rectangle([nx, ly - 4, COL_R, ly + 74], radius=4, outline=T.AMBER_DIM, width=1)
    T.text(d, (nx + 10, ly + 3), "NOT TODAY'S NEWS", T.font("sans-bold", 8), T.AMBER, track=2.0)
    T.text(d, (nx + 10, ly + 15), "STILL ON EVERY FRONT PAGE THIS MORNING",
           T.font("sans", 6.2), T.MUTE, track=0.9)
    for i, row in enumerate(nt["rows"][:4]):
        ry = ly + 27 + i * 11.4
        T.text(d, (nx + 10, ry), f"\u00b7 {row['label'].upper()}", T.font("sans", 7),
               T.SOFT, track=0.7)
        T.text(d, (COL_R - 10, ry), f"{row['real_day'][5:]} \u00b7 {row['outlet']}",
               T.font("sans", 6.4), T.MUTE, anchor="ra")

    # ------------------------------------------------------- story grid 3 x 4
    gy0 = 508
    cols, rows = 3, 4
    gap = 8
    cw = (COL_R - PAD - gap * (cols - 1)) // cols
    chh = 92
    for idx, sid in enumerate(GRID[:cols * rows]):
        s = by_id[sid]
        cx = PAD + (idx % cols) * (cw + gap)
        cy = gy0 + (idx // cols) * (chh + gap)
        d.rounded_rectangle([cx, cy, cx + cw, cy + chh], radius=5, fill=T.NAVY_CARD)
        col = T.VERIFY_COLOR.get(s["verify"], T.SOFT)
        d.rectangle([cx, cy, cx + cw, cy + 3], fill=col)
        num = GRID.index(sid) + 1
        numtxt = f"{num} " if num <= 5 else ""
        T.text(d, (cx + 10, cy + 9), f"{numtxt}{s['region']} \u00b7 {s['category']}",
               T.font("sans-bold", 7.2), T.AMBER, track=1.3)
        T.text(d, (cx + cw - 10, cy + 6), s["stat"], T.font("sans-bold", 15), col, anchor="ra")
        hl = T.wrap(d, s["headline"], T.font("serif-bold", 11.6), cw - 20, 2)
        for j, ln in enumerate(hl):
            T.text(d, (cx + 10, cy + 22 + j * 14), ln, T.font("serif-bold", 11.6), T.WHITE)
        body = T.wrap(d, s["fact"] if len(hl) == 1 else s["fact"], T.font("sans", 7),
                      cw - 20, 2 if len(hl) == 1 else 1)
        by = cy + 22 + len(hl) * 14 + 2
        for j, ln in enumerate(body):
            T.text(d, (cx + 10, by + j * 8.6), ln, T.font("sans", 7), T.SOFT)
        T.text(d, (cx + 10, cy + chh - 12), "  \u00b7  ".join(s["sources"][:2]).upper(),
               T.font("sans", 6.2), T.MUTE, track=0.8)
        T.text(d, (cx + cw - 10, cy + chh - 12), s["verify"], T.font("sans", 6), col, anchor="ra")

    # ------------------------------------------------------- verified numbers
    ny = 916
    d.line([PAD, ny, COL_R, ny], fill=T.RULE, width=1)
    T.text(d, (PAD, ny + 7), "VERIFIED", T.font("sans-bold", 7.6), T.AMBER, track=1.8)
    T.text(d, (PAD, ny + 18), "NUMBERS", T.font("sans-bold", 7.6), T.AMBER, track=1.8)
    x = 116
    for val, cap in (("24", "KILLED, UKRAINE"), ("100+", "FEARED DEAD, ATLANTIC"),
                     ("2.05\u00b0C", "NOV VS 1850"), ("22,500", "TENTS, GAZA"),
                     ("4,000", "DECLARED DEAD, NEPAL")):
        T.text(d, (x, ny + 4), val, T.font("sans-bold", 14), T.WHITE)
        T.text(d, (x, ny + 22), cap, T.font("sans", 6.4), T.MUTE, track=0.9)
        x += max(T.tw(d, val, T.font("sans-bold", 14)), T.tw(d, cap, T.font("sans", 6.4))) + 34

    # ---------------------------------------------------------------- footer
    fy = 954
    T.text(d, (PAD, fy), "CONFIRMED 2+ OUTLETS  \u00b7  REPORTED ONE OUTLET  \u00b7  "
           "DISPUTED FIGURES DISAGREE  \u00b7  CLAIM ONE SIDE, UNVERIFIED",
           T.font("sans", 6.6), T.SOFT, track=0.8)
    d.line([PAD, fy + 14, COL_R, fy + 14], fill=T.RULE, width=1)
    T.text(d, (PAD, fy + 22), "SCENES ARE DESCRIBED, NOT PHOTOGRAPHED. EVERY STORY HAPPENED "
           "OR WAS FIRST REPORTED THURSDAY 3 DECEMBER 2026.", T.font("sans", 6.6), T.MUTE, track=0.7)
    T.text(d, (COL_R, fy + 22), "WORLD PULSE \u00b7 ONE DAY. ONE WORLD.", T.font("sans-mid", 7.4),
           T.CYAN, track=1.2, anchor="ra")
    T.text(d, (PAD, fy + 34), "SOURCES: BBC, FRANCE 24, LE MONDE, AL JAZEERA, ANADOLU, DW, NPR, "
           "CBC, UN NEWS, UBS, UNESCO, WMO, ICC", T.font("sans", 6.4), T.MUTE, track=0.7)
    return img
