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
