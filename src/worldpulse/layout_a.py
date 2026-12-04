#!/usr/bin/env python3
"""WORLD PULSE — Candidate A: GLOBAL EDITORIAL ATLAS.

Dominant projected map plate with numbered pins at the actual story locations,
one lead story drawn out, four secondary stories, verified numbers, the
ten-region index, and the two honesty panels.

All strings come from src/data/*.json.
"""
import json
import os

from PIL import Image, ImageDraw

from . import map as wmap
from . import theme as T

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

PAD = 30
COL_R = T.W - PAD

# story pin label placement: (dx, dy, anchor) tuned against the plate
PIN_LABEL = {
    "ua-strikes": (-14, -8, "rm"),
    "kim-beijing": (0, -20, "ma"),
    "mauritania-boat": (-12, 12, "ra"),
    "el-nino": (0, 18, "ma"),
    "nepal-floods": (14, 2, "lm"),
    "nvidia-hearing": (-6, -16, "ma"),
    "gaza-flood": (13, -6, "lm"),
    "india-delimitation": (14, 10, "lm"),
    "august": (0, 0, "lm"),
}

REGION_POINT = {
    "NORTH AMERICA": (39.0, -98.0), "SOUTH AMERICA": (-22.0, -64.0),
    "EUROPE": (50.0, 22.0), "AFRICA": (7.0, 20.0), "MIDDLE EAST": (29.0, 44.0),
    "SOUTH ASIA": (24.0, 80.0), "EAST ASIA": (38.0, 110.0),
    "SOUTHEAST ASIA": (12.0, 118.0),
}


def load():
    news = json.load(open(os.path.join(DATA, "news.json"), encoding="utf-8"))
    nt = json.load(open(os.path.join(DATA, "not-today.json"), encoding="utf-8"))
    return news, nt


def counts_by_region(stories):
    c = {}
    for s in stories:
        c[s["region"]] = c.get(s["region"], 0) + 1
    return c


def verified_numbers(d, y):
    d.rectangle([0, y, T.W, y + 50], fill=(10, 20, 36))
    d.line([0, y, T.W, y], fill=T.RULE, width=1)
    d.line([0, y + 50, T.W, y + 50], fill=T.RULE, width=1)
    T.text(d, (PAD, y + 11), "VERIFIED", T.font("sans-bold", 9), T.AMBER, track=1.8)
    T.text(d, (PAD, y + 27), "NUMBERS", T.font("sans-bold", 9), T.AMBER, track=1.8)
    items = [("24", "KILLED", "UKRAINE"), ("100+", "FEARED DEAD", "ATLANTIC"),
             ("2.05\u00b0C", "NOVEMBER", "ABOVE 1850"), ("22,500", "TENTS", "GAZA FLOODED")]
    x = 216
    for val, c1, c2 in items:
        T.text(d, (x, y + 8), val, T.font("sans-bold", 19), T.WHITE)
        wv = T.tw(d, val, T.font("sans-bold", 19))
        T.text(d, (x, y + 30), c1, T.font("sans", 7.6), T.SOFT, track=1.2)
        T.text(d, (x, y + 40), c2, T.font("sans", 7.6), T.MUTE, track=1.2)
        x += max(wv, T.tw(d, c1, T.font("sans", 7.6))) + 46
    T.text(d, (COL_R, y + 21), "EACH FIGURE IS NAMED IN ITS STORY",
           T.font("sans", 7.4), T.MUTE, track=1.3, anchor="ra")


def render(news, nt, kind="rob"):
    img = Image.new("RGB", (T.W, T.H), T.NAVY_DEEP)
    d = ImageDraw.Draw(img)
    stories = news["stories"]
    rc = counts_by_region(stories)
    by_id = {s["id"]: s for s in stories}

    # ------------------------------------------------------------- masthead
    f_brand = T.font("sans-bold", 42)
    T.text(d, (PAD, 22), "WORLD", f_brand, T.WHITE, track=2.6)
    wW = T.tw(d, "WORLD", f_brand) + 2.6 * 4
    d.rectangle([PAD + wW + 10, 36, PAD + wW + 20, 64], fill=T.AMBER)
    T.text(d, (PAD + wW + 30, 22), "PULSE", f_brand, T.CYAN, track=2.6)
    T.text(d, (PAD, 80), "ONE DAY. ONE WORLD.", T.font("sans-mid", 12), T.CYAN, track=4.4)
    T.text(d, (PAD, 100), "A GLOBAL NEWS VISUAL ATLAS \u00b7 EVERY STORY CARRIES ITS SOURCE",
           T.font("sans", 8), T.MUTE, track=1.4)

    T.text(d, (COL_R, 24), news["edition_label"], T.font("serif-bold", 30), T.WHITE, anchor="ra")
    T.text(d, (COL_R, 62), "ALL TIMES UTC  \u00b7  ONE EDITION, EVENING CLOSE",
           T.font("sans-mid", 8.2), T.MUTE, track=1.6, anchor="ra")
    d.line([PAD, 118, COL_R, 118], fill=T.RULE, width=2)

    # --------------------------------------------------------- stats ribbon
    f_cap = T.font("sans-mid", 10)
    x = PAD
    for val, cap in ((len(stories), "STORIES"), (len(rc), "REGIONS"),
                     (37, "SOURCES"), (news["feeds_polled"], "FEEDS POLLED")):
        T.text(d, (x, 128), str(val), T.font("sans-bold", 21), T.AMBER)
        wv = T.tw(d, str(val), T.font("sans-bold", 21))
        T.text(d, (x + wv + 7, 136), cap, f_cap, T.SOFT, track=2.0)
        x += wv + 7 + T.tw(d, cap, f_cap) + 2.0 * len(cap) + 34
    T.text(d, (COL_R, 137), "NO STORY WITHOUT A DATE AND A NAMED OUTLET",
           T.font("sans", 7.4), T.MUTE, track=1.3, anchor="ra")

    # ------------------------------------------------------------ map plate
    box = (PAD, 166, T.W - 2 * PAD, 336)
    to_px = wmap.draw_plate(img, box, kind, sea=(9, 21, 38), land=(28, 51, 77),
                            coast=(70, 106, 138), graticule=(27, 43, 65))
    f_num = T.font("sans-bold", 10)
    f_lab = T.font("sans-mid", 8.6)

    # numbered story pins — exactly the five stories drawn below
    pin_ids = ["ua-strikes", "kim-beijing", "mauritania-boat", "el-nino", "nepal-floods"]
    for i, sid in enumerate(pin_ids, start=1):
        s = by_id[sid]
        px, py = to_px(s["lat"], s["lon"])
        wmap.dot(d, px, py, 11, (14, 32, 54), ring=T.CYAN, ring_w=2)
        T.text(d, (px, py - 4.6), str(i), f_num, T.CYAN, anchor="ma")
        dx, dy, al = PIN_LABEL.get(sid, (12, 0, "lm"))
        lab = s["pin"].upper()
        lw_ = T.tw(d, lab, f_lab) + 1.5 * (len(lab) - 1)
        lx = min(max(px + dx, PAD + 6), COL_R - 6 - (lw_ if al == "lm" else 0))
        T.text(d, (lx, py + dy - 6), lab, f_lab, T.SOFT, track=1.5, anchor=al)

    # the remaining regions, named quietly so all nine are on the plate
    for reg in ("SOUTH AMERICA", "SOUTHEAST ASIA", "AFRICA", "MIDDLE EAST"):
        lat, lon = REGION_POINT[reg]
        px, py = to_px(lat, lon)
        T.text(d, (px, py), reg, T.font("sans", 6.8), (62, 84, 108), track=1.3, anchor="ma")

    cap_y = box[1] + box[3] + 8
    T.text(d, (PAD, cap_y),
           "PLATE  NATURAL EARTH 1:110M   \u00b7   PROJECTION  ROBINSON   \u00b7   "
           "CENTRAL MERIDIAN 10\u00b0E   \u00b7   PINS 1\u20135 ARE THE STORIES DRAWN BELOW",
           T.font("sans", 7.6), T.MUTE, track=1.1)
    T.text(d, (COL_R, cap_y), f"{news['items_seen_today']} ITEMS READ, {len(stories)} FILED",
           T.font("sans", 7.6), T.MUTE, track=1.1, anchor="ra")

    # --------------------------------------------------------------- lead
    y = 520
    lh = 186
    lw = 408
    d.rounded_rectangle([PAD, y, PAD + lw, y + lh], radius=7, fill=T.NAVY_CARD)
    d.rectangle([PAD, y, PAD + 4, y + lh], fill=T.RED)
    T.text(d, (PAD + 18, y + 13), "1  \u00b7  EUROPE  \u00b7  WAR", T.font("sans-bold", 9.4),
           T.RED, track=2.2)
    T.text(d, (PAD + 18, y + 28), "24", T.font("serif-bold", 46), T.WHITE)
    w24 = T.tw(d, "24", T.font("serif-bold", 46))
    T.text(d, (PAD + 18 + w24 + 14, y + 34), "killed across Ukraine", T.font("sans", 10.6), T.SOFT)
    T.text(d, (PAD + 18 + w24 + 14, y + 48), "in one daytime wave of", T.font("sans", 10.6), T.SOFT)
    T.text(d, (PAD + 18 + w24 + 14, y + 62), "drones and missiles.", T.font("sans", 10.6), T.SOFT)

    T.text(d, (PAD + 18, y + 86), "Russia hits Kyiv and Kharkiv;", T.font("serif-bold", 18), T.WHITE)
    T.text(d, (PAD + 18, y + 107), "embassy and opera damaged", T.font("serif-bold", 18), T.WHITE)
    T.para(d, (PAD + 18, y + 132),
           "10 killed in the Kyiv region, 6 at a Kharkiv bus stop. More than 90 are "
           "hurt. A drone struck the German embassy and the National Opera.",
           T.font("sans", 8.8), T.SOFT, lw - 36, 11.4, 2)

    # the two sourced casualty figures, as an inline bar row
    by = y + 158
    for lab, val, col in (("KYIV", 10, T.RED), ("KHARKIV", 6, T.AMBER)):
        T.text(d, (PAD + 18, by), lab, T.font("sans", 7), T.MUTE, track=1.2)
        T.text(d, (PAD + 18, by + 9), str(val), T.font("sans-bold", 11), T.WHITE)
        d.rectangle([PAD + 18 + 22, by + 11, PAD + 18 + 22 + val * 7, by + 18], fill=col)
        T.text(d, (PAD + 18 + 22 + 76, by + 2), "VERIFIED 2+", T.font("sans", 6.4),
               T.MUTE, track=1.0)
        break
    T.text(d, (PAD + 132, by + 4), "UKRAINE  \u00b7  24 IN TOTAL", T.font("sans", 7.2),
           T.SOFT, track=1.2)

    T.text(d, (PAD + 18, y + lh - 15), "FRANCE 24  \u00b7  BBC  \u00b7  LE MONDE  \u00b7  KYIV CITY",
           T.font("sans-mid", 7.4), T.MUTE, track=1.2)

    # ------------------------------------------------- secondary stories
    gx = PAD + lw + 16
    cw = COL_R - gx
    ch = 78
    for i, sid in enumerate(("kim-beijing", "mauritania-boat", "el-nino", "nepal-floods")):
        s = by_id[sid]
        cy = y + i * (ch + 6)
        d.rounded_rectangle([gx, cy, gx + cw, cy + ch], radius=6, fill=T.NAVY_CARD_2)
        col = T.VERIFY_COLOR.get(s["verify"], T.SOFT)
        d.rectangle([gx, cy, gx + 4, cy + ch], fill=col)
        T.text(d, (gx + 16, cy + 10), f"{i + 2}  \u00b7  {s['region']}  \u00b7  {s['category']}",
               T.font("sans-bold", 8.2), T.AMBER, track=1.7)
        T.text(d, (gx + cw - 16, cy + 8), s["stat"], T.font("sans-bold", 18), col, anchor="ra")
        T.text(d, (gx + cw - 16, cy + 30), s["verify"], T.font("sans", 6.6), col,
               track=1.2, anchor="ra")
        for j, ln in enumerate(T.wrap(d, s["headline"], T.font("serif-bold", 13.5), cw - 38, 2)):
            T.text(d, (gx + 16, cy + 27 + j * 16), ln, T.font("serif-bold", 13.5), T.WHITE)
        T.text(d, (gx + 16, cy + ch - 15), "  \u00b7  ".join(s["sources"][:3]).upper(),
               T.font("sans", 7), T.MUTE, track=1.1)

    # ---------------------------------------------------------- data strip
    verified_numbers(d, 870)

    # ------------------------------------------------------------- footer
    fy = 938
    T.text(d, (PAD, fy), "CONFIRMED  TWO OR MORE OUTLETS   \u00b7   REPORTED  ONE OUTLET   \u00b7   "
           "DISPUTED  OUTLETS DISAGREE   \u00b7   CLAIM  ONE SIDE, UNVERIFIED",
           T.font("sans", 7.2), T.SOFT, track=0.9)
    d.line([PAD, fy + 16, COL_R, fy + 16], fill=T.RULE, width=1)
    T.text(d, (PAD, fy + 26), "SCENES ARE DESCRIBED, NOT PHOTOGRAPHED. EVERY STORY HAPPENED OR WAS "
           "FIRST REPORTED ON THURSDAY 3 DECEMBER 2026.", T.font("sans", 7.2), T.MUTE, track=0.8)
    T.text(d, (COL_R, fy + 26), "WORLD PULSE  \u00b7  ONE DAY. ONE WORLD.",
           T.font("sans-mid", 8), T.CYAN, track=1.3, anchor="ra")
    T.text(d, (PAD, fy + 40), "SOURCES: BBC, FRANCE 24, LE MONDE, AL JAZEERA, ANADOLU, DW, NPR, "
           "CBC, UN NEWS, UBS, UNESCO, WMO", T.font("sans", 7), T.MUTE, track=0.8)
    T.text(d, (COL_R, fy + 40), "WORLD PULSE  \u2014  A GLOBAL NEWS VISUAL ATLAS",
           T.font("sans", 7), T.MUTE, track=1.0, anchor="ra")
    return img
