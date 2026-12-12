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

## Step 6: Buildings filings that show worship use (`dob_worship_v0.csv`, built by `../build/make_dob_worship_v0.py`), 12 December 2026
**Change of plan, stated plainly.** The step was to use certificates of occupancy. The City's two open certificate files
(`bs8b-p36w`, `pkdm-hqz6`) carry no field for use or occupancy group, so they cannot show worship. Job filings can: each
has the applicant's description of the work and the owner's organisation name. Sources: `ic3t-wcy2` (1989 to the 2020s,
35,119 filings kept) and `w9ak-ipjd` (DOB NOW, 6,613 kept), fetched by `../build/fetch_dob_worship.py`.

| Result | Lots |
|---|---|
| Lots with any worship evidence | 6,043 |
| … already in the lot table as a church building (class M1, any faith by name) | 2,112 |
| … already in the lot table, other religious lot | 1,229 |
| … **not in the lot table** | 2,702 |
| of those: a filing describes work on a church or house of worship | 753 (Brooklyn 249, Queens 221, Bronx 143, Manhattan 112, Staten Island 28) |
| of those: only the owner is a church (housing, houses, land: use not stated) | 1,769 |
| of those: church removed (converted or demolished) | 112 |
| of those: accessory only (parking, parish house) | 68 |

The 753 are the catch of this step: buildings that are not church buildings on the tax roll, where a filing says
"convert store to church", "legalize house of worship on 1st floor" and the like. Last filing: 347 in 2015 or later,
237 in 2005 to 2014, 169 older. Only 275 carry a church's name; the rest are filed by a landlord.

Events found across all lots: 866 lots with a filing that creates or legalises a church (1990s 155, 2000s 226,
2010s 294, 2020s 190); 145 lots where the latest evidence is the church's conversion or demolition (1990s 13, 2000s 25,
2010s 52, 2020s 55). Of the 2,602 Christian-named church lots, 1,809 have a filing and 12 read as removed: these 12
should be checked first, since the tax roll still classes them as churches.

Hand check (50 "not in the lot table" lots drawn at random, seed 20261212, against the first version of the rules):
31 showed worship use on the lot at the time of filing, 8 showed the church being demolished or converted away,
7 were accessory (parking, parish house), 3 could not be judged from the text, 1 was false ("cathedral ceiling" in a
house). The rules were then changed to separate removals and accessory work and to fix the false match; **the changed
rules have not been re-checked on a fresh sample.**

Limits
- A filing shows a church at that address in that year. It does not show the church is there now, and it does not name
  the congregation in most cases.
- A congregation that rents a room and never needs a permit is absent. This list catches conversions, not sub-lets.
- Code or zoning status is deliberately not carried into the output (see `../ETHICS.md` rule 5).
- Raw filings are not committed (27 MB; the owner-name field can hold a private person's name). Re-fetch with the script.
  sha256 at fetch: `jobs_worship_bis.json` 976ebfd4ba1125b6…, `jobs_worship_now.json` 1bfd260b7ae043d8…

## Step 7: IRS church registrations (`irs_bmf_v0.csv`, built by `../build/make_irs_bmf_v0.py`), 12 December 2026
Source: IRS Exempt Organizations Business Master File, New York State (`www.irs.gov/pub/irs-soi/eo_ny.csv`, public
domain, 125,979 rows, sha256 585089780bf902fe…, read 12 December 2026).

| Result | Number |
|---|---|
| Religious organisations with a New York City mailing ZIP | 13,921 (11,690 classed by the IRS as a church) |
| Sorted by name: Christian 6,139; Jewish 4,366; Muslim 305; other faiths 345; unclear or not an organisation name 2,563; left out or Oneness pattern 203 | |
| **Candidate Christian congregations** (IRS church class, Christian name or a denominational group ruling, not a school, order, fund or office, not left out by scope) | **5,360**: Brooklyn 1,788, Queens 1,626, Bronx 1,033, Manhattan 707, Staten Island 206 |
| Tradition known from an IRS group ruling (stronger than the name) | 741 |
| Year the IRS recognised them | 1940s 244, 1950s 132, 1960s 360, 1970s 433, 1980s 498, 1990s 1,077, 2000s 1,138, 2010s 954, 2020s 513 |

5,360 is 1.7 times the Religion Census count (3,144). It must not be read as the number of churches:
- the IRS does not remove a church that has stopped meeting, because churches file no annual return;
- the address is a mailing address (a pastor's home, a lawyer, a PO box), not the place of worship;
- churches need not register at all, and many under a denominational group ruling are not listed singly;
- 1,199 religious organisations with names the rules could not read are not counted.

Privacy: the "in care of" column, the street address and any "C/O person" tail in a name are dropped before anything is
written. Only ZIP code and borough are kept. `raw/irs/eo_ny_religious_nyc.csv` (sha256 335e5db632738125…) holds the
13,921 kept rows in that reduced form; the full IRS file is not committed.

## Step 8, 12 December 2026: seven more public directories (`directories_v0.csv`)
Built by `../build/make_directories_v0.py` from `../raw/directories/<body>/`. Each site's robots.txt was read first; stated
crawl delays (10 s for the Southern Baptist and Orthodox sites) were kept. 479 congregations inside the city:

| Body | Rows | On a church lot | How it was read |
|---|---|---|---|
| Southern Baptist Convention | 125 | 52 | Church search within 25 miles of New York (9 result pages), then one page per church with an NYC ZIP (`build/fetch_directories.py sbc`). The list holds only churches that reported or gave in the last three years; most entries give no street address, only coordinates |
| Seventh-day Adventist, Greater New York Conference | 117 | 65 | The conference locator's own data file, one request. Schools and service centres dropped. The Northeastern Conference is **not** read |
| Evangelical Lutheran Church in America, Metropolitan New York Synod | 75 | 66 | The synod's "Find a church" query, one request |
| Reformed Church in America | 61 | 48 | Church finder, one request, 30-unit radius |
| Christian and Missionary Alliance | 56 | 34 | Church finder, one request, 30-mile radius |
| Lutheran Church—Missouri Synod | 34 | 26 | The locator opened in a browser and searched once per NYC postal place name, one search every five seconds (`build/fetch_lcms.js`) |
| Orthodox Church in America | 11 | 5 | State parish list, then one page per parish in an NYC place (`build/fetch_directories.py oca`). 2 pages had no street address and are missing |

Privacy: clergy names and e-mail addresses are removed from the saved files; the Orthodox parish pages (which print clergy home
addresses), the Southern Baptist church pages and the Missouri Synod responses are not committed (`.gitignore`).

Tried and not read:
- United Methodist (www.umc.org), Assemblies of God (ag.org), Seventh-day Adventist world directory (www.adventistdirectory.org),
  Greek Orthodox Archdiocese (www.goarch.org): each answers with a browser-verification page. Not worked around.
- United Church of Christ, Nazarene, Salvation Army, Presbyterian Church in America, Northeastern Conference (Adventist),
  Metropolitan New York Baptist Association, American Baptist Churches of Metropolitan New York: a finder exists but runs on a
  script or a third-party host that has not been read yet.

Not checked: whether each body's list is complete (no body states its own NYC total on the page read); the two missing Orthodox parishes.

## Step 9 (12 December 2026): two more directories, and the home-address check
- **Church of the Nazarene** (Metro New York District list in `findachurch.nazarene.org`; 39 inside the city) and **Presbyterian Church in America**
  (New York list in `presbyteryportal.pcanet.org/ac/directory`, then each church's page for its meeting address; 25 inside the city) are added to
  `directories_v0.csv` (543 rows). E-mail addresses, clergy names and mailing addresses are dropped before anything is saved.
- **Not read, and why.** United Church of Christ (`engage.suran.com`) and the Adventist Northeastern Conference (`www.eadventist.net`): their
  `robots.txt` turns away Anthropic's readers by name, so this project does not read them. Salvation Army and the Metropolitan New York Baptist
  Association: the finders load from hosts the build cannot reach. American Baptist Churches of Metropolitan New York: no church list is published.
- **Home-address check** (`build/lookup_directory_lots.py`, cache in `raw/pluto_directory_lookup.json`). Each directory address that is not on a known
  religious lot is looked up in the City's tax-lot table. Address found on a one- to three-family or small walk-up lot (classes A, B, C0–C3) with no
  religious exemption, or carrying an apartment or unit number in a residential building: the address and point are withheld
  (`address_withheld` column) and the church is counted in its ZIP only. 14 rows are withheld. 86 of 127 addresses were found; the rest
  (and rows with no street address) could not be checked. A nearest-lot match is never used to withhold, because it can be the house next door.

## Step 10 (13 December 2026): Chinese church directory, and language or community tags
- **Chinese church directory** (`church.oursweb.net`, kept by the Chinese Christian Network Development Association; `build/fetch_oursweb.py`,
  `raw/directories/oursweb/ny.json`). 254 New York State entries read; 159 are churches inside the city with a street address (32 schools,
  agencies and bookshops, 6 bodies outside the scope rules, and entries outside the city are left out). It is a **community-kept list**: churches
  correct their own entries, the list states no denomination, and nothing was checked here. Family is read from the name; otherwise "Family not
  stated". It supplies the Chinese name (`name_local`) and the languages used. Entries that match a church already shown are merged into it.
  Representatives' names and e-mail addresses are not saved.
- **Language or community tags** (`build/language.py`; columns `language_community`, `language_basis` in `phase3/congregations_v2.csv`).
  A tag comes either from a directory's own language field or from a word in the church's own public name ("Iglesia", "Korean", "Eglise",
  "華人"). The basis is stated on every card. A name tag says which community a church names itself for, not the language of every service.
  698 of 2,530 churches carry a tag: Spanish 279, English 236 (only where a directory states it), Chinese 172, Korean 37, French or Haitian
  Creole 32, Greek 20, and 30 smaller groups. Churches whose name gives no hint (most English-named immigrant churches) carry none, so
  every count is a floor. Other language communities have no directory read yet: Korean and Hispanic council lists are the next candidates.
