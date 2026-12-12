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

## Update, 11 December 2026 (evening): gaps repaired and the "no listed congregation nearby" lots reviewed
The figures above this heading are superseded where they differ.

**Three reading errors found and fixed**
- Diocese of Brooklyn: the page puts two parishes in one paragraph in places. The reader now splits them. 172 entries are read, equal to the 172 the page states. The entry that had been lost is St. Frances de Chantal, Brooklyn.
- Presbytery of New York City: four congregations ran name and address together on one line and were skipped (Avenue Church NYC, The Ridgewood Presbyterian Church, Mawuli Presbyterian Church, Trinity Presbyterian Church at Ft. Washington Heights). 97 are now read. The page has 98 address lines; the other one is the presbytery office.
- PLUTO: 76 religious-exempt lots that an earlier batch failed to fetch are now in `raw/pluto_exempt_lots.json`. 298 exempt lots remain outside PLUTO: 272 are condominium unit lots, 2 have non-numeric lot numbers, 24 are not found.

**`congregations_v1.csv` now has 553 rows**: Catholic 324, Episcopal 132, Presbyterian Church (U.S.A.) 97. Location: 355 on a house-of-worship lot, 154 at an address or neighbouring lot, 44 by ZIP only.
- Two new linking rules gave 8 more Brooklyn-diocese entries a lot: the only unclaimed Catholic church lot on the same street in the same ZIP, and Queens corner lots where house number and crossing street agree. Neither rule has been checked on a hand sample.
- One Episcopal church was added from the Diocese of Long Island's own deanery list: St. Luke & St. Matthew, Brooklyn. It is absent from the Episcopal Asset Map. Its lot is confirmed by a 2019 ACRIS deed. A name comparison of that deanery list with the Asset Map for Brooklyn and Queens found no other church on the list missing from the map; St. Stephen's, Jamaica is on the map and not on the list.

**`unclaimed_lots_v1.csv` now has 145 lots** (Catholic 138, Episcopal 7). The work list "no listed congregation nearby" fell from 43 to 35.

**`lot_review_v1.csv`: the 35 lots, one row each, with evidence** (built by `../build/make_lot_review_v1.py`)
Sources read: ACRIS deeds and other recorded documents for each lot (NYC Open Data `8h5j-fqxa`, `bnx9-e6tj`, `636b-3b5g`; 123 documents on 25 lots, none on the other 18 of the original 43), Buildings Department job filings (`ic3t-wcy2`; demolition, new building, major alteration), owner names, and the directory pages.

| Evidence level | Lots | Meaning |
|---|---|---|
| record | 22 | rests on a record read in this build |
| recollection | 8 | rests on the analyst's memory of a parish merger; not checked against any source |
| none | 5 | nothing found; goes to the street audit |

What the 22 record-based rows say: 8 are churches or second lots of a parish that is listed (the name rule missed them through spelling or distance); 3 are probably so and need a map or address check; 2 belong to bodies outside the two Latin dioceses; 1 is a Pentecostal church wrongly sorted as Episcopal by a truncated name; 1 was sold in 1989 and is not a church; 1 belongs to Catholic Charities; 1 passed to the diocese in 2020 when its parish closed; 1 is a listed Episcopal congregation at a different address from the directory; 1 is an Episcopal church whose congregation is no longer listed under its name; 3 stay unresolved (one had a demolition signed off in 1995; one parish corporation signed a deed in August 2026 but is not in the parish list; one is a small chapel).

Finding from ACRIS: on the 25 lots that have recorded documents, one (66 Park Place) passed wholly out of church hands. Four others show a sale of part of the land or of building rights, with the church lot still held by the parish corporation. On the remaining lots the last deed is to a parish corporation or the diocese. The 18 lots with no document have had no recorded transaction since ACRIS coverage begins (1966). So far the differences between the tax roll and the directories look like parish mergers more than sales. This is a reading of 43 lots, not a tested result.

Limits
- ACRIS shows who holds title. It does not show whether worship takes place. "Second church of a listed parish" means the parish is listed, not that Mass is said in this building.
- Individuals named as parties in ACRIS are not copied into `lot_review_v1.csv`. The raw parties file is kept out of the repository for the same reason; it can be fetched again from `636b-3b5g` with the document ids in `raw/acris/legals_43.json`.
- The 8 recollection rows must not be used until confirmed.
- The acceptance test "equal to the directory, or each difference explained" is still not met: 13 of the 35 lots lack record-based evidence, and the 110 lots in the other rule-based groups have had no review of this kind.

File hashes after this update
- `phase3/congregations_v1.csv` sha256 a01a65232c942c5b… 236754 bytes
- `phase3/unclaimed_lots_v1.csv` sha256 6e2100f181af4323… 31136 bytes
- `phase3/lot_review_v1.csv` sha256 68888b91c34ff29d… 12003 bytes
- `phase2/sites_v0.csv` sha256 ba340cfb4b95192c… 1928487 bytes
- `phase2/catholic_v0.csv` sha256 c5a00f6992b3f084… 110867 bytes
- `phase2/presbyterian_v0.csv` sha256 145f6cd0046587d6… 27608 bytes
- `raw/pluto_exempt_lots.json` sha256 52d54f325fee1670… 3070516 bytes
- `raw/acris/legals_43.json` sha256 bbbeeaa03dbd572c… 40817 bytes, `master_43.json` 7f1587c806505781…, `dob_jobs_43.json` 0eefe9c0bd43b282…; data.cityofnewyork.us, retrieved 2026-12-11

## Step 3: tradition codebook (`tradition_codebook.md`, `lots_tradition_v0.csv`, `congregations_tradition_v1.csv`), 12 December 2026
Rules in `../build/tradition.py`, applied by `../build/make_tradition_v0.py`. Two fields: `denom_group` (family, close to
London's list) and `tradition` (American research grouping). Read the codebook before using either.

| Tradition, 2,602 Christian-named church lots, **from the owner name only** | Lots |
|---|---|
| Cannot tell from name | 1,109 (Baptist 352; no family word 391; dedication only 161; Lutheran 93; Presbyterian 88; Korean 24) |
| Evangelical Protestant | 430 |
| Pentecostal & Charismatic | 427 |
| Catholic | 290 (3 Eastern rite) |
| Mainline Protestant | 190 |
| Historically Black Protestant | 75 |
| Orthodox | 73 (60 Eastern, 13 Oriental) |
| African Initiated | 8 |

- 43% cannot be placed from the name. That is the honest size of the gap that directories must fill; the largest part is
  Baptist churches, whose convention the name never states.
- "Historically Black Protestant" (75) is far too low: it counts only AME, AME Zion, CME, Church of God in Christ and
  United Holy Church names. National Baptist churches sit inside "cannot tell: Baptist".
- Measured accuracy (100 lots, one coder, first version of the rules): 52 of 58 assignments right; details in the codebook.
- The 553 directory congregations take their tradition from the directory: Catholic 324, Mainline Protestant 229.

## Step 5: OpenStreetMap places on no religious lot (`osm_only_review_v0.csv`, built by `../build/make_osm_only_review_v0.py`), 12 December 2026
All 334 now carry a decision and a reason. © OpenStreetMap contributors, ODbL 1.0.

| Decision | Places |
|---|---|
| Candidate congregation with no religious lot of its own | 208 |
| Candidate, name too generic to match ("Iglesia", "Church of God") | 13 |
| Candidate, a chapel or shrine (needs a check for a public Sunday service) | 6 |
| Probably an owned church already in the lot table (same distinctive word in the owner name within 250 m) | 54 |
| Left out by the scope rules | 25 (outside the Nicene test 13; chapel in an institution, rectory, former church 8; Oneness name pattern 4) |
| Cannot assess: no name | 12 |
| Already a directory congregation | 11 |
| Name says Catholic or Episcopal, but that body's directory has no such congregation here | 5 |

The 227 candidates: Brooklyn 89, Queens 70, Manhattan 30, Staten Island 25, Bronx 13. By name: Pentecostal 68,
Evangelical 60, cannot tell 82, others 17. 192 of them stand within 250 m of a religious lot, so some will prove to be
a second congregation in a known church rather than a storefront.

Limits: decisions rest on names and distances only. Nothing was checked on the street or on a church website. The date
of each OpenStreetMap entry is not in the extract, and part of New York's OpenStreetMap church data comes from an old
federal names import, so some candidates will have closed. An early version of the scope rule wrongly left out Spanish
names containing "Jehová" and names containing "Community Church"; both were found in a 60-row read and fixed.

File hashes: `osm_only_review_v0.csv` 0ee7d0e4fb0b8885…, `lots_tradition_v0.csv` 05d087b9b7a1696a…

## Update, 12 December 2026: a sourced directory (`congregations_v2.csv`)
The release is now framed as a **sourced directory with stated gaps**, not a census: no letters to church networks and no
street audit will be done. Built by `../build/make_congregations_v2.py`.

| Tier | Rows | Rule |
|---|---|---|
| official directory | 1,029 | The 553 rows of `congregations_v1.csv` (ids unchanged) plus `../phase2/directories_v0.csv`; 3 repeats merged |
| two independent sources | 1,346 | No collected directory lists it, but at least two of: tax roll (Christian-named class-M1 lot), OpenStreetMap, IRS registration (name match in the ZIP), Buildings filing stating worship use |
| one source only | 782 | Written to `unconfirmed_places_v2.csv`; counted per neighbourhood, never a point |

A two-source row is a **place of worship on record**, not a confirmed active congregation. Its name comes from OpenStreetMap
(840 rows), the matched IRS registration (299), the tax-roll owner name (203) or a Buildings filing (18); `name_source` says which.

Left out of the two-source tier: 159 Catholic- or Episcopal-named lots absent from their own complete directories; lots of
directory congregations (574); scope-rule names (18); churches a Buildings filing shows removed (9); 4 filing-only places in
residential building classes (ETHICS rule 2).

Checks
- `two_source_handcheck_sample.csv`: 100 two-source rows (seed 20261215) read by name only. All 100 names are church names.
  3 had a wrong family; two causes were fixed (an IRS group ruling of a similarly named body overriding a plain "Baptist"
  name; "Tabernacle" outranking "Baptist"). The fixed rules were not re-tested on a fresh sample. **Not done:** no row was
  checked against the church's own website, so the share that has closed or moved is unknown.
- Held-out tests: see `../phase5/README.md`.
- Known weak spots: one merge ("First Bangla Baptist Church" into "Bangla Bible Church", same body, within 100 m) may join two
  congregations; family from an IRS group ruling can attach to the wrong similarly named organisation.
- Rule changes in `../build/tradition.py`: "Methodist Episcopal" now reads as Methodist (was Episcopal); "Reformed Episcopal" added.
