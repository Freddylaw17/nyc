"""Builds phase1/portability_audit.csv: every London layer, ward measure, church field,
method and check, classed for New York City. Status: direct | substitute | unavailable.
conf: known = source and content known to exist; verify = must be confirmed on first download."""
import csv
R=[]
def a(kind,item,london,status,nyc,geo='',conf='known',note=''):
    R.append(dict(kind=kind,london_item=item,london_source=london,nyc_status=status,nyc_source=nyc,nyc_finest_geography=geo,confidence=conf,note=note))

# ---------- geography ----------
a('geography','Borough (33)','ONS','substitute','Community District (59) for ranked area pages; borough = county (5) for totals only','CD','known','Five boroughs are too few to rank. All county-level religion statistics stop at borough.')
a('geography','Ward (684, 2024 boundaries)','ONS','substitute','Neighborhood Tabulation Area, NTA 2020 (DCP)','NTA','known','262 NTAs, of which 197 are residential (confirmed on NYC Open Data, 11 Dec 2026); parks, airports and cemeteries must be excluded from ranks. NTAs are whole 2020 census tracts, so no apportioning is needed.')
a('geography','LSOA (population unit for 2SFCA and weighting)','ONS','direct','2020 Census block (P1 counts) or block group','block','known','Blocks are finer than LSOAs; use block population for the catchment step.')
a('geography','Output area (social-housing shading)','ONS','direct','Census block group / NYCHA development polygons','block group','known')
a('geography','Greater London boundary edge effect','noted as known gap','substitute','Add congregations within 1 km outside the city line (Nassau, Westchester) to the catchment step only','','known','London did not do this; NYC should, because Queens and the Bronx have long land borders.')

# ---------- ward measures ----------
C='Census 2021'
a('ward measure','idx  Church Presence Gap Index','composite of 4','substitute','Core index of 3 measured inputs (people per congregation nearby, SVI, growth); 4-input variant with modelled faith share offered as an option','NTA','known','See README decision D2. Report Spearman between the two.')
for k,l in [('nonchr','Not Christian %'),('none','No religion %'),('chr / chr11 / chr01','Christian share 2021, 2011, 2001'),('dchr / dnone / d0121 / d0111','Change in Christian and no-religion share'),('n01 / n11 / n21','Number of Christians')]:
    a('ward measure',k+'  '+l,C+' TS030 (and 2011, 2001)','unavailable','No census religion question in the US. Borough level: US Religion Census (RCMS) 2020 adherents, which are counts reported by religious bodies, not self-identification. Small area: model only (MRP on Cooperative Election Study religion items, pooled years) at PUMA level (55), with intervals','borough measured; PUMA modelled','verify','Adherents and identification are different concepts and must not be put on one scale. Trend: RCMS 2000/2010/2020 at borough level, with a warning that coverage of Black Protestant and non-denominational churches changed between rounds.')
for k,l in [('oth','Another religion %'),('mus','Muslim %'),('hin','Hindu %')]:
    a('ward measure',k+'  '+l+' (interfaith context)',C+' TS030','unavailable','Borough: RCMS 2020 (Muslim, Hindu, Buddhist, Jewish congregations and adherents). Jewish population by area: UJA-Federation Jewish Community Study of New York (published area figures)','borough','verify','Keep the London framing: context for friendship and dialogue, never a gap. Judaism must be shown in its own right in NYC.')
a('ward measure','wg  Non-Christians per church within a 15-minute walk (2SFCA)','computed','substitute','Residents (all) per confirmed congregation within 1 km, 2SFCA with Gaussian decay on 2020 block population','NTA','known','Demand side changes from non-Christians to all residents. Straight-line 1 km crosses the East River and Harlem River: restrict matches to the same land mass or use walking-network distance.')
a('ward measure','reach  Confirmed churches within 1 km of the average resident','computed','direct','Same computation on blocks','NTA','known','Same river rule.')
a('ward measure','npc  Non-Christians per church inside the ward (old measure)','computed','substitute','Residents per congregation inside the NTA, kept only as a comparison','NTA','known')
a('ward measure','chc / ch  Confirmed and all church points','computed','direct','Counts of congregations and of sites, shown separately','NTA','known','NYC needs both because several congregations often share one site.')
a('ward measure','lang  Language match','Census TS024 (borough only)','direct','ACS 5-year C16001 language spoken at home (tract; about 12 language groups); detailed languages B16001 at PUMA','tract / PUMA','known','Better resolution than London for Spanish, Chinese, Korean, Russian, Haitian Creole. Sample survey: carry margins of error.')
a('ward measure','imd  Deprivation (IMD 2025)','MHCLG','substitute','CDC/ATSDR Social Vulnerability Index 2022, overall percentile re-ranked within NYC, population-weighted tracts','tract','known','No official US deprivation index. Area Deprivation Index is not used: redistribution is restricted.')
a('ward measure','gr  Projected growth 2021 to 2036','GLA ward projections','substitute','No official small-area projection. Use DCP Housing Database: net units completed since April 2020 plus permitted pipeline, per 1,000 residents. Borough projections (DCP / Cornell PAD) shown as context','NTA','verify','Weaker than London and must be labelled a housing-led proxy. NYMTC zone forecasts to be assessed as an alternative.')
a('ward measure','pipek  New homes in approved schemes per 1,000','Planning London Datahub','direct','DCP Housing Database (all permitted residential projects, project level)','point','known','Covers every project size, not only 10+ homes.')
a('ward measure','abroad  Born outside the UK %',C+' TS015','direct','ACS B05002 foreign-born','tract','known')
a('ward measure','arr  Arrived 2011 or later %',C+' TS015','direct','ACS B05005 year of entry (2010 or later)','tract','known')
a('ward measure','stu  Schoolchildren and students %',C+' TS068','direct','ACS B14001 school enrolment','tract','known')
a('ward measure','noneng  Main language not English %',C+' TS029','direct','ACS C16001 (speaks a language other than English at home); also limited-English households','tract','known','Concept differs slightly: language at home, not main language.')
a('ward measure','child / old  Aged 0 to 14, aged 65+',C+' TS007A','direct','2020 Census DHC age tables','block group','known')
a('ward measure','black / asian / white  Ethnic group',C+' TS021','direct','2020 Census DHC: Hispanic, and non-Hispanic Black, Asian, White; DHC-A for detailed groups (Chinese, Korean, Indian, Bangladeshi, Filipino, Dominican, Puerto Rican, Haitian, West African)','tract','known','Hispanic origin is a separate question in the US and is the largest group for church planning in NYC; it must be added.')
for k,l in [('fpct / fadd / f25 / f41','Projected residents 2025 to 2041'),('fkid / fold','Change in children and in people 65+'),('med41','Median age 2041')]:
    a('ward measure',k+'  '+l,'GLA 2024-based projections','unavailable','Borough level only (DCP, Cornell Program on Applied Demographics)','borough','verify','Do not invent NTA projections.')
a('ward measure','med / mean  Median and mean age 2025','GLA','direct','ACS B01002 median age','tract','known')
a('ward measure','soc  Social rented %',C+' TS054','substitute','Share of homes in NYCHA developments (NYCHA development data) plus HPD-assisted affordable units','NTA','verify')
a('ward measure','cou  Rented from the council %',C+' TS054','substitute','NYCHA public housing units as % of homes','NTA','known')
a('ward measure','prv / own  Private rented, owned',C+' TS054','direct','ACS B25003 tenure','tract','known')
a('ward measure','hp  Median house price','HM Land Registry','direct','DOF Annualized / Rolling Sales; add ACS B25064 median gross rent','NTA','known','About two thirds of NYC households rent, so rent is the more useful measure; show both.')
a('ward measure','crime, cv, cb, cr, cd  Recorded crime per 1,000','Met Police ward data','direct','NYPD Complaint Data (point level, NYC Open Data): all, felony assault, burglary, robbery, dangerous drugs','point','known','One police force covers the whole city, so there is no City of London gap.')
a('ward measure','schools / cschools  Schools, Christian-character schools','DfE GIAS','substitute','NCES Private School Universe Survey (religious orientation field) and NYSED non-public school directory; public schools from NYC DOE','point','verify','There are no state-funded faith schools in the US, so every Christian school is private. The 574 state-funded London schools have no NYC equivalent.')
a('ward measure','rob, lisa, lo/hi rank ranges','computed','direct','Same methods (see methods rows)','NTA','known')


# ---------- remaining ward columns (identifiers, components, variants) ----------
a('ward measure','c, b, n, pop  Ward code, borough, name, residents','ONS, Census 2021','direct','NTA code and name, borough, CD; 2020 Census population','NTA','known')
a('ward measure','p21, p36, grb  Population 2021 and 2036, borough-fallback flag','GLA','unavailable','No NTA projection; see gr','borough','known')
a('ward measure','pipe, done  Homes in approved schemes, homes completed since 2021','Planning London Datahub','direct','DCP Housing Database: permitted units and units completed since April 2020','NTA','known')
a('ward measure','P1, P2, P3, P4, rk, idxall, oldrk  Index component percentiles and ranks','computed','direct','Same, for the three measured inputs (P1 only in the modelled variant)','NTA','known')
a('ward measure','P1n, P1o, wgn, wgo, P3n, P3o, P3ns, P3os, lo_n, hi_n, lo_ns, hi_ns, lo_o, hi_o, lo_os, hi_os  No-religion-only and other-religion-only variants','computed from TS030','unavailable','Depends on small-area religion; not produced','','known')
a('ward measure','P3b, P3bs, lo_b, hi_b, lo_bs, hi_bs  Default and size-weighted variants with rank ranges','computed','substitute','Default variant produced; size-weighted variant only as a floor-area sensitivity test','NTA','known')
a('ward measure','fcity  City of London shares one projection','GLA','unavailable','Not applicable','','known')
a('ward measure','hpn, hpf, hph  Number of sales, flats and houses medians','HM Land Registry','direct','DOF Rolling Sales by building class category (condo, co-op, one to three family)','NTA','known','Co-op sales are share transfers; DOF includes them.')
a('ward measure','crn, ct  Crime count and total','Met Police','direct','NYPD Complaint Data','NTA','known')

# ---------- map layers ----------
a('map layer','Homes more than 15 minutes walk from a confirmed church','computed','direct','Blocks with no confirmed congregation within 1 km','block','known')
a('map layer','Rail lines and 603 stations','TfL Unified API','direct','MTA subway and Staten Island Railway stations and lines (MTA open data / GTFS); LIRR and Metro-North stations inside the city; PATH','point','known','Bus is the main mode in much of the outer boroughs; consider Select Bus Service routes.')
a('map layer','Stations opened since 2021','TfL','direct','Grand Central Madison (2023); others to list from MTA','point','verify')
a('map layer','Future stations with status','TfL, HS2, councils','direct','Second Avenue Subway Phase 2 (106th, 116th, 125th St); Penn Station Access (Hunts Point, Parkchester/Van Nest, Morris Park, Co-op City); Interborough Express (planned)','point','verify','Status and dates must be read from MTA at the time of build.')
a('map layer','Social housing estates (output areas with 50%+ social rent)','Census 2021','direct','NYCHA development polygons (official list exists, unlike London)','polygon','known')
a('map layer','Estate regeneration schemes','Planning London Datahub','substitute','NYCHA PACT/RAD conversions and Public Housing Preservation Trust sites','polygon','verify')
a('map layer','Opportunity Areas','London Plan','substitute','DCP neighbourhood rezonings and plan areas adopted since 2015; City of Yes for Housing Opportunity changes','polygon','verify')
a('map layer','New homes being built or approved','Planning London Datahub','direct','DCP Housing Database','point','known')
a('map layer','Universities, colleges, seminaries (20)','institution websites','direct','IPEDS religious affiliation field; Association of Theological Schools member list; institution websites','point','verify','Closed institutions shown for reference as in London (candidates: The King\'s College, Alliance University).')
a('map layer','Schools with a Christian character (621)','DfE GIAS','substitute','NCES PSS / NYSED non-public directory','point','verify','Categories become Catholic, other Christian; no state-funded split.')
a('map layer','Satellite base map','Esri World Imagery','direct','Same service, loaded live','','known')
a('map layer','(new for NYC) Closed, sold or converted church buildings since 2000','not in London','substitute','PLUTO building class change over yearly versions, ACRIS deeds, Catholic parish merger decrees 2014-15, Landmarks Preservation Commission records','BBL','verify','Loss of buildings is a first-order planning signal in NYC.')

# ---------- church record fields ----------
F='Charity Commission register and accounts'
fin=['rank','rank_old','rank1000','spend','income','spend3','spend3_n','spend3_yrs','fy_end','on_time','inc_donations','inc_trading','inc_charitable','inc_investments','inc_other','exp_raising','exp_charitable','exp_other','exp_grants','reserves','investments','cash','funds_unrestricted','funds_restricted','funds_total','employees','volunteers','staff_over_60k','govt_funding','trustees','pb_total','pb_fy','acc_note','acc_by']
for f in fin:
    a('church field',f,F,'unavailable','US churches are exempt from Form 990 and need not apply for recognition. Only the few that file voluntarily have public figures (IRS Form 990 e-file data)','','known','No spending rank is possible. Size proxy in the schema: building floor area (PLUTO) and Place of Assembly capacity (DOB), both describing the building and not the congregation.')
a('church field','reg_date, cio, company_no, register_url',F,'substitute','IRS EO Business Master File (EIN, ruling date, group exemption number); NY religious corporation filings; ACRIS deed party names for the legal owner','','verify','Many NY religious corporations file with the county clerk and not the Department of State, so the state database is incomplete.')
a('church field','n, name, legal_name, name_zh','various','direct','name from directory or signage; legal_name from ACRIS / IRS; name_other for Spanish, Chinese, Korean names','','known')
a('church field','scope (single, multi-site, national body, no accounts)',F,'substitute','Replaced by the site / congregation model: a multi-site church is one organisation with several congregations','','known')
a('church field','denom_group, denomination, subt, subt_src, subt_note, denom_src, dg_basis','name, GRO list, governing document, website','direct','Same London group list, extended; evidence from denominational directory, IRS group exemption number, website quote','','known','Add groups: Hispanic Pentecostal councils, Black Baptist conventions, AME/AME Zion/CME, COGIC, Korean Presbyterian bodies, Reformed Church in America.')
a('church field','heritage','research','direct','Same field','','known')
a('church field','founded, founded_note, founded_src','research (12% filled)','direct','Denominational records, church website, LPC designation reports; building year from PLUTO kept in a separate field','','known','Never use incorporation or IRS ruling date as founding year (London tested the analogue and rejected it: 10% correct).')
a('church field','borough, postcode, lat, lon, address, worship_postcode, wc, wn, pc, ps, point_check, point_borough','postcodes.io, OSM','direct','NYC Geoclient / Geosupport gives BBL, BIN, coordinates, NTA, CD, tract from an address','BBL','known')
a('church field','location_basis, location_precision','computed','direct','Same vocabulary; ward_centroid becomes nta_centroid','','known')
a('church field','sites','research (3% filled)','substitute','Replaced by the site table','','known')
a('church field','website, website_old, phone, email, pastor, pastor_title, pastor_email','register, websites','direct','Directories and church websites, with the same privacy rules','','known')
a('church field','services, services_src, languages, lg','research','direct','Per congregation, not per site','','known','Language is central in NYC; aim for a much higher fill than London\'s 20%.')
a('church field','areas','Charity Commission','unavailable','No equivalent','','known')
a('church field','uncertain, uncertain_tags, remark, also, verified_swap','computed','direct','Same','','known')
a('church field','src, source_url, osm_url','pipeline','direct','Same, plus one row per source in the evidence table','','known')
a('church field','acny_url','A Church Near You','substitute','Episcopal Asset Map URL; diocesan parish-finder URL','','verify')
a('church field','vs, vn (verification status and note)','GRO, ACNY, dioceses, Google','substitute','Verified in an official list = denominational directory or City property-tax exemption record for the lot; partly verified = working website, DOB Place of Assembly record or Google listing; questionable as in London','','known','No GRO equivalent: New York registers marriage officiants, not places.')
a('church field','deanery, benefice','Church of England','substitute','Catholic deanery / vicariate; Episcopal convocation','','verify')
a('church field','attendance (attendance_reported.js)','trustees\' reports, 224 churches','substitute','Only figures a church or its denomination has published, with year and source (annual reports, denominational yearbooks, Hartford Institute megachurch list)','','verify','Keep the London rule: no estimates.')

# ---------- methods ----------
for m,n in [('2SFCA, 1 km, Gaussian decay (Luo and Wang 2003)','Add the same-land-mass rule for rivers.'),
            ('Percentile rank of each measure, weighted mean','Rank among residential NTAs only.'),
            ('1,000 Dirichlet weightings, 90% rank range (OECD/JRC 2008)','Unchanged.'),
            ('Robust areas: top 50 under five fixed weightings','Scale the cut-off to the number of residential NTAs (about top 15).'),
            ('Local and global Moran\'s I, Queen contiguity, 999 permutations','Staten Island, Rockaways, Roosevelt Island and City Island have few or no land neighbours: add bridge links or use k-nearest neighbours and report the choice.'),
            ('Bivariate tertile maps with Spearman','Unchanged.'),
            ('Size weight: sqrt(spend / 60,000) clipped 0.25 to 4','No spend. Offer equal weights only at launch; test floor-area weight as a sensitivity check.'),
            ('Record linkage: distinctive word + 150 m / 400 m','Use BBL as the first key, then the London name-and-distance rule.'),
            ('Nicene-Trinitarian inclusion test','Unchanged; see scope_rules.md.'),
            ('Unconfirmed-place sensitivity test (rank correlation 0.97)','Repeat; expected to matter more because of storefront churches.'),
            ('Privacy rules (home addresses to area centroid, no personal emails)','Unchanged, plus harm review for immigrant congregations.')]:
    a('method',m,'London method','direct' if 'No spend' not in n else 'substitute','Reuse London code',note=n)
a('method','(new for NYC) Margins of error','not needed: full census','substitute','ACS is a sample. Aggregate MOEs to NTA, publish them, blank cells with coefficient of variation above 30%','NTA','known','Largest statistical difference from London.')
a('method','(new for NYC) Capture-recapture estimate of missing congregations','not done in London','substitute','Log-linear multi-list model on four lists: tax exemption, directories, OSM, DOB','borough','known','Gives a published coverage estimate with interval.')

# ---------- repeatable checks ----------
for c,n in [('Christians by borough match ONS exactly','Replace: congregation counts per borough within tolerance of RCMS 2020; Catholic and Episcopal counts equal the diocesan directories.'),
            ('Ward populations add up to borough totals','NTA populations sum to 2020 Census borough totals and to 8,804,190 for the city.'),
            ('Hand sample of 30 moved points (83% right)','Stratified street audit of about 40 tracts for recall and precision.'),
            ('Language totals match ONS','ACS NTA sums match published borough totals.'),
            ('Housing pipeline total','Net units match DCP Housing Database published city total.'),
            ('Crime totals match Met ward file','NTA sums match NYPD published citywide totals.')]:
    a('check',c,'London repeatable checks','substitute' if 'Replace' in n else 'direct','',note=n)

with open('phase1/portability_audit.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(R[0])); w.writeheader(); w.writerows(R)
import collections
print(len(R), collections.Counter((r['kind'],r['nyc_status']) for r in R))
print(collections.Counter(r['nyc_status'] for r in R), collections.Counter(r['confidence'] for r in R))
