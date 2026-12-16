# Preview page

`index.html` is a single self-contained file (no network requests unless the
optional satellite layer is switched on). It follows the layout of the London
map on churchmaps.org: top bar with Map / Findings / Compare table / Method
views, side panel with Churches / Areas / Layers tabs, Leaflet map without
tiles, legend card, church and neighbourhood cards, shareable link state.

It is a **preview** of a sourced directory, not a census: 2,375 churches (1,029 from official directories, 1,346 confirmed by
two independent public records) against at least 3,144 congregations counted in 2020, and it says so in a permanent
notice. It carries `noindex`.

Build: `python3 build/patch_preview_v2.py` (derives `build/preview_v2_template.html` from the v1 template), then
`python3 build/make_preview_v2.py`. The build stops if a row has neither an official directory nor two records, carries an
e-mail address or a clergy title with a personal name, matches a scope-rule name, or lies outside the city.
Earlier versions: `build/make_preview_v1.py` (three denominations), `build/make_preview_v0.py` (SVG).

Differences from London, all stated on the page: no ranking, finances,
attendance or religion figures; no Gap Index; no transport/housing layers; no
"Export image".

Tested in headless Chromium at 1400x880 and 390x820: no script errors; search,
filters, church card, neighbourhood card, area colouring, borough mode, legend
highlight, table, panel hide, link state. Not tested: the satellite layer (tile
host unreachable from the build machine), Safari, screen readers, real touch.

v2, 12 December 2026, tested in headless Chromium at 1400x880 and 390x820: no script errors; family and evidence filters,
search, church card (both tiers), neighbourhood card with the "one record only" count, findings, coverage table (16 bodies),
compare table (2,375 rows), legend, no sideways scroll on the phone size. Not tested: satellite layer, Safari, screen
readers, real touch, the "Report a correction" link (needs the repository's issue tracker to be open to the public).

## Release, 12 December 2026 (owner's decision)
The owner decided to publish the page with both tiers (2,424 churches: 1,093 from official directories, 1,331 confirmed by two
records), knowing that launch threshold 3 is not met (see `phase5/README.md`: about one record-based row in four has a wrong
place, name or family) and that ETHICS.md section 4 is not complete. The accuracy statement stays on the page's Method view.
Changes for release: `noindex` removed; title and badge no longer say "preview"; the correction link on each card opens the
Church Maps correction form (private) instead of a public issue; the build also writes `index.html` at the repository root,
which GitHub Pages serves at churchmaps.org/nyc/ once Pages is switched on for this repository (Settings → Pages → main, root).
Tested in headless Chromium at 1400x880 and 390x820: no script errors; count 2,424; Findings, Compare table, Method text,
search ("Nazarene": 43). Not tested: the live URL, the form link's prefilled field, satellite layer, Safari, screen readers.

## Tests after release, 13 December 2026
- **Correction form.** The form's "Which map" question is a required choice with only "London 倫敦" and "Hong Kong 香港", so the first
  link (map name in that field) could not work. The card link now pre-fills Church ID and Church name (confirmed: both values come back in
  the form page) and sends "New York 紐約" for the map question, which takes effect once the owner adds that option to the form.
- **Satellite layer.** Esri World Imagery tiles load (24 of 24, no failures) under the neighbourhood colours in headless Chromium.
- **Keyboard and screen reader, by inspection, not with a real screen reader.** Every input and button has a name; no image lacks alt text;
  text contrast 6.0:1 or better on the elements measured; all controls are reachable with Tab. Fixed: the result count is now announced
  (`aria-live`), opening a church card moves focus to the card, closing it returns focus to the search box. Still weak: the three panel tabs
  and four views are plain buttons without tab roles; the church list is one Tab stop per church (2,424) with no skip link; map dots cannot
  be reached by keyboard (the list is the keyboard route).
- **Safari.** Not tested: the build machine has Chromium only.

## 13 December 2026: Chinese churches, language or community filter
2,530 churches shown (1,229 from directories, of which 136 from the Chinese community directory only; 1,301 by two records). The Language
filter is now "Language or community" (tags from directory language fields and from church names, basis shown on the card); Chinese names
are shown and searchable. Tested in headless Chromium at 1400x880 and 390x820: no script errors; filter Chinese 172, Cantonese 47,
Spanish 279, Korean 37; search "靈糧" 4, "華人" 31; card shows the Chinese name and the basis text.

## Version 1.1, 15 December 2026: closer to the London page, on New York data
Added by `../build/patch_align_london.py` (run from `patch_preview_v2.py`), with data from `../phase4/nta_more_v0.csv` and `../phase4/layers_v0.json`.
| London has | New York now has | Why not a copy |
|---|---|---|
| Ward measures in groups | 24 neighbourhood measures in five groups: people (incl. race and Hispanic origin, age), need, languages at home, housing and growth, churches in the records | The U.S. census has no religion question; race and Hispanic origin are the standard American measures |
| Compare with a second measure | Second measure: outlines the highest quarter on both, a scatter of neighbourhoods and a rank correlation | Same function |
| Church Presence Gap Index, robust wards outlined | Two church counts per 10,000 (lower and upper), neighbourhoods low on both outlined | An index would measure gaps in the list, not in church presence |
| Transport layers (TfL) | Subway and Staten Island Railway lines, 445 stations, step-free filter (MTA) | |
| Social housing estates | NYCHA developments | |
| New homes, growth areas | New homes 2021–2025 and homes with a permit, per 100 homes (City Planning) | |
| Export image | Export image (PNG of the map as shown, with a caption box) | Satellite photo not included |
| Text summary, downloads, citation | `<noscript>` summary, `data/nyc_churches.csv`, `data/nyc_churches.geojson`, `data/nyc_neighbourhoods.csv`, "Cite this map" | |
| `/london/facts/`, `/london/borough/` | `/nyc/facts/`, `/nyc/borough/` and five borough pages (`../build/make_static_pages.py`) | No Christian-share or gap-index figures |
| Web fonts | Same three families, from Google Fonts | The page is no longer one self-contained file: fonts load from Google |

Not carried over: finances and rank, attendance, founding year (no public source); walking-distance layer (not built); visitor analytics (the London page loads Google Analytics; this page does not).

Tests on this build, headless Chromium 1400×880 and 390×820, 15 December 2026: no script errors; all 24 measures draw at neighbourhood and borough level; second measure (Chinese at home × churches shown): 124 neighbourhoods compared, 9 outlined, rank correlation −0.12; low-on-both outline: 41; layers: 445 stations, 214 developments, lines drawn; exported PNG written; a copied link restores measure, outline and layers; Findings and Method show the new sections; no sideways scroll on the small screen. Not tested: Safari, a screen reader, the fonts (Google's font host is not reachable from the build environment).

## Version 1.2 (15 December 2026): Christian schools and seminaries
Layers tab → "Christian schools and seminaries": 222 schools (squares, coloured Catholic / Orthodox / Protestant and other) and 2 seminaries (diamonds). Point at one for its name, the affiliation the state records, grades, pupils on 1 October 2025 and address. Applied by `../build/patch_schools.py`; data from `../build/make_schools_v0.py` (see `../phase4/README.md`, step 5). Download: `data/nyc_christian_schools.csv`. Link letters in `ly`: `c` all, `k` Catholic, `o` Orthodox, `p` Protestant and other, `m` seminaries.

Tests, headless Chromium 1400×880 and 390×820: no script errors; 224 markers with `#ly=c`; filters show 159 / 5 / 58 / 2; the link restores the choice; tooltips for a seminary and a school read correctly; legend keys appear; export image includes the markers; Method view shows the source paragraph with its figures filled in; one research link remains in the Method view. Not tested: Safari, screen reader, web fonts.

## Version 1.3 (15 December 2026): new housing from building records
Layers tab → "New housing, building by building": circles for building jobs of 20 or more homes, completed 2021–2025 (filled) or permitted and not complete (ring), sized by homes; the tooltip gives address, homes, year and churches shown within 500 m. Areas tab: the two housing measures are now added up from the same records, and "New-building homes in buildings of 50 or more, %" is new (25 measures). Findings: "Large new buildings and the churches near them". Applied by `../build/patch_housing.py`; see `../phase4/README.md`, step 6. Download: `data/nyc_new_housing_sites.csv`. Link letters in `ly`: `n` completed, `g` permitted, `b` both.

Tests, headless Chromium 1400×880 and 390×820: no script errors; `#m=big&ly=bc` restores measure and both layers (2,063 circles, 224 school markers); filters show 1,404 / 659; tooltips read correctly for a completed building, a permitted one and one with no church nearby; export image includes the circles; Findings and Method paragraphs show their figures; one research link in the Method view. Not tested: Safari, screen reader, web fonts.

## Version 1.4 (16 December 2026): names, closures, a Korean directory, community board lists, pages for search
What changed in the data (all in `../build/make_congregations_v2.py` unless stated):
- **Names.** The nine place-or-name errors of the 12 December check were traced to cause. Most were wrong names, not closed churches. The owner's name is now read from the City's current lot file (the exemption file's name is older and cut short); an owner that is a company or a regional body is never used as a church name (95 lots: counted, not shown); where the owner is a congregation of another family than the recorded name, the two names were checked by web search (`../phase3/name_rulings_v2.csv`, 56 lots in conflict: 12 take the owner's name, 20 keep the recorded name, 24 not settled and not shown).
- **Closures.** A second record of removal: a new residential building, or a conversion to three or more homes, permitted on the lot since 2015 in the planning job file (5 lots removed, `../phase3/removed_rebuilt_v2.csv`). Buildings and planning records catch few closures.
- **Korean church directory** (kcmusa.org, `../build/fetch_kcmusa.py`; name and address only): 193 churches in the city read, 181 new rows after merging. 114 have a point; the rest are at a home address (withheld) or an address the tax-lot table does not match.
- **Community board lists** (`../build/make_cb_pairs.py`): nine of the 59 boards publish a list of houses of worship. Only (church name, address) pairs are kept, 461 of them; clergy names and phones are never stored, and the page copies stay outside the repository. A pair is a second record for a place another list already shows: 9 places gained a point this way.
- **Hispanic churches.** No council of Hispanic Pentecostal churches publishes a readable list (searched again; two sites could not be reached). Nothing was added from such a list.
- **The 36 large new-housing sites with no church shown within 500 m** (`../build/check_housing_gaps.py`, `../phase4/housing_gaps_v0.csv`): 24 have some other record of a place of worship within 500 m, 12 have none in any list.

What changed on the site: sharing tags and a Dataset description in the head of the map page (`../build/patch_seo.py`); 197 neighbourhood pages, 18 language and community pages and 15 church-family pages with list markup and breadcrumbs (`../build/make_static_pages.py`, 240 pages in all, listed in `../phase5/static_pages_v0.txt`).

**Checks finished later on 16 December 2026.** The fresh 100-row check (`../phase5/website_check_v3.csv`): 5 rows with the wrong place or name (was 9), 9 with the wrong family label (was 17), 13 not confirmed either way. The aim of fewer than 5 in 100 is **not met**; 70 verdicts rest on listing sites alone. The five rows were removed (`../phase3/corrections_v2.csv`), so the page shows 2,644 churches, and "Baptist Church of Christ" is no longer read as Churches of Christ. The web search of the 36 sites (`../phase4/housing_gaps_webcheck_v0.csv`): a named congregation within 500 m at 3, none found at 25, unclear at 8; distances were measured against the City lot file where the lot could be found.

Tests, headless Chromium 1400×880 and 390×820: no script errors; 2,649 churches; the head's structured data parses (WebSite, WebPage, Dataset); a Korean-directory church opens from its link; the new Method and Findings paragraphs show their figures; the schools and new-housing tests of versions 1.2 and 1.3 still pass; nine static pages opened and their structured data parsed. Not tested: Safari, screen readers, web fonts, the search engines' own validators.
