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
