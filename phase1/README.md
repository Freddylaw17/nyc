# New York City church map — Phase 1: portability audit and data model

Date: 11 December 2026. Reference: churchmaps.org/london as published on 10 December 2026 (5,090 churches, 684 wards, 96 church fields, 100 ward columns, 37 selectable ward measures).

## What was done
1. Read the London map's full method text, both CSV downloads and the measure definitions in the page code.
2. Classed every London layer, ward column, church field, method and repeatable check as **direct**, **substitute** or **unavailable** for New York City: `portability_audit.csv` (131 rows). A script confirms that every one of London's 96 church columns and 100 ward columns is covered.
3. Designed the NYC data model: `schema.sql` (six tables; loads without error in SQLite).
4. Reviewed the licence of each proposed source against an ODbL release: `licence_review.csv` (26 sources).
5. Wrote the inclusion rules, carried over from London with NYC additions: `scope_rules.md`.

## What was not done
No church list has been built. Most NYC sources are named from prior knowledge; three were then checked live (see "First live checks"). In the audit, 25 of 131 rows are marked `verify`: the source must be confirmed on first download. No count of New York churches is given anywhere in these files, because none has been measured.

## Result of the audit
| London item type | Direct | Substitute | Unavailable |
|---|---|---|---|
| Geography (5) | 2 | 3 | 0 |
| Ward measures and columns (43 rows) | 20 | 9 | 14 |
| Map layers (12) | 8 | 4 | 0 |
| Church fields (52 rows) | 10 | 7 | 35 |
| Methods (13) | 10 | 3 | 0 |
| Repeatable checks (6) | 5 | 1 | 0 |

Three findings decide the design.

**1. The faith layer cannot be copied.** The US census asks no religion question. London's first index input (not Christian, %), the 2001–2021 trend and every interfaith layer have no small-area source. What exists: counts of congregations and adherents reported by religious bodies, at borough level only (US Religion Census 2020), and survey models.

**2. The finance layer cannot be copied.** US churches do not file public accounts. The 35 finance fields, the spending rank and the size weight are unavailable. The London map began as a ranked index of 1,000 churches by spending; NYC cannot begin that way.

**3. A church is not a building.** London stores one row per registered charity. In NYC several congregations commonly share one building and many rent storefronts or halls, so the model stores sites and congregations separately and links them.

NYC is stronger than London in four places: an official list of public housing developments; point-level crime for the whole city; tract-level language data; and a tax-lot key (BBL) that makes record linkage far more reliable than name-and-distance matching.

## Decisions needed
Each has a recommendation; work can proceed on the recommended option and be changed later.

| # | Decision | Recommended | Alternative |
|---|---|---|---|
| D1 | Area unit for the map | NTA 2020 (197 residential areas) with 59 Community Districts for ranked pages | Census tracts (about 2,300): finer, but ACS margins of error become large |
| D2 | Gap index without a faith input | Three measured inputs as the default; a four-input variant with modelled faith share as an option, clearly labelled | Four inputs by default, accepting a modelled input |
| D3 | Modelled faith share | Publish at PUMA level (55 areas) with intervals, as its own layer, never quoted as a count (the Shenzhen rule) | Do not publish any modelled religion figure |
| D4 | Oneness Apostolic churches — **decided 11 Dec 2026: left out** | Keep the London rule (left out where doctrine is established) and publish the left-out list | Include them as a flagged group, because they are a large part of Hispanic and Black Pentecostalism in NYC |
| D5 | Size of a church | No rank at launch; show building floor area and assembly capacity as facts about the building | Rank by floor area (misleading for renters) |

## Risks specific to New York
- **Storefront and renting congregations** are the group most likely to be missed and are concentrated in poorer, immigrant areas. London found the same pattern (73% of churches with no denomination group had no confirmed place). The index will understate church presence exactly where it reports the largest gaps unless the street audit and the DOB records work.
- **Rivers.** A 1 km straight line crosses the East River and the Harlem River. The catchment step must not match across water.
- **Sample data.** ACS figures carry margins of error; London's census figures did not.
- **Harm.** Listing immigrant congregations carries a risk London did not have. See `scope_rules.md` section 7.

## Acceptance tests for Phase 5 (fixed now, before any data is seen)
| Test | Pass |
|---|---|
| Catholic and Episcopal congregations against the four diocesan directories | Equal, or each difference explained in a published list |
| Congregations per borough against US Religion Census 2020 | Within ±15%, or explained |
| Stratified street audit, about 40 tracts | Recall ≥ 85%, precision ≥ 95% |
| Capture-recapture estimate of all congregations | Published with a 95% interval |
| NTA populations | Sum to 8,804,190 (2020 Census) |
| External review | Replies from at least five denominational or language-group networks |
| Rebuild from raw files by a third party | Identical output hashes |

## First live checks (11 December 2026)
| Check | Result |
|---|---|
| PLUTO version on NYC Open Data | 26v3, 858,312 tax lots |
| Lots with building class M1 (house of worship, all faiths) | 3,768: Brooklyn 1,463, Queens 1,005, Bronx 565, Manhattan 551, Staten Island 184 |
| Other religious classes | M2 mission 55, M3 parsonage 495, M4 convent 121, M9 other religious 1,060 |
| M1 lots by owner name (rough keyword sort, not a count of churches) | about 2,170 Christian-sounding, 590 Jewish-sounding, 70 Muslim, 35 other faiths, 900 unclear (LLCs, individuals, abbreviations) |
| NTA 2020 | 262 areas, 197 residential |
| Census API | Now refuses requests without a key; a free key is needed |
| Overpass (OpenStreetMap) | The public server bans this cloud address; use a Geofabrik extract instead |

What this shows: M1 is a list of buildings of every faith, so it gives sites, not Christian congregations; owner names alone cannot sort a quarter of them; and it holds no storefront or renting congregations. It is a floor for the site table, not the church count.

## Phase 2 needs these hosts allowed
Already allowed: `data.cityofnewyork.us`, `api.census.gov` (needs a key), `overpass-api.de` (banned, not usable). Still needed: `download.geofabrik.de`, `www2.census.gov`, `svi.cdc.gov`, `www.irs.gov`, `apps.irs.gov`, `nces.ed.gov`, `data.ny.gov` (MTA), `www.thearda.com`, `dataverse.harvard.edu`, `overpass-api.de`, plus the denominational directory sites.

## Files
- `portability_audit.csv` — built by `../build/make_audit.py`
- `schema.sql`
- `licence_review.csv`
- `scope_rules.md`
