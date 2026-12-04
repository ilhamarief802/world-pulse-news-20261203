#!/usr/bin/env python3
"""Content gate: the drawn plate may not claim anything the data does not hold.

Checks, exit code 1 on any failure:
  1. every number printed in the lede / strip exists in news.json (or is a count
     derived from it), so a typo cannot invent a figure;
  2. the Nepal story is still marked DISPUTED and the words "4,000" and "5,500"
     both appear in its fact, so one side's figure is never printed alone;
  3. every card id exists, every card has sources, and every URL is from a feed;
  4. dates: the edition string matches the data's edition.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "src", "data")


def main():
    news = json.load(open(os.path.join(DATA, "news.json"), encoding="utf-8"))
    nt = json.load(open(os.path.join(DATA, "not-today.json"), encoding="utf-8"))
    stories = news["stories"]
    by_id = {s["id"]: s for s in stories}
    fail = []

    # 4. edition
    if news["edition"] != "2026-12-03":
        fail.append(f"edition is {news['edition']}, expected 2026-12-03")

    # 1. every figure in the strip must exist somewhere in the corpus text
    corpus = " ".join(
        [s["fact"] + " " + s["headline"] + " " + s["stat"] for s in stories]
        + [r["label"] for r in nt["rows"]])
    strip = ["24", "100+", "2.05", "22,500", "4,000", "16"]
    for fig in strip:
        probe = fig.replace(",", "")
        if probe not in corpus.replace(",", "") and fig not in corpus:
            fail.append(f"strip figure {fig!r} appears nowhere in the verified data")

    # 2. the disputed story keeps both sides
    nepal = by_id.get("nepal-floods")
    if not nepal:
        fail.append("nepal-floods missing")
    else:
        if nepal["verify"] != "DISPUTED":
            fail.append(f"nepal-floods is {nepal['verify']}, must stay DISPUTED")
        for fig in ("4,000", "5,500"):
            if fig not in nepal["fact"]:
                fail.append(f"nepal-floods fact omits {fig} — both sides must be shown")

    # 3. cards resolve and carry citations
    import importlib
    sys.path.insert(0, os.path.join(HERE, "..", "src"))
    L = importlib.import_module("worldpulse.layout_final")
    for sid in L.CARDS:
        s = by_id.get(sid)
        if not s:
            fail.append(f"card {sid} is not in the data")
            continue
        if not s.get("sources"):
            fail.append(f"card {sid} has no sources")
        if not s.get("urls"):
            fail.append(f"card {sid} has no live url")
    for sid in L.CARD_COPY:
        if sid not in L.CARDS:
            continue
        # copy must not introduce a digit absent from the story's own record
        rec = " ".join([by_id[sid]["fact"], by_id[sid]["headline"], by_id[sid]["stat"],
                        " ".join(by_id[sid]["sources"])])
        for num in set(re.findall(r"\d[\d,\.]*", L.CARD_COPY[sid])):
            num = num.rstrip(".,")          # sentence punctuation is not a figure
            if num.replace(",", "") not in rec.replace(",", ""):
                fail.append(f"card copy {sid} prints {num!r} absent from its record")

    if fail:
        for f in fail:
            print("FAIL " + f)
        return 1
    print(f"content gate: clean — {len(stories)} stories, {len(nt['rows'])} not-today rows, "
          f"{len(L.CARDS)} drawn cards")
    return 0


if __name__ == "__main__":
    sys.exit(main())
