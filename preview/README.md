# Preview page — 11 December 2026

`index.html` is one self-contained file (no map tiles, no outside scripts; about 610 KB). Open it in any browser.
Built by `../build/make_preview_v0.py` from `../build/preview_template.html`.

It shows the 553 congregations of `phase3/congregations_v1.csv` (509 with a map point, 44 known by ZIP only) over four neighbourhood measures from `phase4/`.

It is not the New York church map and must not be published as one. It covers three denominations, and says so in a banner that cannot be dismissed. The page carries `noindex`. It is not on churchmaps.org.

Checked in a headless browser: page loads with no script errors; selecting a dot, a neighbourhood and a search result fills the detail panel; shading, zoom, drag and the denomination switches work; layout holds at 390 px wide. Not checked: screen readers, Safari, real touch devices.
