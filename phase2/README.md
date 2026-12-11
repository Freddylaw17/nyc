# Phase 2, step 1: candidate worship sites (v0) — 11 December 2026

`sites_v0.csv` has one row per tax lot (7,851) that is either a religious building class in PLUTO 26v3 or carries a religious property-tax exemption for tax year 2027 (DOF codes 1021, 1522; clergy residence 1101, 1102). Built by `../build/make_sites_v0.py`.

**It lists buildings and lots, not congregations.** Renting congregations are absent, and one building may hold several congregations.

| Result | Number |
|---|---|
| House-of-worship lots (class M1), all faiths | 3,770, of which 3,337 hold a religious exemption |
| M1 lots with a Christian-sounding owner name | 2,602 (Brooklyn 901, Queens 714, Bronx 444, Manhattan 396, Staten Island 147) |
| Other M1 lots | Jewish 610; Muslim 85; other faiths 79; left out by scope rule 100; Oneness name pattern to check 43; owner is a company, public body or individual 181; unclear 70 |
| Religious-exempt lots that are not a church building class (possible storefronts, halls) | 797, of which about 495 Christian-sounding together with exempt houses |
| Religious-exempt houses (possible house churches or residences) | 211 |

## Population join (`nta_v0.csv`, `tract_pop_2020.csv`, built by `../build/make_nta_v0.py`)
2020 Census PL 94-171, 2,327 tracts, summed to 262 NTAs. **Check passed: tract populations sum to 8,804,190, the published 2020 Census total for New York City.**

| Borough | Residents 2020 | Christian-named M1 lots | Per 10,000 residents |
|---|---|---|---|
| Brooklyn | 2,736,074 | 900 | 3.3 |
| Bronx | 1,458,441 | 439 | 3.0 |
| Queens | 2,405,464 | 714 | 3.0 |
| Staten Island | 495,747 | 147 | 3.0 |
| Manhattan | 1,708,464 | 400 | 2.3 |
| New York City | 8,804,190 | 2,600 | 3.0 |

These are owned church **buildings** per 10,000 residents, not churches. They cannot be compared with London's 5.8 churches per 10,000, which counts registered congregations including renters.

## Checks and limits
- Hand review of a random 100 sorted M1 lots (seed 20261211): 98 agreed with a reading of the full name; the two errors (a Unitarian society sorted as Jewish, a Hebrew Israelite body sorted as Christian) were fixed in the rules. This tests the name rules only; it does not show that a building is still in use as a church.
- The 481 unsorted names were then read and the rules extended; 70 remain unclear and 181 are owned by a company, public body or individual (some are likely former churches).
- 374 exempt lots (mostly condominium units; about 200 from two failed queries) are not matched to PLUTO and have no coordinates.
- Renting congregations are absent. OpenStreetMap could not be added: the Geofabrik server could not be reached through this session's network (connection closed by the proxy), and the public Overpass server bans this address.

## Raw files (raw/)
- `dof_religious_exempt_2027.json` sha256 5188db83068186a4… 2987214 bytes, data.cityofnewyork.us, retrieved 2026-12-11
- `pluto_M_all.json` sha256 91433c2bec29e01a… 8304385 bytes, data.cityofnewyork.us, retrieved 2026-12-11
- `pluto_M_counts.json` sha256 575e3c5b3b1e56e7… 1112 bytes, data.cityofnewyork.us, retrieved 2026-12-11
- `pluto_exempt_lots.json` sha256 7050ea4bf9b2b90c… 2951207 bytes, data.cityofnewyork.us, retrieved 2026-12-11
- `tract_nta_equiv.json` sha256 69142972dcbca263… 753302 bytes, data.cityofnewyork.us, retrieved 2026-12-11
- `nta2020.geojson` sha256 989ecb9a8dd794ce… 4586006 bytes, data.cityofnewyork.us, retrieved 2026-12-11
- `ny2020.pl.zip` sha256 9d046014bee6b61a… 72608321 bytes, www2.census.gov, retrieved 2026-12-11

## Privacy
In `sites_v0.csv`, 366 owner or exemption names are withheld: those that are an individual or family trust, and those not recognised as an organisation (the rule errs towards withholding, so some organisations with unusual names are withheld too). The sort by faith was done before withholding. The City's own files under `raw/` are unchanged and still carry the names as the City publishes them.
