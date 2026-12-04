#!/usr/bin/env python3
"""Verify every URL in news.json against links actually present in items.json.

Any URL that was not literally returned by a feed today is dropped (never
guessed), and each story is re-checked for at least one live link.
Prints a report and rewrites news.json with a `url_verified` flag per story.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "news.json")
ITEMS = os.path.join(HERE, "..", "news", "items.json")


def norm(u):
    u = u.split("?")[0].split("#")[0]
    return u.rstrip("/").lower()


def main():
    items = json.load(open(ITEMS))
    live = {}
    for i in items:
        live.setdefault(norm(i["link"]), []).append(i)
    news = json.load(open(DATA))
    bad_total = 0
    for s in news["stories"]:
        keep, dropped = [], []
        for u in s.get("urls", []):
            (keep if norm(u) in live else dropped).append(u)
        bad_total += len(dropped)
        s["urls"] = keep
        s["url_verified"] = bool(keep)
        # A story with no live link at all cannot be shown as sourced.
        flag = "" if keep else "  <<< NO LIVE URL"
        if dropped:
            flag += f"  dropped {len(dropped)}"
        print(f"{s['verify']:9s} {s['id']:22s} urls={len(keep)}"
              f" feeds={sorted({x['feed'] for u in keep for x in live[norm(u)]})}{flag}")
    json.dump(news, open(DATA, "w"), indent=2, ensure_ascii=False)
    print(f"\nunverifiable urls removed: {bad_total}")
    missing = [s["id"] for s in news["stories"] if not s["url_verified"]]
    print("stories without a live url:", missing)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
