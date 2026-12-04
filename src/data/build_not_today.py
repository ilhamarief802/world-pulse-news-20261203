#!/usr/bin/env python3
"""Build the "NOT TODAY" block from the corpus itself.

Stories that a careless digest would print as 3 December's news because they
were still in every feed this morning, but which the feed's own pubDate puts on
an earlier day.  Every row keeps the exact UTC date and the outlet that carried
it, so a reader can check the claim.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(HERE, "..", "news", "items.json")
OUT = os.path.join(HERE, "not-today.json")
TODAY = "2026-12-03"

FEED_LABEL = {
    "bbc_world": "BBC", "bbc_top": "BBC", "bbc_europe": "BBC", "bbc_us": "BBC",
    "bbc_biz": "BBC", "bbc_asia": "BBC", "bbc_me": "BBC", "bbc_africa": "BBC",
    "bbc_sci": "BBC", "bbc_tech": "BBC", "bbc_health": "BBC", "bbc_pol": "BBC",
    "bbc_latam": "BBC", "aj": "Al Jazeera", "anadolu": "Anadolu", "f24": "France 24",
    "f24b": "France 24", "dw": "DW", "dw_africa": "DW", "dw_de": "DW",
    "npr": "NPR", "cbc": "CBC", "jt": "Japan Times", "lm": "Le Monde",
    "toi": "Times of India", "cna_asia": "CNA", "un": "UN News", "nhk": "NHK",
    "abcau": "ABC Australia", "rnz": "RNZ", "guardian": "Guardian",
}

# (id, phrase that finds the story, label, why it is remembered today)
WANTED = [
    ("rubio-ukraine", "rubio warns ukraine", "US warning on the Ukraine war",
     "still on every front page this morning"),
    ("california-video", "what video is real", "California storm footage check",
     "second-day follow-up to the storm"),
    ("bolivia-protest", "tear gas at drivers", "La Paz drivers' protest",
     "third day of the same strike"),
    ("rosebank", "rosebank oil field", "Rosebank oil field decision",
     "a decision still pending"),
    ("school-lunch", "school lunch rules", "US school lunch rules",
     "proposed the day before"),
    ("huang-closed", "closed door testimony", "Nvidia testimony, closed door",
     "the public hearing was today, this was not"),
]


def main():
    items = json.load(open(ITEMS, encoding="utf-8"))
    rows = []
    for sid, phrase, label, why in WANTED:
        hit = None
        for it in items:
            if it["utc_day"] != TODAY and phrase in it["title"].lower():
                hit = it
                break
        if not hit:
            print(f"skip {sid}: no non-today item matches {phrase!r}")
            continue
        rows.append({
            "id": sid,
            "label": label,
            "why": why,
            "real_day": hit["utc_day"],
            "outlet": FEED_LABEL.get(hit["feed"], hit["feed"]),
            "evidence": hit["title"][:120],
        })
        print(f"ok {sid} <- {hit['utc_day']} {FEED_LABEL.get(hit['feed'])}")
    json.dump({"rows": rows, "note": "pubDate from the outlet's own feed"},
              open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{len(rows)} rows -> {OUT}")


if __name__ == "__main__":
    main()
