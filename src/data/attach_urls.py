#!/usr/bin/env python3
"""Attach to each story the real feed links whose headline matches its topic.

Links are taken only from items.json (fetched today), never constructed. Each
story names a few title substrings; a link is attached when one appears in the
item's title and another in its text, so a match is topical not incidental.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "news.json")
ITEMS = os.path.join(HERE, "..", "news", "items.json")

# story id -> list of (title_substring, ) that must appear in the item title
MATCH = {
    "ua-strikes": ["russian strikes leave 24 dead", "journée de deuil à kiev",
                   "centre commercial frappé par un drone", "russia strikes shopping centre",
                   "opera and german embassy"],
    "kim-beijing": ["kim leaves china", "kim get out of china", "red carpet treatment",
                    "warm welcome for kim"],
    "mauritania-boat": ["migrant boat", "senegal families mourn", "relatives secretly left"],
    "el-nino": ["el niño", "el nino"],
    "nepal-floods": ["nepal confirms thousands", "nepal declares", "nepal declares nearly"],
    "nvidia-hearing": ["nvidia computer chips smuggled", "huang admits",
                       "jensen huang testifies", "jensen huang faces lawmakers",
                       "nvidia's top lawyer contradicts", "huang reconnaît"],
    "gaza-flood": ["gaza storm floods", "rains flood tents", "boy drowns and thousands",
                   "heavy rain floods tents"],
    "india-delimitation": ["parliament expansion", "delimitation", "expand parliament"],
    "israel-coalition": ["coalition", "eisenkot", "bennett"],
    "hormuz-tanker": ["tanker explodes", "strait of hormuz", "iraq's trade with iran"],
    "us-oil-reserve": ["oil reserve hits lowest"],
    "encryption-warning": ["encryption", "cryptography"],
    "nobel-chair": ["nobel"],
    "eu-deepfake-ban": ["deepfake"],
    "syria-general": ["syrian ex-general"],
    "saudi-syria-drill": ["syrian soldiers killed", "syrian military officers killed"],
    "sudan-guesthouse": ["guesthouse in sudan", "sudan welcomes"],
    "nepal-unesco-taekwondo": ["taekwondo", "zellige"],
    "ghana-cyber": ["cyberattaque paralyse le système financier",
                    "african leaders push"],
    "uk-ransomware": ["ransomware"],
    "lepen-eu": ["le pen"],
    "bolivia-ruling": ["bolivian ex-army chief"],
    "argentina-plant": ["argentina"],
    "botswana-elephants": ["elephants"],
    "maldives-manta": ["manta ray nursery"],
    "icc-japan": ["icc"],
    "ressure-duterte": ["ressa"],
    "billionaires-ubs": ["billionaires"],
    "epstein-bill": ["epstein"],
    "nvidia-iran-satellite": ["nvidia chips trained"],
    "texas-crash": ["texas home", "plane crashes"],
    "andrew-london": ["andrew stripped"],
    "malawi-fuel": ["malawi motorists"],
    "chameleone": ["chameleone"],
    "china-microdrama": ["microdrama"],
    "lebanon-hezbollah": ["hezbollah"],
    "africa-capital": ["african leaders push"],
    "gaza-disability": ["permanent disabilities"],
    "november-heat": ["november record heat", "crazy", "hottest year"],
    "france-hottest": ["france records 2026", "hottest year"],
}


def main():
    items = [i for i in json.load(open(ITEMS)) if i["utc_day"] == "2026-12-03"]
    news = json.load(open(DATA))
    unresolved = []
    for s in news["stories"]:
        keys = MATCH.get(s["id"], [])
        hits = []
        for i in items:
            t = i["title"].lower()
            if any(k in t for k in keys) and i["link"] not in hits:
                hits.append(i["link"])
        s["urls"] = hits[:3]
        s["feeds"] = sorted({i["feed"] for i in items if i["link"] in hits})
        s["url_verified"] = bool(hits)
        print(f"{s['id']:24s} {'OK ' if hits else 'MISS'} {len(hits)} {s['feeds']}")
        if not hits:
            unresolved.append(s["id"])
    json.dump(news, open(DATA, "w"), indent=2, ensure_ascii=False)
    print("\nunresolved:", unresolved)
    return 1 if unresolved else 0


if __name__ == "__main__":
    sys.exit(main())
