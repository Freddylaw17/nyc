# Street audit plan (draft v0, 12 December 2026)

**Purpose.** Every list we hold (tax roll, OpenStreetMap, IRS, Buildings, directories) misses some churches and keeps
some that have closed. Only walking the streets shows how many. The audit gives, for each list, two measured numbers:
- **recall**: of the places of Christian worship found on the street, the share the list already had;
- **precision**: of the places the list shows in the tract, the share that are still there.

**Sample.** `street_audit_sample_v0.csv`, drawn by `../build/make_street_audit_sample.py` (seed 20261212, reproducible).
40 residential census tracts with at least 1,000 residents: Brooklyn 12, Queens 11, Manhattan 7, Bronx 6, Staten Island 4.
Inside each borough the tracts are spread evenly from the lowest to the highest poverty rate. The sample holds 143,790
residents (1.6% of the city) and 51 known church lots.
Staten Island is over-sampled (4 instead of 2) so that it can be reported at all; `inclusion_probability` in the file
allows weighting back to the city.

**What 40 tracts can and cannot show.** At roughly 1.3 owned church buildings per tract plus an unknown number of renting
congregations, the audit will find perhaps 80 to 150 places. That is enough to measure city-wide recall to within about
±8 to 10 percentage points; it is **not** enough for separate figures by borough. A borough figure needs about 40 tracts
in that borough.

**Field method** (one person, about 60 to 90 minutes per tract; 40 tracts is about 7 to 9 working days)
1. Before the visit, do not look at our lists for the tract (to avoid walking only to known churches).
2. Walk both sides of every street segment inside the tract boundary, once, in daylight. Sunday morning is best for
   storefront and rented halls; a weekday visit must be repeated on a Sunday for any tract with shuttered storefronts.
3. Record every place that shows evidence of Christian worship: a sign, a notice of service times, a banner on a school
   or hall, a cross with a name. Record also places that look like a former church.
4. For each place fill one row of the form below. Photograph the **sign only**, from the public pavement. No people.
5. After the walk, compare with the lists and mark each list's hit or miss.

**Form (one row per place)**
| Field | Notes |
|---|---|
| tract, date, time, weekday | |
| address as read on the building | |
| name on the sign, exactly as written | keep the original language and script |
| languages on the sign | |
| service times on the sign | |
| building type | purpose-built church / storefront / house / school or hall / upper floor / other |
| shares the building with | names of other congregations on the same door |
| state | open and in use / signs present but shut / looks closed or converted / under construction |
| denomination stated on the sign | only if written |
| photo file name | sign only |
| afterwards: found in tax roll / OpenStreetMap / IRS / Buildings / directory | yes or no for each |

**Rules for the field worker**
- Public pavement only. Do not enter, do not question worshippers, do not photograph people or car plates.
- Do not record anything about who attends (numbers, ethnicity, immigration status).
- A place inside a private home with no sign is **not** recorded, even if known from elsewhere.
- If asked, say what the project is and give the correction address; leave if asked to.

**Pass mark** (from the work instruction): list recall of 90% or more before the page stops being a "preview".

**Not done.** No tract has been walked. Nobody in New York has been recruited. A remote substitute (dated street-level
imagery) was considered and rejected for the open data: image-service terms do not allow facts to be extracted into a
published dataset, and images can be years old.
