# Ethics and harm review (draft v0, 12 December 2026)

Status: **draft for the owner's decision. Nothing here has been reviewed by a lawyer or by a New York church body.**
It extends `phase1/scope_rules.md` section 7. Where the two differ, the stricter rule applies until the owner decides.

## 1. Who could be harmed, and how
| Group | Risk | How likely on current data |
|---|---|---|
| Congregations of recent immigrants, including people without legal status | A map that shows where they gather, in which language, could be used to target them | Real: language and neighbourhood fields exist; storefront candidates are being added |
| House churches and pastors who use a home address | A home address published as a "church" | Real: the IRS file gives mailing addresses, many of them homes; 211 religious-exempt houses are in the lot table |
| Small congregations in rented rooms | Landlord, zoning or building-code trouble if a use is exposed that the City has not approved | Possible: Buildings records are being matched to worship use |
| Any congregation | Wrong label (denomination, "closed", "left out as non-Trinitarian") that damages its name | Real: name-based labels are about 90% right, not 100% |
| Individuals | Names of clergy, trustees or deed parties | Controlled: names are withheld in all outputs |
| Communities | Area figures read as "this group has too many / too few churches" | Possible once the gap index exists |

## 2. Rules
**Never published**
1. Names of individuals, other than a minister's name the church itself publishes on its own page.
2. Home addresses. An address is treated as a home when the lot's building class is residential (A, B, and C0 to C3)
   and no religious exemption or sign evidence exists. Such a congregation is shown at the centre of its neighbourhood.
3. IRS mailing addresses. Only ZIP code and borough are kept from the IRS file.
4. Anything about members: numbers, ethnicity, nationality, immigration status, income.
5. Buildings-code or zoning status of a place of worship (permits, violations, missing certificates).
6. Photographs of people. Street-audit photographs of signs stay private and are deleted after coding.

**Published only with a stated source**
7. Language of worship: only where the church or its denomination advertises it.
8. Denomination and tradition: with its basis ("directory", "own website", "by name").
9. "Closed" or "merged": only from the denomination's own record or a recorded deed, never from an empty-looking building.

**Held back until evidence improves**
10. A congregation known from one unofficial list only (OpenStreetMap only, IRS only) is not shown as a point. It counts
    in area totals as "unconfirmed" until a second source or a visit confirms it.
11. Churches left out under the scope rules are not listed by name on the public page. The count is published; the
    list is in the repository for checking. (Scope rule 3 as written says the left-out list is published: **owner to
    decide** which applies.)

## 3. Removal and correction
- A correction address on every card and in the page footer. (12 December 2026: every card has a "Report a correction" link that opens a new issue in the project repository. This is public, so it is not suitable for a removal request; a private address is still needed.)
- Any congregation is removed or moved to neighbourhood-centre display on request within seven days, no reason asked.
- Requests are logged privately (date, what was changed), never published, and the removal survives data rebuilds
  through a suppression list kept outside the public repository.

## 4. Before the page stops being a "preview"
| Check | State |
|---|---|
| Rules 1 to 6 enforced in code, with a test that fails the build if a withheld field appears in the page | Partly, since 12 December 2026. `build/make_preview_v2.py` stops the build on: a row with neither an official directory nor two records (rule 10); a name the scope rules leave out; an e-mail address; a clergy title followed by a personal name; a point outside the city. Clergy names and e-mail addresses are stripped from saved directory files. Rule 2 is enforced for rows built from Buildings filings (residential classes are dropped); it is **not** checked for directory rows whose address is not a known religious lot, because the building class of those addresses has not been looked up |
| Suppression list mechanism | Built 12 December 2026: `build/make_congregations_v2.py` reads a private file named in `NYC_SUPPRESSION_FILE` (columns cong_id or name + zip, action remove / neighbourhood). No private file or private contact address exists yet: the owner must set these up. Rule 2 is now also applied to directory addresses (`phase2/README.md` step 9). |
| Review of this document by at least one New York pastor or church network from an immigrant community | Not done |
| Decision on rule 11 | Open |
| Decision on whether language of worship is shown at neighbourhood level only for congregations under 12 months old or without a building | Open |

## 5. What this review does not cover
United States and New York State law (defamation, data protection, charitable-solicitation rules) has not been
checked. The repository itself is public: files such as `phase3/osm_only_review_v0.csv` and `phase2/irs_bmf_v0.csv`
already name small congregations, drawn from sources that are themselves public. If the owner wants rule 10 to apply to
the repository as well as to the page, those files must move to a private store.

## 6. Release decision (12 December 2026)
The owner chose to publish with the record-based tier included, with the website check failing its threshold and with the pastor
review in section 4 not done. What is in force at release: rules 1 to 6 and 10 as enforced by the build; home-address withholding
for directory rows; corrections go to the private Church Maps form; the private suppression file is supported but does not exist yet.
