-- NYC church map: data model (Phase 1). PostgreSQL / SQLite compatible.
-- London held one row per registered charity. NYC separates the place from the people who meet there,
-- because several congregations often share one building and many congregations rent.

CREATE TABLE site (                      -- a physical place where worship happens
  site_id            TEXT PRIMARY KEY,   -- 'S' + zero-padded number, stable across releases
  bbl                TEXT,               -- borough-block-lot (tax lot), first linkage key
  bin                TEXT,               -- building identification number
  address            TEXT,               -- hidden in public files when site_type = 'home_or_office'
  zip                TEXT,
  lat                REAL, lon REAL,
  location_basis     TEXT,               -- London vocabulary, e.g. 'Church building (OpenStreetMap)'
  location_precision TEXT CHECK (location_precision IN ('building','address','zip','nta_centroid')),
  site_type          TEXT CHECK (site_type IN ('church_building','storefront','hired_venue','shared_other_faith_or_secular','home_or_office','not_confirmed')),
  confirmed_worship_place INTEGER,       -- 1 for every type except home_or_office and not_confirmed (London rule)
  bldg_class         TEXT,               -- PLUTO building class, e.g. M1
  bldg_year          INTEGER,            -- PLUTO year built: the building, never the congregation
  bldg_floor_area    INTEGER,            -- PLUTO, square feet
  assembly_capacity  INTEGER,            -- DOB Place of Assembly certificate, where one exists
  tax_exempt_religious INTEGER,          -- 1 if DOF lists a religious exemption on the lot
  owner_name         TEXT,               -- ACRIS / PLUTO owner (organisations only)
  landmark           TEXT,               -- LPC designation, if any
  status             TEXT CHECK (status IN ('active','closed','sold','demolished','converted','unknown')),
  status_year        INTEGER,
  nta2020 TEXT, cd TEXT, boro TEXT, tract2020 TEXT, block2020 TEXT
);

CREATE TABLE organisation (              -- legal or denominational body; replaces London 'scope'
  org_id             TEXT PRIMARY KEY,
  legal_name         TEXT,
  ein                TEXT,               -- IRS employer identification number, where listed
  irs_group_exemption TEXT,              -- links a local church to its denomination's group ruling
  irs_ruling_year    INTEGER,            -- not a founding year
  files_990          INTEGER,            -- 1 for the few churches that file voluntarily
  org_type           TEXT CHECK (org_type IN ('single_church','multi_site_church','parish','denominational_body'))
);

CREATE TABLE congregation (              -- a worshipping community: the unit that is counted
  cong_id            TEXT PRIMARY KEY,   -- 'C' + number
  org_id             TEXT REFERENCES organisation(org_id),
  name               TEXT NOT NULL,
  name_other         TEXT,               -- name in Spanish, Chinese, Korean, etc.
  denom_group        TEXT,               -- London group list, extended (see scope_rules.md)
  denomination       TEXT,
  network            TEXT,               -- London 'subt'
  denom_basis        TEXT,               -- directory | irs_group_exemption | website_quote | name_inferred
  heritage           TEXT,
  founded            INTEGER, founded_src TEXT,
  languages          TEXT,               -- semicolon list, per congregation
  services           TEXT, services_src TEXT,
  website            TEXT, phone TEXT, office_email TEXT,   -- role addresses only
  minister           TEXT,               -- only where the church publishes it
  attendance_reported INTEGER, attendance_year INTEGER, attendance_src TEXT,  -- published figures only; never estimated
  verification       TEXT CHECK (verification IN ('official_list','partly_verified','questionable')),
  verification_note  TEXT,
  uncertain_tags     TEXT,
  status             TEXT CHECK (status IN ('active','closed','merged','moved_out_of_city','unknown')),
  status_year        INTEGER
);

CREATE TABLE meets_at (                  -- many-to-many: who meets where
  cong_id            TEXT REFERENCES congregation(cong_id),
  site_id            TEXT REFERENCES site(site_id),
  role               TEXT CHECK (role IN ('owner','tenant','guest','unknown')),
  is_main_site       INTEGER,
  from_year INTEGER, to_year INTEGER,
  PRIMARY KEY (cong_id, site_id)
);

CREATE TABLE evidence (                  -- one row per source that mentions a site or congregation
  evidence_id        INTEGER PRIMARY KEY,
  cong_id TEXT, site_id TEXT,
  source             TEXT,               -- dof_exemption | pluto | dob_pa | acris | irs_bmf | osm | directory:<name> | website | street_audit | google_read_only
  source_record_id   TEXT,
  source_url         TEXT,
  retrieved          TEXT,               -- ISO date
  raw_name TEXT, raw_address TEXT,
  match_rule         TEXT,               -- bbl | name+150m | name+400m | manual
  redistributable    INTEGER             -- 0 = used for checking only; never copied into public files
);

CREATE TABLE source_file (               -- provenance of every download
  file_name TEXT PRIMARY KEY, url TEXT, retrieved TEXT, sha256 TEXT, licence TEXT, rows INTEGER
);
