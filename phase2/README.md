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

## Step 2: Catholic directories (`catholic_v0.csv`, built by `../build/make_catholic_v0.py`), 11 December 2026
Pages saved under `raw/directories/`. Both sites' robots.txt allow reading. Facts only (name, address, phone, website, Mass languages and times); no descriptive text or images.

| Directory | Entries inside the five boroughs | Linked to a tax lot |
|---|---|---|
| Archdiocese of New York (www.archny.org/map/parishes; 326 entries on the page, the rest are upstate) | 152: Manhattan 71, Bronx 52, Staten Island 29 | 145 (nearest religious lot within 120 m) |
| Diocese of Brooklyn (www.dioceseofbrooklyn.org/directories/parishes/) | 171: Queens 87, Brooklyn 84 | 111 (same street address and ZIP) |

- The Brooklyn page states "172 parishes and 211 churches"; 171 entries were parsed, so one entry is missing and about 40 further church buildings of merged parishes are not listed on that page.
- Archdiocese entries: 147 of 152 list Mass. Languages of Mass: English 145, Spanish 86, bilingual 14, Italian 6, French 6, Vietnamese 3, Polish 3, Mandarin 2, Latin 2, and one each of Cantonese, Korean, Haitian Creole, Portuguese, Hungarian, Croatian, Slovak. The Brooklyn page gives no languages.
- Reverse check: 257 house-of-worship lots carry "Catholic" or "R C" in the owner name; 177 are not claimed by a directory entry (Brooklyn 80, Queens 67, Manhattan 17, Bronx 7, Staten Island 6). Causes not yet separated: Brooklyn entries that give a rectory or office address, second churches of merged parishes, Eastern Catholic churches outside these two dioceses, and closed churches.
- Not done: Brooklyn entries without a lot have no coordinates (no geocoder was reachable); the acceptance test "equal to the directory, or each difference explained" is therefore not yet met.

## Step 3: Episcopal places (`episcopal_v0.csv`, built by `../build/make_episcopal_v0.py`), 11 December 2026
Source: Episcopal Asset Map (www.episcopalassetmap.org), the directory both dioceses point to. The 383 place pages for the two dioceses were taken from the site's own sitemap (`raw/directories/eam_place_urls.txt`) and read one at a time; only the schema.org block (type, name, address, phone, coordinates) is used. The saved pages are not stored in this repository because they carry descriptive text and contact names. The site's robots.txt disallows `/search/`; one test request was made to a `/search/` address before that rule was read, its result was deleted and nothing from it is used.

| Diocese | Pages | Inside the five boroughs | Of which churches |
|---|---|---|---|
| New York (Manhattan, Bronx, Staten Island and upstate) | 249 | 121 | 75 |
| Long Island (Brooklyn, Queens, Nassau, Suffolk) | 134 | 57 | 56 |

- 131 churches: Manhattan 46, Brooklyn 32, Queens 23, Bronx 22, Staten Island 8. 127 are linked to a religious tax lot within 120 m (116 to a class M1 lot).
- The other 47 places are schools, offices, charities, religious communities and chapels; they are kept in the file with their type and are not counted as congregations.
- Reverse check: 52 house-of-worship lots have an Episcopal-style owner name ("P E", "Episcopal", "Rector, Wardens"); 10 are not claimed by an Asset Map church. They are listed by the build script and need reading one by one (closed or sold churches, a second building, or a name rule error: one is a Catholic church whose abbreviated name ends in "PE").
- Not done: the Asset Map gives no language of worship in the block read; "church" entries have not been checked against the scope rule for chapels inside institutions.

## Update, 11 December 2026 (evening)
Three reading errors were fixed; see `../phase3/README.md` for detail. Figures that change: Diocese of Brooklyn 172 entries (Brooklyn 85, Queens 87), equal to the page's stated 172; Presbytery of New York City 97 congregations; exempt lots outside PLUTO 298 (was 374); names withheld in `sites_v0.csv` 368.

## Update, 11 December 2026 (late): OpenStreetMap places of worship
Built by `../build/make_osm_v0.py` → `osm_pofw_v0.csv` (2,322 rows).
Source: Geofabrik New York State extract, layers `gis_osm_pofw_free_1` (points) and `gis_osm_pofw_a_free_1` (areas), downloaded by the project owner on 11 December 2026 and passed in through Google Drive; the four files are in `../raw/osm/`. © OpenStreetMap contributors, Open Database Licence 1.0. Any published table that contains these rows must carry that credit and the same licence.

| | Count |
|---|---|
| Places of worship in the state extract | 9,178 |
| Inside New York City, all faiths | 2,798 |
| Christian, inside New York City | 2,322 (1,481 areas, 841 points) |
| … linked to a religious tax lot within 60 m (points) or 80 m (areas) | 1,988 |
| … with no religious tax lot in reach | 334 |
| … matched to a directory congregation | 472 |

Coverage, each way
- Of the 2,602 Christian-named church lots, 1,417 (54%) have an OpenStreetMap Christian feature: Staten Island 79%, Queens 61%, Manhattan 58%, Brooklyn 51%, Bronx 40%.
- Of the directory congregations, OpenStreetMap has 88% of the Catholic, 81% of the Episcopal and 52% of the Presbyterian.

What this shows: OpenStreetMap is good for the historic denominations and thin elsewhere, and thinnest in the Bronx. It cannot serve as the base list. The tax roll finds 1,185 church lots OpenStreetMap lacks; OpenStreetMap offers 334 places the tax roll does not class as religious, which are candidates for congregations in rented or mixed-use buildings.

Limits
- OpenStreetMap's "christian" class includes bodies our scope rules leave out (for example Kingdom Halls); 88 features sit on lots already sorted as left out. The scope rules have not yet been applied to the 334 unlinked features.
- An area is placed at the centre of its bounding box, not its true centroid.
- 104 features have no name.
- A feature in OpenStreetMap is not evidence that a congregation meets there today.
- The link distances (60 m, 80 m, 150 m) have not been checked on a hand sample.
