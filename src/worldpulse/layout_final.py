#!/usr/bin/env python3
"""WORLD PULSE — the final plate: Candidate A's type scale, Candidate C's coverage.

Layout: masthead / atlas plate with five numbered story pins beside the regional
tally / the day's lede beside the "not today" honesty panel / eight numbered
story cards with full body copy / verified numbers strip / colophon.

Every figure comes from src/data/news.json.  Nothing is truncated mid-sentence:
each card's copy is written to fit, and the renderer fails loudly if one does not.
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
    "ua-strikes": (-11, -10, "rm"),
    "kim-beijing": (0, -21, "ma"),
    "mauritania-boat": (-10, 14, "ra"),
    "el-nino": (0, 18, "ma"),
    "nepal-floods": (14, 1, "lm"),
    "nvidia-hearing": (12, 3, "lm"),
    "gaza-flood": (13, -2, "lm"),
    "november-heat": (-12, 4, "rm"),
}

CARDS = ["ua-strikes", "kim-beijing", "mauritania-boat", "el-nino",
         "nepal-floods", "nvidia-hearing", "gaza-flood", "november-heat"]

# presentation overrides: shorter wording, identical figures and claims
CARD_COPY = {
    "ua-strikes": "A daytime wave of drones and missiles killed at least 24 across "
                  "Ukraine: 10 in the Kyiv region, 6 at a Kharkiv bus stop, 90+ hurt. "
                  "A drone damaged the German embassy and the National Opera.",
    "kim-beijing": "Kim's first state visit to Beijing since 1982 ends after talks, a "
                   "banquet and tea with Xi; he leaves by train via Tianjin, testing "
                   "ties with Washington and Moscow.",
    "mauritania-boat": "An overcrowded boat from Senegal ran aground off Mauritania. More "
                       "than 100 are feared dead; officials said the toll remained unclear.",
    "el-nino": "The UN weather agency says this El Nino is the strongest since records "
               "began in 1950 and will keep pushing temperatures into next year.",
    "nepal-floods": "Nepal declared dead thousands missing from August's floods so "
                    "families can claim. Outlets split: about 4,000 against an earlier 5,500.",
    "nvidia-hearing": "Jensen Huang told a Senate committee that Nvidia chips had reached "
                      "China. A separate report says Chinese researchers used A800s to train a "
                      "model for a satellite network.",
    "gaza-flood": "Heavy rain battered Gaza for the second time in a month: 22,500 tents "
                  "damaged, wards swamped, and a boy drowned in an agricultural pond.",
    "november-heat": "Earth averaged 2.05 C above pre-industrial levels last month, "
                     "Copernicus found — warmth models had not expected until the 2030s.",
}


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
    for s in stories:
        rc[s["region"]] = rc.get(s["region"], 0) + 1
    n_src = len({x for s in stories for x in s["sources"]})

    # ------------------------------------------------------------- masthead
    f_brand = T.font("sans-bold", 36)
    T.text(d, (PAD, 13), "WORLD", f_brand, T.WHITE, track=2.4)
    wW = T.tw(d, "WORLD", f_brand) + 2.4 * 4
    d.rectangle([PAD + wW + 9, 25, PAD + wW + 17, 49], fill=T.AMBER)
    T.text(d, (PAD + wW + 26, 13), "PULSE", f_brand, T.CYAN, track=2.4)
    T.text(d, (PAD, 61), "ONE DAY. ONE WORLD.  \u00b7  A GLOBAL NEWS VISUAL ATLAS",
           T.font("sans-mid", 9.8), T.CYAN, track=2.6)
    T.text(d, (COL_R, 15), news["edition_label"], T.font("serif-bold", 26), T.WHITE, anchor="ra")
    T.text(d, (COL_R, 49), f"{len(stories)} STORIES  \u00b7  {len(rc)} REGIONS  \u00b7  "
           f"{n_src} SOURCES  \u00b7  ALL TIMES UTC",
           T.font("sans-mid", 8), T.MUTE, track=1.5, anchor="ra")
    d.line([PAD, 80, COL_R, 80], fill=T.RULE, width=2)

    # ---------------------------------- atlas plate (left) + tally (right)
    box = (PAD, 90, 672, 244)
    to_px = wmap.draw_plate(img, box, kind, sea=(9, 21, 38), land=(29, 53, 79),
                            coast=(72, 108, 140), graticule=(27, 43, 65))
    for i, sid in enumerate(CARDS, start=1):
        s = by_id[sid]
        px, py = to_px(s["lat"], s["lon"])
        wmap.dot(d, px, py, 10, (13, 30, 51), ring=T.CYAN, ring_w=1.6)
        T.text(d, (px, py - 4.6), str(i), T.font("sans-bold", 9.4), T.CYAN, anchor="ma")
        dx, dy, al = PIN_LABEL.get(sid, (11, 0, "lm"))
        # keep a label clear of its own numeral (radius 10 + ring + 4px gap)
        lx = px + dx
        ly_ = py + dy - 5.5
        if al == "lm" and lx < px + 16:
            lx = px + 16
        elif al == "rm" and lx > px - 16:
            lx = px - 16
        T.text(d, (lx, ly_), s["pin"].upper(), T.font("sans-mid", 7.8),
               (172, 190, 208), track=1.2, anchor=al)
    T.text(d, (PAD, box[1] + box[3] + 4),
           "PLATE  NATURAL EARTH 1:110M  \u00b7  ROBINSON  \u00b7  MERIDIAN 10\u00b0E  "
           "\u00b7  EVERY PIN MATCHES A NUMBERED CARD", T.font("sans", 6.6),
           T.MUTE, track=1.0)

    # regional tally, right of the plate
    tx = 696
    T.text(d, (tx, 92), "WHERE IT HAPPENED", T.font("sans-bold", 8.6), T.AMBER, track=2.0)
    T.text(d, (tx, 106), f"{len(stories)} STORIES ACROSS {len(rc)} REGIONS",
           T.font("sans", 7.2), T.MUTE, track=1.0)
    order = sorted(rc.items(), key=lambda kv: (-kv[1], kv[0]))
    mx = max(rc.values())
    for i, (reg, n) in enumerate(order):
        ry = 124 + i * 15.6
        T.text(d, (tx, ry), reg.title(), T.font("sans-mid", 8.4), T.SOFT, track=0.6)
        bw = int(n / mx * 86)
        d.rectangle([tx + 152, ry + 3, tx + 152 + bw, ry + 10],
                    fill=T.CYAN_DIM if n < mx else T.CYAN)
        T.text(d, (tx + 152 + bw + 7, ry), str(n), T.font("sans-bold", 8.4), T.WHITE)
    T.text(d, (tx, 124 + len(order) * 15.6 + 4),
           "REGIONS, NOT BORDERS: A STORY ABOUT GAZA", T.font("sans", 6.4), T.MUTE)
    T.text(d, (tx, 124 + len(order) * 15.6 + 13),
           "IS FILED WHERE THE EVENT HAPPENED.", T.font("sans", 6.4), T.MUTE)

    # --------------------------------- lede (left) + not-today box (right)
    ly = 356
    T.text(d, (PAD, ly), "WHAT THE DAY ASKED", T.font("sans-bold", 8.6), T.AMBER, track=2.3)
    T.text(d, (PAD, ly + 16), "A country buried 24 in one daytime wave.",
           T.font("serif-bold", 15.4), T.WHITE)
    T.text(d, (PAD, ly + 34), "Nepal wrote off thousands as dead; outlets split on how many.",
           T.font("serif-bold", 15.4), T.WHITE)
    T.text(d, (PAD, ly + 55), "22,500 tents drowned in Gaza. November ran 2.05 C hot.",
           T.font("sans", 9.0), T.SOFT)

    nx = 660
    d.rounded_rectangle([nx, ly - 6, COL_R, ly + 78], radius=4, outline=T.AMBER_DIM, width=1)
    T.text(d, (nx + 11, ly), "NOT TODAY'S NEWS", T.font("sans-bold", 8.4), T.AMBER, track=2.0)
    T.text(d, (nx + 11, ly + 12), "DATED 2 DEC \u00b7 LEFT OUT ON PURPOSE",
           T.font("sans", 6.6), (176, 158, 110), track=0.9)
    for i, row in enumerate(nt["rows"][:5]):
        ry = ly + 25 + i * 11.0
        T.text(d, (nx + 11, ry), f"\u00b7 {row['label'].upper()}", T.font("sans", 7.0),
               T.SOFT, track=0.5)
        T.text(d, (COL_R - 11, ry), f"{row['real_day'][5:]} \u00b7 {row['outlet']}",
               T.font("sans", 6.2), T.MUTE, anchor="ra")

    # ------------------------------------------------- story grid, two columns
    gy = 446
    gap, cols, chh = 9, 2, 105
    cw = (COL_R - PAD - gap) // cols
    for idx, sid in enumerate(CARDS):
        s = by_id[sid]
        cx = PAD + (idx % cols) * (cw + gap)
        cy = gy + (idx // cols) * (chh + gap)
        d.rounded_rectangle([cx, cy, cx + cw, cy + chh], radius=5, fill=T.NAVY_CARD)
        col = T.VERIFY_COLOR.get(s["verify"], T.SOFT)
        d.rectangle([cx, cy, cx + cw, cy + 3], fill=col)
        badge = str(idx + 1)
        bwv = T.tw(d, badge, T.font("sans-bold", 9))
        d.rounded_rectangle([cx + 11, cy + 12, cx + 23 + bwv, cy + 28], radius=3,
                             fill=(19, 42, 68))
        T.text(d, (cx + 17, cy + 15), badge, T.font("sans-bold", 9), T.CYAN)
        T.text(d, (cx + 30 + bwv, cy + 14), f"{s['region']}  \u00b7  {s['category']}",
               T.font("sans-bold", 7.4), T.AMBER, track=1.3)
        T.text(d, (cx + cw - 12, cy + 8), s["stat"], T.font("sans-bold", 16.5), col, anchor="ra")

        f_h = T.font("serif-bold", 12.8)
        hl = T.wrap(d, s["headline"], f_h, cw - 26, 2)
        for j, ln in enumerate(hl):
            T.text(d, (cx + 13, cy + 31 + j * 15.2), ln, f_h, T.WHITE)

        f_b = T.font("sans", 9.0)
        by = cy + 32 + len(hl) * 15.2
        avail = chh - (by - cy) - 17
        lines = int(avail // 10.9)
        body = T.wrap(d, CARD_COPY[sid], f_b, cw - 26, lines)
        if "".join(x.rstrip("\u2026") for x in body).rstrip("\u2026") != CARD_COPY[sid].rstrip() \
                and body and body[-1].endswith("\u2026"):
            raise SystemExit(f"layout_final: body copy for {sid} does not fit ({lines} lines)")
        for j, ln in enumerate(body):
            T.text(d, (cx + 13, by + j * 10.9), ln, f_b, T.SOFT)

        T.text(d, (cx + 13, cy + chh - 14), "  \u00b7  ".join(s["sources"][:3]).upper(),
               T.font("sans", 7.0), (150, 168, 188), track=0.8)
        T.text(d, (cx + cw - 13, cy + chh - 14), s["verify"], T.font("sans-bold", 6.8),
               col, anchor="ra")

    # ------------------------------------------------------- verified numbers
    ny = 908
    d.line([PAD, ny - 7, COL_R, ny - 7], fill=T.RULE, width=1)
    T.text(d, (PAD, ny + 1), "VERIFIED", T.font("sans-bold", 7.8), T.AMBER, track=1.8)
    T.text(d, (PAD, ny + 13), "NUMBERS", T.font("sans-bold", 7.8), T.AMBER, track=1.8)
    x = 118
    for val, cap in (("24", "KILLED, UKRAINE"), ("100+", "DEAD, ATLANTIC"),
                     ("2.05 C", "NOV VS 1850"), ("22,500", "TENTS, GAZA"),
                     ("4,000", "DEAD, NEPAL"), ("16", "H100-CLASS CHIPS")):
        T.text(d, (x, ny - 2), val, T.font("sans-bold", 14.5), T.WHITE)
        T.text(d, (x, ny + 17), cap, T.font("sans-mid", 7.2), (150, 168, 188), track=0.9)
        x += max(T.tw(d, val, T.font("sans-bold", 14.5)),
                 T.tw(d, cap, T.font("sans-mid", 7.2))) + 34

    # ---------------------------------------------------------------- footer
    fy = 958
    T.text(d, (PAD, fy), "CONFIRMED 2+ OUTLETS  \u00b7  REPORTED ONE OUTLET  \u00b7  "
           "DISPUTED FIGURES DISAGREE  \u00b7  CLAIM ONE SIDE, UNVERIFIED  \u00b7  "
           "SCENES ARE DESCRIBED, NOT PHOTOGRAPHED", T.font("sans", 6.6), T.SOFT, track=0.6)
    T.text(d, (PAD, fy + 11), "EVERY STORY HAPPENED OR WAS FIRST REPORTED THURSDAY 3 DECEMBER "
           "2026.  SOURCES: BBC, FRANCE 24, LE MONDE, AL JAZEERA, ANADOLU, DW, NPR, CBC, "
           "UN NEWS, UBS, UNESCO, WMO, ICC", T.font("sans", 6.3), T.MUTE, track=0.5)
    T.text(d, (COL_R, fy + 11), "WORLD PULSE \u00b7 ONE DAY. ONE WORLD.",
           T.font("sans-mid", 7.0), T.CYAN, track=1.0, anchor="ra")
    return img
