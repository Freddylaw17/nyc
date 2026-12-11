# Phase 3, first pass: congregation table v1 — 11 December 2026

Built by `../build/make_congregations_v1.py` from the three official directories in `phase2/`.

## `congregations_v1.csv`: 454 congregations
| | Catholic | Episcopal |
|---|---|---|
| Manhattan | 71 | 46 |
| Bronx | 52 | 22 |
| Brooklyn | 84 | 32 |
| Queens | 87 | 23 |
| Staten Island | 29 | 8 |
| Total | 323 | 131 |

- Every row is `verification = official_list` and carries its source URL.
- Location: 282 placed on a house-of-worship tax lot, 142 at the directory's own point or a neighbouring religious lot, 30 known by ZIP only (Diocese of Brooklyn entries whose address is not a religious lot; no geocoder was reachable).
- 30 Brooklyn entries that had no lot were given the one unclaimed Catholic church lot in the same ZIP whose owner name shares a distinctive word. This rule has not been checked on a hand sample.
- 7 tax lots are claimed by two or more congregations (parishes sharing a campus, or two entries for one church).
- Languages are present for 147 congregations (Archdiocese of New York only).
- Only two denominations are covered. This is not a count of New York's churches.

## `unclaimed_lots_v1.csv`: house-of-worship lots with a Catholic or Episcopal owner name that no directory entry claims
154 lots (146 Catholic-named, 8 Episcopal-named), each with a reason assigned by rule:

| Reason | Catholic | Episcopal |
|---|---|---|
| second lot of a listed congregation (same name within 400 m) | 67 | 2 |
| no listed congregation nearby: merged-parish church, closed church, or missing from the directory | 39 | 4 |
| name appears in a listed parish within 1.5 km or in the same ZIP: church of a merged or multi-church parish | 19 | 1 |
| next to a listed congregation with a different name: second building or merged parish church | 17 | 1 |
| Eastern-rite or non-Roman body: outside the two Latin dioceses | 4 | 0 |

The reasons are assigned by name and distance rules and have not been confirmed against any source. The last group ("no listed congregation nearby") is the work list: each lot needs reading against diocesan merger decrees, the church's website or a street view to tell a still-used second church from a closed or sold one.

The acceptance test "equal to the directory, or each difference explained" is not yet met: explanations are provisional, one Diocese of Brooklyn entry is missing (171 parsed, 172 stated), and the page's "211 churches" cannot be reproduced from the page itself.

## Update, later on 11 December 2026: Presbyterian congregations added
`congregations_v1.csv` now has 547 rows: Catholic 323, Episcopal 131, Presbyterian Church (U.S.A.) 93 (Manhattan 27, Queens 27, Brooklyn 21, Bronx 16, Staten Island 2), from the Presbytery of New York City's own list (`phase2/presbyterian_v0.csv`, built by `../build/make_presbyterian_v0.py`). 71 of the 93 are linked to a tax lot: 45 by street address and ZIP, 26 by a Presbyterian-named church lot in the same ZIP. Four addresses are shared by two congregations each. The page has 98 address lines and 93 were parsed as congregations; the other five have not been accounted for. The tables above this section describe the Catholic and Episcopal rows only.

Directories tried and not read:
- United Methodist, New York Annual Conference (www.nyac.com): its robots.txt forbids automated reading except by named search engines; www.umc.org refused the request (403). Not read.
- Evangelical Lutheran Church in America, Metropolitan New York Synod (www.mnys.org/locations/): a search form with no list page; not yet read.
- Assemblies of God (ag.org): refused the request (403). Spanish Eastern District (sedag.org): could not be reached.

The 43 unclaimed lots with no listed congregation nearby have not been researched: doing so needs each parish's own website or a diocesan merger notice, and none of those hosts is reachable from this session.
