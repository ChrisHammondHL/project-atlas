-- Project Atlas — Henri Lloyd UK Distribution Intelligence Platform
-- Knowledge Graph Schema v1.0
-- Architecture: Entities + typed Relationships

PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

-- ============================================================
-- ENTITY: Organisation
-- ============================================================
CREATE TABLE IF NOT EXISTS organisations (
    id                      TEXT PRIMARY KEY,               -- atlas_ORG_XXXXXX
    name                    TEXT NOT NULL,
    trading_name            TEXT,
    parent_company          TEXT,
    parent_org_id           TEXT REFERENCES organisations(id),

    -- Classification
    outlet_type             TEXT NOT NULL,                  -- MARINE_CHANDLER | MARINA | YACHT_CLUB | DEPT_STORE | PREMIUM_FASHION | OUTDOOR | BOAT_DEALER | BOAT_BUILDER | BOAT_BROKER | CHARTER | SAILING_SCHOOL | ONLINE | EVENT | HOSPITALITY | CORPORATE | OTHER
    subcategory             TEXT,
    ownership               TEXT,                           -- INDEPENDENT | CHAIN | FRANCHISE | COOPERATIVE
    chain_count             INTEGER,                        -- number of UK outlets if chain

    -- Status
    status                  TEXT DEFAULT 'ACTIVE',          -- ACTIVE | CLOSED | SEASONAL | UNVERIFIED
    data_quality            TEXT DEFAULT 'RAW',             -- RAW | ENRICHED | VERIFIED | REJECTED
    confidence              REAL DEFAULT 0.5,               -- 0.0–1.0

    -- Meta
    year_founded            INTEGER,
    companies_house         TEXT,
    vat_number              TEXT,

    created_at              TEXT DEFAULT (datetime('now')),
    updated_at              TEXT DEFAULT (datetime('now')),
    source_primary          TEXT,
    source_notes            TEXT
);

-- ============================================================
-- ENTITY: Location
-- ============================================================
CREATE TABLE IF NOT EXISTS locations (
    id                      TEXT PRIMARY KEY,               -- atlas_LOC_XXXXXX
    org_id                  TEXT NOT NULL REFERENCES organisations(id),

    -- Address
    address_line1           TEXT,
    address_line2           TEXT,
    town                    TEXT,
    county                  TEXT,
    country                 TEXT DEFAULT 'England',
    postcode                TEXT,
    latitude                REAL,
    longitude               REAL,

    -- Context
    location_type           TEXT,                           -- WATERFRONT | MARINA | HIGH_STREET | SHOPPING_CENTRE | RETAIL_PARK | INDUSTRIAL | ONLINE_ONLY
    is_seasonal             INTEGER DEFAULT 0,
    season_months           TEXT,                           -- e.g. "Apr-Oct"
    floor_space_sqft        INTEGER,

    -- Proximity (populated by enrichment)
    nearest_marina          TEXT,
    nearest_marina_km       REAL,
    nearest_yacht_club      TEXT,
    nearest_yacht_club_km   REAL,
    distance_to_coast_km    REAL,
    nearest_affluent_pc     TEXT,
    nearest_affluent_pc_km  REAL,

    is_primary              INTEGER DEFAULT 1,
    created_at              TEXT DEFAULT (datetime('now')),
    source                  TEXT
);

-- ============================================================
-- ENTITY: Digital Presence
-- ============================================================
CREATE TABLE IF NOT EXISTS digital (
    id                      TEXT PRIMARY KEY,               -- atlas_DIG_XXXXXX
    org_id                  TEXT NOT NULL REFERENCES organisations(id) UNIQUE,

    website                 TEXT,
    domain                  TEXT,
    has_ecommerce           INTEGER DEFAULT 0,
    has_click_collect       INTEGER DEFAULT 0,
    has_marketplace         TEXT,                           -- AMAZON | EBAY | NOTONHIGHSTREET | etc
    ships_international     INTEGER DEFAULT 0,

    -- SEO (from enrichment)
    monthly_traffic_est     INTEGER,
    domain_authority        INTEGER,
    organic_keywords_est    INTEGER,
    traffic_source          TEXT,                           -- enrichment source

    -- Social
    instagram_handle        TEXT,
    instagram_followers     INTEGER,
    facebook_url            TEXT,
    facebook_followers      INTEGER,
    youtube_url             TEXT,
    tiktok_handle           TEXT,
    linkedin_url            TEXT,
    linkedin_followers      INTEGER,
    pinterest_url           TEXT,

    -- Aggregate
    social_score            REAL,                           -- 0–100 composite

    created_at              TEXT DEFAULT (datetime('now')),
    updated_at              TEXT DEFAULT (datetime('now')),
    source                  TEXT
);

-- ============================================================
-- ENTITY: Commercial Profile
-- ============================================================
CREATE TABLE IF NOT EXISTS commercial (
    id                      TEXT PRIMARY KEY,
    org_id                  TEXT NOT NULL REFERENCES organisations(id) UNIQUE,

    -- Size estimates
    turnover_est_gbp        INTEGER,
    employees_est           INTEGER,
    turnover_confidence     TEXT DEFAULT 'LOW',             -- LOW | MEDIUM | HIGH

    -- Positioning
    positioning             TEXT,                           -- LUXURY | PREMIUM | MID | VALUE
    avg_selling_price_est   INTEGER,
    positioning_confidence  TEXT DEFAULT 'LOW',

    -- Category presence (JSON array of categories)
    product_categories      TEXT,

    -- Assortment estimates
    product_count_est       INTEGER,
    brand_count_est         INTEGER,
    has_private_label       INTEGER DEFAULT 0,

    created_at              TEXT DEFAULT (datetime('now')),
    source                  TEXT
);

-- ============================================================
-- ENTITY: Brand Stocking (many brands per org)
-- ============================================================
CREATE TABLE IF NOT EXISTS brand_stocking (
    id                      TEXT PRIMARY KEY,
    org_id                  TEXT NOT NULL REFERENCES organisations(id),
    brand                   TEXT NOT NULL,                  -- canonical brand name

    stocked                 INTEGER DEFAULT 1,
    sku_count_est           INTEGER,
    is_featured             INTEGER DEFAULT 0,
    is_discounted           INTEGER DEFAULT 0,
    has_premium_placement   INTEGER DEFAULT 0,
    verified                INTEGER DEFAULT 0,
    confidence              TEXT DEFAULT 'LOW',

    source                  TEXT,
    created_at              TEXT DEFAULT (datetime('now')),

    UNIQUE(org_id, brand)
);

-- ============================================================
-- ENTITY: Contacts
-- ============================================================
CREATE TABLE IF NOT EXISTS contacts (
    id                      TEXT PRIMARY KEY,
    org_id                  TEXT NOT NULL REFERENCES organisations(id),

    role                    TEXT,                           -- MD | OWNER | BUYER | CATEGORY_MGR | MANAGER | OTHER
    first_name              TEXT,
    last_name               TEXT,
    email                   TEXT,
    phone                   TEXT,
    linkedin_url            TEXT,
    verified                INTEGER DEFAULT 0,

    created_at              TEXT DEFAULT (datetime('now')),
    source                  TEXT
);

-- ============================================================
-- ENTITY: Opportunity Assessment
-- ============================================================
CREATE TABLE IF NOT EXISTS opportunities (
    id                      TEXT PRIMARY KEY,
    org_id                  TEXT NOT NULL REFERENCES organisations(id) UNIQUE,

    -- Opportunity types (can be multiple, stored as JSON array)
    opportunity_types       TEXT,                           -- ["WHOLESALE","RACK","CONCESSION","POP_UP","UNIFORM","CORPORATE","EVENT","CLUB_SHOP","DROP_SHIP","AFFILIATE"]

    -- Henri Lloyd range fit scores (0–10 each)
    fit_technical           INTEGER,
    fit_lifestyle           INTEGER,
    fit_originals           INTEGER,
    fit_archive             INTEGER,
    fit_corporate           INTEGER,
    fit_teamwear            INTEGER,
    fit_accessories         INTEGER,
    fit_footwear            INTEGER,

    -- Scoring inputs (0–10 each)
    score_commercial_size   INTEGER,
    score_premium_pos       INTEGER,
    score_digital_maturity  INTEGER,
    score_brand_overlap     INTEGER,
    score_location          INTEGER,
    score_marine_relevance  INTEGER,
    score_lifestyle_rel     INTEGER,
    score_traffic           INTEGER,
    score_assortment        INTEGER,
    score_likelihood        INTEGER,
    score_strategic_imp     INTEGER,
    score_ease_acquisition  INTEGER,

    -- Weighted composite
    opportunity_score       REAL,                           -- 0–100
    score_tier              TEXT,                           -- TIER_1 | TIER_2 | TIER_3 | TIER_4

    -- Context
    existing_relationship   INTEGER DEFAULT 0,
    priority_notes          TEXT,
    recommended_approach    TEXT,

    calculated_at           TEXT,
    created_at              TEXT DEFAULT (datetime('now')),
    updated_at              TEXT DEFAULT (datetime('now'))
);

-- ============================================================
-- ENTITY: Sources / Evidence
-- ============================================================
CREATE TABLE IF NOT EXISTS sources (
    id                      TEXT PRIMARY KEY,
    org_id                  TEXT REFERENCES organisations(id),
    field_name              TEXT,
    source_type             TEXT,                           -- WEB_SEARCH | WEBSITE_VISIT | GOOGLE_MAPS | ASSOCIATION_DIRECTORY | MANUAL | INFERENCE
    source_url              TEXT,
    source_name             TEXT,
    value_captured          TEXT,
    captured_at             TEXT DEFAULT (datetime('now')),
    confidence              TEXT DEFAULT 'MEDIUM'
);

-- ============================================================
-- RELATIONSHIP: Typed edges between entities
-- ============================================================
CREATE TABLE IF NOT EXISTS relationships (
    id                      TEXT PRIMARY KEY,
    from_entity_type        TEXT NOT NULL,                  -- org | location | brand | event | person
    from_entity_id          TEXT NOT NULL,
    relationship_type       TEXT NOT NULL,                  -- LOCATED_AT | ADJACENT_TO | STOCKS | OWNED_BY | SUPPLIES | COMPETES_WITH | HOSTS | EXHIBITS_AT | NEAR_MARINA | NEAR_YACHT_CLUB | PART_OF_CHAIN | RACK_CANDIDATE | ORIGINALS_FIT
    to_entity_type          TEXT NOT NULL,
    to_entity_id            TEXT NOT NULL,
    metadata                TEXT,                           -- JSON
    confidence              TEXT DEFAULT 'MEDIUM',
    source                  TEXT,
    created_at              TEXT DEFAULT (datetime('now'))
);

-- ============================================================
-- LOOKUP: Canonical brand list
-- ============================================================
CREATE TABLE IF NOT EXISTS brands (
    id                      TEXT PRIMARY KEY,
    name                    TEXT NOT NULL UNIQUE,
    category                TEXT,                           -- MARINE | OUTDOOR | LIFESTYLE | PREMIUM_FASHION | ACCESSORIES
    is_direct_competitor    INTEGER DEFAULT 0,
    is_complementary        INTEGER DEFAULT 0,
    price_tier              TEXT                            -- LUXURY | PREMIUM | MID | VALUE
);

-- ============================================================
-- LOOKUP: UK Regions
-- ============================================================
CREATE TABLE IF NOT EXISTS regions (
    id                      TEXT PRIMARY KEY,
    name                    TEXT NOT NULL,
    country                 TEXT DEFAULT 'England',
    parent_region           TEXT,
    is_coastal              INTEGER DEFAULT 0,
    sailing_significance    TEXT                            -- HIGH | MEDIUM | LOW | NONE
);

-- ============================================================
-- INDEXES
-- ============================================================
CREATE INDEX IF NOT EXISTS idx_org_type        ON organisations(outlet_type);
CREATE INDEX IF NOT EXISTS idx_org_status      ON organisations(status);
CREATE INDEX IF NOT EXISTS idx_loc_org         ON locations(org_id);
CREATE INDEX IF NOT EXISTS idx_loc_county      ON locations(county);
CREATE INDEX IF NOT EXISTS idx_loc_postcode    ON locations(postcode);
CREATE INDEX IF NOT EXISTS idx_digital_org     ON digital(org_id);
CREATE INDEX IF NOT EXISTS idx_comm_org        ON commercial(org_id);
CREATE INDEX IF NOT EXISTS idx_brand_org       ON brand_stocking(org_id);
CREATE INDEX IF NOT EXISTS idx_brand_name      ON brand_stocking(brand);
CREATE INDEX IF NOT EXISTS idx_opp_score       ON opportunities(opportunity_score DESC);
CREATE INDEX IF NOT EXISTS idx_opp_tier        ON opportunities(score_tier);
CREATE INDEX IF NOT EXISTS idx_rel_from        ON relationships(from_entity_id);
CREATE INDEX IF NOT EXISTS idx_rel_to          ON relationships(to_entity_id);
CREATE INDEX IF NOT EXISTS idx_rel_type        ON relationships(relationship_type);
CREATE INDEX IF NOT EXISTS idx_source_org      ON sources(org_id);

-- ============================================================
-- VIEWS
-- ============================================================

CREATE VIEW IF NOT EXISTS v_full_opportunity AS
SELECT
    o.id,
    o.name,
    o.outlet_type,
    o.subcategory,
    o.ownership,
    o.data_quality,
    o.confidence AS org_confidence,
    l.town,
    l.county,
    l.country,
    l.postcode,
    l.location_type,
    l.distance_to_coast_km,
    d.website,
    d.has_ecommerce,
    d.monthly_traffic_est,
    d.domain_authority,
    d.instagram_followers,
    c.positioning,
    c.turnover_est_gbp,
    c.employees_est,
    op.opportunity_score,
    op.score_tier,
    op.opportunity_types,
    op.fit_technical,
    op.fit_lifestyle,
    op.fit_originals,
    op.fit_corporate,
    op.recommended_approach
FROM organisations o
LEFT JOIN locations l       ON l.org_id = o.id AND l.is_primary = 1
LEFT JOIN digital d         ON d.org_id = o.id
LEFT JOIN commercial c      ON c.org_id = o.id
LEFT JOIN opportunities op  ON op.org_id = o.id
WHERE o.status != 'REJECTED'
ORDER BY op.opportunity_score DESC NULLS LAST;

CREATE VIEW IF NOT EXISTS v_top_100 AS
SELECT * FROM v_full_opportunity LIMIT 100;

CREATE VIEW IF NOT EXISTS v_marine_rack AS
SELECT * FROM v_full_opportunity
WHERE outlet_type IN ('MARINE_CHANDLER','MARINA','BOAT_DEALER','BOAT_BROKER','SAILING_SCHOOL')
ORDER BY opportunity_score DESC NULLS LAST;

CREATE VIEW IF NOT EXISTS v_originals_retail AS
SELECT * FROM v_full_opportunity
WHERE fit_originals >= 7
ORDER BY opportunity_score DESC NULLS LAST;

CREATE VIEW IF NOT EXISTS v_dept_stores AS
SELECT * FROM v_full_opportunity
WHERE outlet_type = 'DEPT_STORE'
ORDER BY opportunity_score DESC NULLS LAST;

CREATE VIEW IF NOT EXISTS v_marina_ecosystem AS
SELECT * FROM v_full_opportunity
WHERE outlet_type = 'MARINA' OR location_type = 'MARINA'
ORDER BY opportunity_score DESC NULLS LAST;

CREATE VIEW IF NOT EXISTS v_brand_overlap AS
SELECT
    o.id,
    o.name,
    o.outlet_type,
    l.town,
    l.county,
    op.opportunity_score,
    GROUP_CONCAT(bs.brand, ', ') AS competing_brands_stocked,
    COUNT(bs.id) AS brand_count
FROM organisations o
JOIN brand_stocking bs ON bs.org_id = o.id
LEFT JOIN locations l  ON l.org_id = o.id AND l.is_primary = 1
LEFT JOIN opportunities op ON op.org_id = o.id
WHERE bs.brand IN ('Musto','Gill','Helly Hansen','Zhik','Rooster','Magic Marine','Dubarry','Barbour','Patagonia','Arc teryx')
GROUP BY o.id
ORDER BY brand_count DESC, op.opportunity_score DESC;
