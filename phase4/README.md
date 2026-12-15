# Phase 4, step 1: neighbourhood measures from the American Community Survey — 11 December 2026

Built by `../build/make_nta_acs_v0.py`. Output: `nta_acs_v0.csv`, one row for each of the 262 NTAs (197 residential).

## Source
Census Bureau, American Community Survey 2020–2024 5-year estimates, table-based summary file (www2.census.gov, no key needed). Tables B05002 (place of birth), B17001 (poverty), C16001 (language spoken at home, age 5 and over), B19025 (aggregate household income), B11001 (households). The national files were cut down to New York City's 2,327 tracts and five counties and saved in `../raw/acs2024/`. Tracts are added up to NTAs with the city's own equivalency file.

## Measures
Each has an estimate, a 90% margin of error, and a reliability grade.
- Foreign-born share of residents
- Share below the poverty line
- Language at home: English only, Spanish, Chinese, Korean, Russian/Polish/other Slavic, French/Haitian Creole, Arabic
- Share who speak English less than "very well"
- Mean household income (aggregate income divided by households)

Reliability grade: from the coefficient of variation (margin ÷ 1.645 ÷ estimate). Below 12% high, 12–30% medium, above 30% low. A low grade means the figure should not be mapped or ranked.

| Measure, 197 residential NTAs | high | medium | low | no estimate |
|---|---|---|---|---|
| Foreign-born | 194 | 3 | 0 | 0 |
| Below poverty | 126 | 71 | 0 | 0 |
| English only at home | 197 | 0 | 0 | 0 |
| Spanish at home | 119 | 75 | 3 | 0 |
| Limited English | 156 | 39 | 2 | 0 |
| Mean household income | 189 | 8 | 0 | 0 |
| Chinese at home | 40 | 84 | 66 | 7 |
| Russian/Polish/Slavic at home | 16 | 80 | 97 | 4 |
| French/Haitian Creole at home | 7 | 75 | 112 | 3 |
| Korean at home | 1 | 29 | 135 | 32 |
| Arabic at home | 1 | 18 | 167 | 11 |

So the six broad measures are usable for nearly every neighbourhood. The single-language shares are usable only where that language community is large; elsewhere they are too uncertain to publish.

## Check against the Bureau's own figures
Borough totals built from tracts were compared with the county rows in the same files, for foreign-born, below poverty and Spanish at home: 15 comparisons, all 15 estimates equal to the published figure. The script prints this check on every run.

Margins of error: ours follow the Bureau's approximation rules for adding estimates and for shares. Compared with the published county margins, ours are larger in 14 of 15 cases (up to 2.5 times for Spanish at home) and smaller in one (Queens, below poverty: 7,896 against 8,517). The NTA margins are therefore approximate, mostly on the cautious side. Exact margins would need the Bureau's replicate-weight tables.

## Limits
- Mean, not median, household income: a median cannot be added up from tracts. The mean is pulled up by very high incomes, so it overstates the typical household in wealthy areas.
- The Bureau withholds aggregate income for some tracts (110 tract-values missing). For an affected NTA the mean covers the remaining tracts only; the column `income_tracts_missing` says how many were left out.
- ACS 2020–2024 population (8,483,844) is a five-year survey average and differs from the 2020 census count (8,804,190) used in `phase2/nta_v0.csv`. Rates per person in later steps must say which one they use.
- C16001 groups languages. Chinese covers Mandarin and Cantonese together; Russian, Polish and other Slavic languages are one line; French includes Haitian Creole and Cajun.
- No religion measure: the United States census does not ask one. The London index's "not Christian %" has no counterpart here.
- The Social Vulnerability Index (the planned stand-in for London's deprivation index) is not included; its host is not reachable from this environment. Poverty share is the interim stand-in.
- `phase4/nta_acs_v0.csv` sha256 dddefed751dc0ba2… 48699 bytes

## Step 2: Social Vulnerability Index — added later on 11 December 2026
Built by `../build/make_nta_svi_v0.py` → `nta_svi_v0.csv`.
Source: CDC/ATSDR Social Vulnerability Index 2022, New York State tract file (svi.cdc.gov; a United States government work, free to reuse). The NYC tracts and rank columns are in `../raw/svi/`.
- The index ranks each tract among New York State tracts, 0 (least vulnerable) to 1 (most), overall and on four themes.
- A rank cannot be added up. The NTA figure is the population-weighted mean of its tracts' ranks. The lowest and highest tract rank are given beside it.
- 2,324 of the city's 2,327 tracts are in the file. All 197 residential NTAs have a value.
- Check: across the 197 residential NTAs the index and the ACS poverty share (built separately) have a Spearman rank correlation of 0.89. The two agree on the order of neighbourhoods but are not the same measure.
- Limit: in 78 NTAs the tracts span more than half the rank scale. One number hides a mixed neighbourhood there.
- Limit: the ranks are relative to New York State, not to the city.

## Step 3: age, renting, new homes and two church counts — added 15 December 2026
Built by `../build/make_nta_more_v0.py` → `nta_more_v0.csv`. Inputs fetched by `../build/fetch_acs_more.py` (ACS tables B01001 and B25003, cut to city tracts in `../raw/acs2024/`) and from NYC Open Data (`../raw/layers/housing_db_nta.json`, Department of City Planning Housing Database by 2020 NTA, dataset kyz5-72x5, read 15 December 2026).
- **Aged under 18, aged 65 or over, households that rent:** added up from tracts with the same margin-of-error rules as step 1. Check: all 15 borough totals equal the Bureau's published county rows. Reliability is high in at least 192 of 197 residential NTAs for each.
- **Race and Hispanic origin** shown on the page come from the 2020 census full count already in `../phase2/nta_v0.csv`, not from the survey.
- *(Superseded on 15 December 2026 by step 6: these two housing figures are now added up from building records.)*
- **New homes 2021–2025 per 100 homes in 2020:** net homes completed (new buildings and alterations less demolitions) in the five full years 2021 to 2025, over the 2020 census count of homes. City total 166,846 net homes on 3,618,635. **Homes with a permit, not yet complete:** 90,290. NTAs with under 500 homes get no rate.
- **Two church counts per 10,000 residents (2020):** a lower count (churches shown, `../phase3/congregations_v2.csv`) and an upper count (adding places seen in one record only, `../phase3/unconfirmed_places_v2.csv`). A neighbourhood is "low on both" when it is in the lowest quarter of residential neighbourhoods on both counts (41 neighbourhoods), "high on both" when in the highest quarter on both (42). 72 of the 2,530 churches have no neighbourhood (placed by ZIP code only) and are in neither count.
- This is New York's stand-in for London's Church Presence Gap Index. It is not an index: there is no religion figure to weigh against, and both counts miss churches with no public record. Coverage against the 2020 Religion Census also differs by borough (69% in Manhattan, 87% in Queens), so comparisons across boroughs are weaker than comparisons within one.
- Limit: residents are counted in 2020. Where many homes were added since, the rate per 10,000 is too high.
- Limit: a neighbourhood's borough is the one in the city's NTA file. Kingsbridge-Marble Hill and Rikers Island count in the Bronx, so borough resident totals differ slightly from county totals.

## Step 4: map layers — added 15 December 2026
Built by `../build/make_layers_v0.py` → `layers_v0.json` from `../raw/layers/`:
- Subway lines: MTA Subway Service Lines (data.ny.gov s692-irgq), 29 services including the Staten Island Railway, simplified to about 8 m and drawn in the MTA's trunk-line colours.
- Subway stations: MTA Subway Stations (data.ny.gov 39hk-dx4f), 496 station records merged to 445 station complexes. A complex is marked step-free only when every part is fully accessible (127).
- Public housing: NYCHA Public Housing Developments (NYC Open Data phvi-damg), 214 development outlines.
- Not built: a walking-distance-to-church layer, which the London map has. It would mislead while the church list is incomplete.

## Step 5: Christian schools and seminaries — added 15 December 2026
Built by `../build/make_schools_v0.py` → `schools_v0.json` (page), `schools_check_v0.json` (figures quoted in the Method view) and `../data/nyc_christian_schools.csv` (download), from `../raw/schools/`:
- **Schools:** New York State Education Department, Non-Public School Enrollment by Grade 2025-26 (count day 1 October 2025; file last updated 15 May 2026). 811 non-public schools in the five boroughs; 218 carry a Christian affiliation (158 Roman Catholic, 20 "Christian Fundamentalist", 9 Episcopal, 8 Lutheran, 7 Seventh-day Adventist, 6 Quaker, 6 Greek Orthodox, 2 Baptist, 1 Presbyterian, 1 Mennonite). The state's category "Christian Fundamentalist" is shown as "Christian, no denomination named".
- **Location:** the state file has no address. Each school is matched by name and borough to the city's Facilities Database (NYC Open Data ji82-xba5, non-public schools, source `nysed_activeinstitutions`): 217 exact name matches; 2 pairs with one name told apart by school level or school district. One school is placed from the federal survey. 2 could not be placed and are left out (a Greek Orthodox school in Manhattan and a Catholic elementary school in the Bronx).
- **Cross-check:** NCES Private School Universe Survey 2023-24, public-use file (only schools that answered). 368 city schools are in both files; 356 agree on whether the school is Christian. 6 the state lists as "Independent" told the survey they are Christian and are added, marked in `source`. 6 the state lists as Christian told the survey they have no religious orientation (two are archdiocesan schools); the state record is kept.
- **Seminaries:** Association of Theological Schools member list: 2 accredited schools inside the city (General Theological Seminary, Union Theological Seminary). St Joseph's Seminary and St Vladimir's Orthodox Theological Seminary are in Yonkers, outside the map. The city's Facilities Database was not used for colleges: it still lists colleges that have closed.
- **Result:** 222 schools (159 Catholic, 5 Orthodox, 58 Protestant and other) with 65,595 pupils, and 2 seminaries.
- Limits: a school that did not report to the state in 2025-26 is missing. The affiliation is an administrative category, not a statement of what a school teaches. Schools the survey calls Christian but whose state name did not match are not added. Jewish (360), Islamic (18) and non-religious schools are outside this layer.

## Step 6: new housing from building records — added 15 December 2026
Replaces the neighbourhood-level housing input of step 3. Source: NYC Department of City Planning Housing Database, project-level file (NYC Open Data br6q-ssj3, version 26Q2.1), one row per Buildings job that changes the number of homes. `../build/fetch_housing_projects.py` keeps jobs completed in 2021 or later and jobs with an open permit (36,549 rows, `../raw/housing/`).
- **Neighbourhood figures** (`../build/make_nta_more_v0.py`): net homes completed 2021–2025 = jobs complete in those years, not withdrawn. **Check, enforced in the script:** for each of the 262 areas the total equals the city's own neighbourhood file (kyz5-72x5); city total 166,846 in both.
- **Homes with a permit:** permits issued in 2021 or later and not complete: 89,543 homes. 14,853 homes on older open permits are left out as unlikely to be under way. The city's neighbourhood file gives 90,290 with its own cut-off, so this figure changed slightly from version 1.1.
- **New columns** in `nta_more_v0.csv`: homes in new buildings (154,593 city-wide), net homes from alterations (17,612), homes demolished (5,395), new buildings of 20+ homes, and the share of new-building homes in buildings of 50 or more (blank where under 100 homes were built; 144 neighbourhoods have a figure).
- **Sites layer** (`../build/make_housing_sites_v0.py` → `housing_sites_v0.json`, `../data/nyc_new_housing_sites.csv`): jobs adding 20 or more homes: 1,404 completed 2021–2025 (145,813 homes, 87% of the net total) and 659 permitted (80,095 homes). Smaller jobs, mostly one- and two-family houses, are counted but not drawn.
- **Churches near large buildings:** for each site, churches shown within 500 m in a straight line. Of 414 jobs that added 100 homes or more (101,455 homes), 36 (10,027 homes) have none. Limits: the church list is incomplete (69–87% of the 2020 Religion Census count by borough) and one-record places have no point, so this is a list of places to look, not a finding that no church is there. Straight-line, not walking, distance.
- Not used: the file's count of affordable homes. One housing-agency project can be tied to several jobs, so adding it up by job could count homes twice.
