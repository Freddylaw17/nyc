# Preview page

`index.html` is a single self-contained file (no network requests unless the
optional satellite layer is switched on). It follows the layout of the London
map on churchmaps.org: top bar with Map / Findings / Compare table / Method
views, side panel with Churches / Areas / Layers tabs, Leaflet map without
tiles, legend card, church and neighbourhood cards, shareable link state.

It is a **preview**, not the New York church map: it holds 553 congregations
of three denominations out of at least 3,144 counted in 2020, and says so in a
permanent notice. It carries `noindex` and is not meant to go live on
churchmaps.org in this state.

Build: `python3 build/make_preview_v1.py` (template
`build/preview_v1_template.html`; Leaflet 1.9.4 in `preview/vendor/`, BSD-2).
The earlier SVG version is `build/make_preview_v0.py`.

Differences from London, all stated on the page: no ranking, finances,
attendance or religion figures; no Gap Index; no transport/housing layers; no
"Export image".

Tested in headless Chromium at 1400x880 and 390x820: no script errors; search,
filters, church card, neighbourhood card, area colouring, borough mode, legend
highlight, table, panel hide, link state. Not tested: the satellite layer (tile
host unreachable from the build machine), Safari, screen readers, real touch.
