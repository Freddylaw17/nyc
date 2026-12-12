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
