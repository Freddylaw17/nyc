# Phase 5, step 1: outside benchmark — 11 December 2026

Built by `../build/make_rcms_benchmark_v0.py` → `rcms_benchmark_v0.csv`.

## Source
2020 U.S. Religion Census: Religious Congregations & Adherents Study (Grammich et al., 2022), county file `2020_USRC_Group_Detail.xlsx` from www.usreligioncensus.org. © 2022 Association of Statisticians of American Religious Bodies, all rights reserved. The file is not kept in this repository; only borough totals worked out for this comparison are published here. Before the map is published, ask ASARB whether these derived totals may be shown.

Groups were sorted by name into: in scope (Christian bodies our rules include), left out by the scope rules (for example Jehovah's Witnesses, Latter-day Saints, Oneness Pentecostal bodies), and other faiths. The sorting rules are in the script.

## Result
| Borough | Religion Census, in-scope congregations (2020) | Christian-named church lots | lots ÷ census | OpenStreetMap Christian features | OSM ÷ census |
|---|---|---|---|---|---|
| Bronx | 492 | 444 | 90% | 280 | 57% |
| Brooklyn | 957 | 901 | 94% | 781 | 82% |
| Manhattan | 596 | 396 | 66% | 368 | 62% |
| Queens | 927 | 714 | 77% | 710 | 77% |
| Staten Island | 172 | 147 | 85% | 183 | 106% |
| New York City | 3,144 | 2,602 | 83% | 2,322 | 74% |

Three denominations, directory against census
| | Religion Census 2020 | Our directory count 2026 |
|---|---|---|
| Catholic | 371 | 324 |
| Episcopal | 134 | 132 |
| Presbyterian Church (U.S.A.) | 102 | 97 |

## Reading
- Episcopal and Presbyterian counts are within 5% of the census. This supports the two directory readings.
- Catholic is 13% below. Known causes, not yet measured: the census counts Eastern-rite Catholic churches and missions that the two Latin dioceses' parish lists leave out, and parishes merged between 2020 and 2026. Brooklyn shows the largest gap (106 against 85).
- The acceptance test "each borough within ±15% of the Religion Census" is NOT met and cannot be judged yet. It is a test of the finished congregation table. Today's table has three denominations only. The lot and OpenStreetMap columns count buildings and map features, not congregations: one building can house several congregations, and many congregations rent space in buildings not classed as churches.
- Manhattan is lowest on lots (66%), which fits a borough where many congregations meet in rented halls, schools and theatres.

## Limits of the benchmark itself
- The Religion Census is built from what denominations report. It is known to miss many independent, storefront and immigrant congregations, so it is a floor more than a truth.
- Some bodies report all their congregations under one county. Manhattan's "left out" figure (344) is inflated this way.
- It is a 2020 count; ours is 2026.

## To rebuild
Save the five NYC county rows (FIPS 36005, 36047, 36061, 36081, 36085) of the sheet '2020 Group by County' as JSON `{"header": {...}, "rows": [...]}` with the sheet's column letters as keys, and pass its path to the script.

File hashes
- `phase5/rcms_benchmark_v0.csv` sha256 ad7f5ab35d64801f… 577 bytes
- `phase4/nta_svi_v0.csv` sha256 4576d509af7a5ea2… 21377 bytes
- `phase2/osm_pofw_v0.csv` sha256 8d76605ac8211138… 364090 bytes
- `raw/svi/svi2022_nyc_tracts.csv` sha256 709863a62647f6e8… 121629 bytes
- `raw/osm/gis_osm_pofw_free_1.shp` sha256 b0e1d152b44cdbbc… 113696 bytes
- `raw/osm/gis_osm_pofw_free_1.dbf` sha256 bfb9f827a10af879… 588427 bytes
- `raw/osm/gis_osm_pofw_a_free_1.shp` sha256 e6c08c73d8c20aa7… 1493228 bytes
- `raw/osm/gis_osm_pofw_a_free_1.dbf` sha256 cb651d9a8076f0e2… 742707 bytes

# Phase 5, step 2: how the lists overlap — 12 December 2026
Built by `../build/make_coverage_v0.py` → `coverage_v0.csv`, `irs_linkage_v0.csv`, `linkage_handcheck_sample.csv`.

Four independent lists now exist beside the three directories: the tax roll (owned church buildings), OpenStreetMap
(volunteer map), Buildings filings (conversions to worship use), and IRS registrations (legal bodies).

| | Religion Census 2020 | Tax-roll church lots | … also in OpenStreetMap | … with a filing stating worship use | OSM-only candidates | New lots with worship use, filed 2015 or later | Located places, all lists | ÷ census | IRS candidates | … linked to any located place |
|---|---|---|---|---|---|---|---|---|---|---|
| Manhattan | 596 | 396 | 227 | 132 | 30 | 57 | 479 | 80% | 707 | 170 |
| Bronx | 492 | 444 | 172 | 115 | 13 | 63 | 517 | 105% | 1,033 | 174 |
| Brooklyn | 957 | 901 | 452 | 257 | 89 | 107 | 1,091 | 114% | 1,788 | 430 |
| Queens | 927 | 714 | 428 | 246 | 70 | 105 | 881 | 95% | 1,626 | 336 |
| Staten Island | 172 | 147 | 115 | 53 | 25 | 15 | 186 | 108% | 206 | 51 |
| New York City | 3,144 | 2,602 | 1,394 | 803 | 227 | 347 | 3,154 | 100% | 5,360 | 1,161 |

"Located places" = church lots + OpenStreetMap-only candidates + lots outside the lot table with a worship filing since
2015 (46 of which coincide with an OpenStreetMap-only candidate and are counted once).

## Reading
1. **Located places now equal the Religion Census in total (3,154 against 3,144), and four boroughs are inside ±15%.
   This does not pass the acceptance test.** The test is about congregations. These are places: some are closed, one
   building can hold several congregations, and the census itself is a floor. Manhattan stays 20% short, as expected
   where congregations rent theatres, schools and hotel rooms that leave no trace in any of these lists.
2. **Only 22% of IRS candidate congregations (1,161 of 5,360) can be tied by name to a located place in the same ZIP.**
   By decade of IRS recognition: 1940s 49%, 1960s 34%, 1980s 31%, 1990s 22%, 2000s 14%, 2010s 9%, 2020s 12%. By
   tradition: Mainline 51%, Catholic 46%, Orthodox 41%, Historically Black 34%, Pentecostal 17%, Evangelical 16%.
   The younger the body, and the more Pentecostal or independent, the less likely it is to have a findable place.
   This is the measured shape of what the map is missing; it is not yet a count of it.
3. The 4,199 unlinked IRS bodies cannot be split from here into "meets in a rented room", "no longer meets" and "name
   or ZIP differs between lists". The street audit is what separates the first two.

## Why no capture-recapture total is published
The work instruction asked for a total with a confidence interval. Chapman's two-list estimator on OpenStreetMap places
against IRS candidates gives about 15,300 (95% interval 14,400 to 16,100), nearly five times the census. The figure is
rejected, not published in the CSV, for three reasons that all push it upward: the IRS list keeps bodies that no longer
exist (the method assumes a closed population); linkage by name misses true matches (measured below); and a mailing
ZIP often differs from the worship ZIP. A defensible total needs each list's recall measured on the street-audit
tracts, then a stratified estimate. That is the purpose of `street_audit_plan.md`.

## Linkage check
`../build/linkname.py` links names within a ZIP. Three hand-read samples of 40 linked pairs: the first two rules gave
25 and 23 clearly right out of 40, so the rule was tightened twice; the third rule (as committed) gave 38 right, 2 wrong
(95%). Among 40 unlinked IRS bodies in the third sample, at least 3 had a true match in the same ZIP that the rule
missed (a misspelling, a word order, an extra word). So the committed rule is precise but misses links, and 22% is a
lower bound on the true linked share. Matches across ZIP codes are not attempted.

# Phase 5, step 3: street audit — plan only
`street_audit_plan.md`, sample `street_audit_sample_v0.csv` (40 tracts, seed 20261212). Not started; needs a person in
New York.

File hashes: `coverage_v0.csv` c7f22ffc6a5db76d…, `irs_linkage_v0.csv` 195e10f79d669165…, `street_audit_sample_v0.csv` d8a433dadee3b159…

# Update, 12 December 2026: coverage of the sourced directory and two tests of the two-source rule
`coverage_v2.csv`: rows shown against the 2020 Religion Census (derived borough totals only).

| Area | Census 2020 | Official directory | Two sources | Shown | Share | One source, not shown |
|---|---|---|---|---|---|---|
| Bronx | 492 | 165 | 205 | 370 | 75% | 147 |
| Brooklyn | 957 | 250 | 518 | 768 | 80% | 280 |
| Manhattan | 596 | 222 | 155 | 377 | 63% | 124 |
| Queens | 927 | 326 | 390 | 716 | 77% | 195 |
| Staten Island | 172 | 66 | 78 | 144 | 84% | 36 |
| New York City | 3,144 | 1,029 | 1,346 | 2,375 | 76% | 782 |

The two sides do not count the same thing (congregations against places), so the share is a rough guide, not a coverage rate.

**Test 1, what the rule misses** (`two_source_rule_check_v2.csv`): each official list set aside, how many of its congregations
would the four records alone have shown? Episcopal 83%, ELCA 76%, Reformed 70%, Missouri Synod 62%, Alliance 55%, PCUSA 55%,
Catholic 50%, Southern Baptist 37%, Orthodox Church in America 36%, Adventist 33%. The rule finds congregations that own a
church building and misses those that rent or share. Families with no directory are therefore under-shown.

**Test 2, how stale the rule's rows can be** (`two_source_rule_stale_v2.csv`): of 384 Catholic and Episcopal church lots with
two or more sources, 111 (29%) are not a parish on the current diocesan lists (second churches of merged parishes, chapels,
closed churches). Those lots are left off. The share for other families cannot be measured from here.

Thresholds proposed on 12 December (the 60% and 50% figures are a judgement, not a standard):
| Threshold | Result |
|---|---|
| Shown ≥ 60% of the census city-wide, ≥ 50% in each borough | Met: 76%; lowest borough 63% |
| Every point has an official directory or two sources | Met; the build stops otherwise |
| 100 rows checked against the churches' own websites, error under 5% | **Not met: not done.** Websites cannot be reached from the build machine; only names were read |
| Ethics rules enforced by the build | Partly; see `../ETHICS.md` section 4 |

## Website check of the record-based rows (12 December 2026)
`phase3/website_check_sample_v2.csv` (100 rows, seed 20261216) → `phase5/website_check_v2.csv`. Each row was searched on the web by an
automated reader working from search results; church websites themselves could not be opened from the build machine.

| Result | Rows of 100 | 95% interval |
|---|---|---|
| Place or name wrong (closed, moved, another congregation, or an owner that is not a congregation) | 9 | 4–16% |
| Family label wrong (12 of the 17 were shown as "not stated", "independent" or "other" and belong to a named family) | 17 | 10–25% |
| Either of the two | 24 | 16–33% |
| Nothing online ties the name to the address ("cannot tell") | 15 | |

Evidence behind the verdicts: listing sites only 55, news or official record 26, denomination page 9, own website 1, none 9. So the check is weak
in both directions: a "yes" resting on a listing site can be stale, and "cannot tell" is common for small churches with no web presence.
**Launch threshold 3 (under 5% error) is not met.** The four rows found closed, moved or not a congregation are removed through
`phase3/corrections_v2.csv`; the other errors are left in so the table still describes the published data. Street-number differences
(about 20 rows, usually the next door on the same lot) were not counted as errors.
Place ids (P…) are now derived from lot, ZIP and name, so they no longer change when directories are added; the sample file keeps the ids of the
build it was drawn from.

## Second check (version 1.4, 16 December 2026): 5 in 100, threshold not met
The nine errors above were traced to cause and the build changed (see `../preview/README.md`, version 1.4). A fresh sample of 100 two-record rows
was drawn from the rows as they then stood: `../phase3/website_check_sample_v3.csv`, seed 20261217. The acceptance rule is the same: place or name
wrong in fewer than 5 of 100. Result, in `website_check_v3.csv` and `website_check_v3_summary.json`:

| | first check (12 Dec) | second check (16 Dec) |
|---|---|---|
| place or name wrong | 9 | 5 |
| family label wrong | 17 | 9 |
| could not be confirmed either way | 15 | 13 |

**Threshold 3 is not met**: 5 is not fewer than 5, and with 100 rows the true rate could lie between about 2 and 11 in 100 (exact binomial, 95%).
Limits of the check itself: it was done by web search from search-result text, not by opening each church's site; 70 of the 100 verdicts rest on
listing sites alone or on nothing found; six further rows are borderline (a building sold or slated for demolition, a second name at the same
address) and were left as not wrong. The five rows found wrong were added to `../phase3/corrections_v2.csv` and are no longer shown. Three of the
nine family errors had one cause, "Baptist Church of Christ" read as Churches of Christ; that rule is fixed in `build/tradition.py`.
