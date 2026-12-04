# WORLD PULSE — news fact check

Edition: **Thursday 3 December 2026** (UTC window 00:00:00Z – 23:59:59Z)
Compiled: from 31 newsroom RSS feeds polled on the day; 322 items carried a
3 December timestamp, and 40 of them were promoted to the plate.

Every story on the plate names its outlets in the artwork and carries at least one
live URL in `data/news-data.json`. No figure on the plate exists outside that
file — `tools/gate_content.py` fails the build if one does.

## Verification scale

| Label | Meaning | Count |
|---|---|---|
| `CONFIRMED` | Two or more independent outlets carry it | 15 |
| `REPORTED` | A single outlet carries it | 22 |
| `DISPUTED` | Outlets disagree on the figure | 1 |
| `CLAIM` | One side asserts it, unverified | 2 |

## The eight stories drawn out

1. **Kyiv/Kharkiv, Ukraine — WAR — CONFIRMED.** A daytime wave of drones and
   missiles killed at least 24 across Ukraine: 10 in the Kyiv region, 6 at a
   Kharkiv bus stop, 90+ injured; a drone damaged the German embassy and the
   National Opera. *France 24, BBC, Le Monde, Kyiv city authorities.*
2. **Beijing, China — DIPLOMACY — CONFIRMED.** Kim's first state visit to Beijing
   since 1982 ends after talks, a banquet and tea with Xi; he leaves by train via
   Tianjin. *Yonhap via Anadolu, DW, Japan Times.*
3. **Mauritania, Atlantic — MIGRATION — CONFIRMED.** An overcrowded boat from
   Senegal ran aground off Mauritania; more than 100 feared dead. The toll
   remained unclear through the day. *BBC Africa, France 24, UN IOM.*
4. **Global — CLIMATE — CONFIRMED.** The UN weather agency says this El Niño is
   the strongest since records began in 1950 and will persist into next year.
   *BBC, Al Jazeera, UN News, WMO.*
5. **Nepal — DISASTER — DISPUTED.** The government declared dead the people still
   missing from August's floods, clearing the way for death certificates. The
   count is contested: **about 4,000** (CBC, BBC) against an **earlier list of
   5,500 missing** (Al Jazeera). The plate prints both.
6. **United States — TECHNOLOGY — CONFIRMED.** Jensen Huang told a public Senate
   Banking Committee hearing that advanced AI chips had been smuggled into China;
   a separate report says Chinese researchers used Nvidia A800s to train a model
   for a satellite network. *Al Jazeera, CBC, DW, NPR, Anadolu.*
7. **Gaza — HUMANITARIAN — CONFIRMED.** Heavy rain for the second time in a month:
   22,500 tents damaged, hospital wards swamped, a boy drowned in an agricultural
   pond. *Anadolu, Al Jazeera, BBC, France 24.*
8. **Global — CLIMATE — CONFIRMED.** Earth averaged **2.05 °C** above
   pre-industrial levels in November, per Copernicus — warmth many models had not
   expected until the 2030s. *NPR (article body), France 24.*

## Left out on purpose — 2 December, still on every front page

The plate prints a "NOT TODAY'S NEWS" panel listing stories still prominent in
this morning's feeds that are **not** 3 December's. They come from the corpus,
not from memory (`src/data/build_not_today.py`):

| Story | Actually dated | Outlet |
|---|---|---|
| US warning on the Ukraine war | 2 Dec | BBC |
| California storm footage check | 2 Dec | BBC |
| La Paz drivers' protest | 2 Dec | Anadolu |
| Rosebank oil field decision | 2 Dec | BBC |
| School lunch rules proposal | 2 Dec | NPR |
| Huang's closed-door testimony | 2 Dec | BBC |

## What is deliberately not claimed

- No casualty figure is invented, summed or rounded up. Where outlets differ, both
  numbers are printed and the story is marked `DISPUTED`.
- The Nvidia satellite story is attributed ("a separate report says"), because one
  outlet carried it, not the hearing itself.
- The Hormuz tanker explosion carries `CLAIM` — Iran's army asserted it and no
  second outlet confirmed it in the window.
- Scenes are described, not photographed: no press photograph is reproduced, so no
  licence is borrowed from a wire service.
