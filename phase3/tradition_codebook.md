# Tradition codebook (draft v0, 12 December 2026)

Status: **draft by one coder; not yet reviewed by the map's owner or by a second coder.**
Rules in code: `../build/tradition.py`. Applied by `../build/make_tradition_v0.py`.

## Why two fields
- `denom_group` is the **family**, kept as close as possible to the London map's list so the two cities can be compared.
- `tradition` is the **American research grouping** (after Steensland et al. 2000, "RELTRAD", and the U.S. Religion Census
  families), which London does not need but New York does: the same family (Baptist, Methodist, Presbyterian, Lutheran)
  sits in different traditions depending on the body.

## `tradition` values
| Value | What it holds | Examples of bodies |
|---|---|---|
| Catholic | Latin-rite parishes of the two dioceses | Archdiocese of New York, Diocese of Brooklyn |
| Catholic (Eastern rite) | Eastern churches in communion with Rome | Maronite, Ukrainian Catholic, Syro-Malabar |
| Eastern Orthodox | Chalcedonian Orthodox | Greek, OCA, Russian, Antiochian, Serbian, Romanian |
| Oriental Orthodox | Non-Chalcedonian Orthodox | Coptic, Armenian Apostolic, Ethiopian, Malankara |
| Mainline Protestant | Historic ecumenical Protestant bodies | Episcopal Church, PCUSA, ELCA, United Methodist, UCC, RCA, American Baptist, Disciples, Moravian |
| Evangelical Protestant | Conservative Protestant bodies that are not Pentecostal | Southern Baptist, PCA, Missouri Synod, Nazarene, Alliance, Adventist, Salvation Army, Churches of Christ, independent Bible churches |
| Pentecostal & Charismatic | Pentecostal bodies and independent churches with Pentecostal names | Assemblies of God, Church of God (Cleveland), Church of God of Prophecy, Hispanic concilios, West African Pentecostal bodies |
| Historically Black Protestant | Bodies founded as African American denominations | AME, AME Zion, CME, National Baptist conventions, Church of God in Christ, United Holy Church |
| African Initiated | Churches founded in Africa outside the mission bodies | Celestial Church of Christ, Cherubim and Seraphim, Christ Apostolic Church |
| Caribbean Spiritual Baptist | Spiritual (Shouter) Baptist churches | |
| Independent Catholic | Catholic bodies not in communion with Rome | Polish National Catholic |
| Cannot tell from name: *reason* | The name alone does not settle it | see below |

There is **no "Other" tradition**. A church that fits nowhere is recorded as "Cannot tell from name".

Departure from RELTRAD, stated so nobody is misled: RELTRAD has no Pentecostal class (it splits Pentecostals between
Evangelical and Black Protestant). Pentecostal is kept separate here because it is the largest family among New York's
immigrant and storefront churches, and because London's map keeps it separate.

## "Cannot tell" is a finding, not a failure
| Reason | Why the name is not enough |
|---|---|
| Baptist | National Baptist conventions are historically Black, American Baptist is mainline, Southern Baptist and independent Baptists are evangelical. Many New York churches are dually aligned. |
| Presbyterian | PCUSA is mainline; PCA, Orthodox Presbyterian and most Korean bodies are evangelical. |
| Lutheran | ELCA is mainline; Missouri Synod is evangelical. |
| Korean church | Most are Presbyterian or Methodist, but the name does not say. |
| Dedication only | "St Michael's Church" may be Catholic, Episcopal, Orthodox or Lutheran. |
| (no reason) | Name has no family word at all. |

These are resolved only by a **denominational directory** (which overrides the name) or the church's own statement.
A congregation must never be assigned to "Historically Black Protestant" from the neighbourhood it stands in, from a
photograph, or from the pastor's name. Tradition records the **body's history**, never the members' ethnicity.

## Evidence ranking (`basis`)
1. `directory`: listed by the body itself (Catholic 324, Episcopal 132, PCUSA 97 so far).
2. `self`: the church's own website states its body (not yet collected).
3. `name`: this codebook's rules. Weakest; shown on a card only as "by name".

## Rule order
First match wins. Bodies with unmistakable names come first (Church of God in Christ before "Church of God"; AME Zion
before AME before Methodist; Holiness-Pentecostal before Holiness). Each rule has an id (`B01`…`V01`, `Z98`, `Z99`)
written to every row, so a wrong result can be traced to its rule.

## Check on the rules (one coder)
`tradition_handcheck_sample.csv`: 100 Christian-named church lots drawn at random (seed 20261212), read against the
first version of the rules:

| Result | Rows |
|---|---|
| Given a tradition | 58 |
| … clearly wrong | 3 (a Tenrikyo mission, which is not Christian; a Malankara church filed as Eastern; a Moravian "United Brethren" filed as evangelical) |
| … doubtful | 3 (a Maronite church filed as Latin Catholic; two names used by bodies the scope rules leave out) |
| "Cannot tell" | 42 |
| … where the name did in fact say (abbreviation or misspelling) | 7 |

So about 52 of 58 assignments (90%) were right, and 7 of 42 "cannot tell" rows were recoverable. The six errors and seven
misses were then fixed in the rules; **the fixed rules have not been tested on a fresh sample**, so 90% is the only
measured figure. Tax-roll names are heavily abbreviated ("PROT EPIS CHUR", "BPTST"), which is the main cause of misses.

## Open questions for the owner
1. Keep Pentecostal as its own tradition (as drafted), or fold it into Evangelical / Black Protestant as RELTRAD does?
2. Adventists: London lists them with "Other"; here they are a family of their own under Evangelical Protestant.
3. "Church of God" with no other word is filed as Pentecostal (most New York examples are), but some are Holiness
   (Anderson) and a few are Sabbath-keeping bodies the scope rules leave out. Accept, or move to "Cannot tell"?
4. Words such as "Deliverance", "Tabernacle", "Praise", "Glory" are treated as Pentecostal. This is common practice in
   congregational studies but is a guess for any single church.
5. A second coder should classify the same 100-row sample independently, and agreement (Cohen's kappa) be reported.
