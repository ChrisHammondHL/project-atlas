"""Import Australia, Canada, Japan, Hong Kong and Bermuda prospects. Web research Jul 2026."""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # ── AUSTRALIA ───────────────────────────────────────────────────────────
    ('Whitworths Marine & Leisure', 'MARINE_CHANDLER', 'AU', 'Australia', 'Sydney', -33.864, 151.163, 88, 'TIER_1',
     "Australia's largest marine accessories retailer; 16 stores + ecommerce; 60+ years; active sailing gear and clothing section. Primary channel for HL technical range. whitworths.com.au"),
    ('BCF Boating Camping Fishing', 'OUTDOOR', 'AU', 'Australia', 'Sydney', -33.868, 151.207, 72, 'TIER_2',
     "Australia's #1 boating store (160+ stores). Best suited to HL coastal lifestyle range; enormous volume reach. bcf.com.au"),
    ('Cruising Yacht Club of Australia', 'YACHT_CLUB', 'AU', 'Australia', 'Sydney', -33.871, 151.227, 90, 'TIER_1',
     "Organiser of the Rolex Sydney Hobart Yacht Race; 3,500+ members; Australia's most prestigious offshore club. Pro-sailor membership = exact HL offshore customer. cyca.com.au"),
    ('Middle Harbour Yacht Club', 'YACHT_CLUB', 'AU', 'Australia', 'Sydney', -33.801, 151.231, 78, 'TIER_1',
     "National leader in sail training; 900+ members; active race schedule. cyca.com.au"),
    ('Royal Sydney Yacht Squadron', 'YACHT_CLUB', 'AU', 'Australia', 'Sydney', -33.843, 151.215, 80, 'TIER_1',
     "Founded 1862; heritage private members club; affluent offshore racing membership. rsys.com.au"),
    ('Royal Melbourne Yacht Squadron', 'YACHT_CLUB', 'AU', 'Australia', 'Melbourne', -37.867, 144.983, 78, 'TIER_1',
     "Founded 1876; hosted 1956 Olympics sailing; major Port Phillip Bay racing hub; marina retail opportunity. rmys.com.au"),
    ('Royal Queensland Yacht Squadron', 'YACHT_CLUB', 'AU', 'Australia', 'Brisbane', -27.462, 153.170, 75, 'TIER_2',
     "Founded 1885; hosts national and international regattas on Moreton Bay; major Queensland offshore racing base. rqys.com.au"),
    ('Cruising Yacht Club of South Australia', 'YACHT_CLUB', 'AU', 'Australia', 'Adelaide', -34.906, 138.512, 72, 'TIER_2',
     "South Australia's premier sailing club; gateway to Southern Ocean offshore racing; well-heeled cruising membership. cycsa.com.au"),
    ("d'Albora Marinas", 'MARINA', 'AU', 'Australia', 'Sydney', -33.874, 151.226, 80, 'TIER_1',
     "Australia's largest premium marina network — 17 locations across NSW, VIC, QLD. Commercial retail tenancies; direct access to boat-owning demographic across three states. dalbora.com.au"),
    ('Anaconda', 'OUTDOOR', 'AU', 'Australia', 'Sydney', -33.868, 151.207, 72, 'TIER_2',
     "Major Australian outdoor chain (60+ stores) known to carry Helly Hansen. High-footfall stores near boating regions; coastal lifestyle and waterproof apparel category. anacondastores.com.au"),
    ('Macpac', 'OUTDOOR', 'AU', 'Australia', 'Sydney', -33.868, 151.207, 70, 'TIER_2',
     "New Zealand-heritage premium outdoor brand and retailer (AU + NZ); carries technical waterproof apparel; same affluent outdoor demographic as HL coastal lifestyle. macpac.com.au"),

    # ── CANADA ──────────────────────────────────────────────────────────────
    ('Steveston Marine & Hardware', 'MARINE_CHANDLER', 'CA', 'Canada', 'Vancouver', 49.124, -123.181, 82, 'TIER_1',
     "Canada's largest Canadian-owned marine chandler (est. 1941). Specialist sailing and boating gear; Pacific coast hub serving Vancouver Island and BC offshore sailors. stevestonmarine.com"),
    ('Fogh Marine', 'MARINE_CHANDLER', 'CA', 'Canada', 'Toronto', 43.638, -79.385, 82, 'TIER_1',
     "Canada's premier small-boat and sailing specialty store (est. 1982); sailing apparel, chandlery and boat showroom; Lake Ontario's go-to sailing retailer. foghmarine.com"),
    ('Royal Canadian Yacht Club', 'YACHT_CLUB', 'CA', 'Canada', 'Toronto', 43.628, -79.376, 85, 'TIER_1',
     "Toronto's oldest (1852) and most prestigious yacht club. Affluent membership with offshore racing and cruising divisions; on-site retail opportunity. rcyc.ca"),
    ('Royal Vancouver Yacht Club', 'YACHT_CLUB', 'CA', 'Canada', 'Vancouver', 49.285, -123.144, 82, 'TIER_1',
     "Founded 1903; Vancouver's most prestigious yacht club; ocean racing heritage; affluent West Coast membership ideal for HL offshore and lifestyle. royalvan.com"),
    ('Royal Nova Scotia Yacht Squadron', 'YACHT_CLUB', 'CA', 'Canada', 'Halifax', 44.619, -63.576, 80, 'TIER_1',
     "Oldest yacht club in the Americas; co-organiser of the Newport-Bermuda Race; Atlantic offshore racing hub. Strong demand for offshore technical gear. rnsys.com"),
    ('Bayview Yacht Club', 'YACHT_CLUB', 'CA', 'Canada', 'Toronto', 43.640, -79.382, 75, 'TIER_2',
     "Major Lake Ontario racing club with own branded gear store (bycgear.com); active race programme. byc.com"),
    ('Royal Victoria Yacht Club', 'YACHT_CLUB', 'CA', 'Canada', 'Victoria', 48.454, -123.290, 72, 'TIER_2',
     "Oldest yacht club in western Canada (1892); Cadboro Bay base; cruising and offshore racing; Vancouver Island gateway. rvyc.bc.ca"),
    ('MEC Mountain Equipment Company', 'OUTDOOR', 'CA', 'Canada', 'Toronto', 43.645, -79.404, 78, 'TIER_1',
     "Canada's leading premium outdoor retailer (12 stores); active watersports and sailing apparel category; strong coastal lifestyle customer base. mec.ca"),
    ('SAIL Outdoors', 'OUTDOOR', 'CA', 'Canada', 'Montreal', 45.508, -73.554, 75, 'TIER_2',
     "40+ year Canadian outdoor chain (12 stores, Quebec + Ontario); carries waterproof technical gear in Musto/HH tier. sail.ca"),

    # ── JAPAN ───────────────────────────────────────────────────────────────
    ('Riviera Enoshima Marine Shop 1964', 'MARINA', 'JP', 'Japan', 'Enoshima', 35.300, 139.484, 85, 'TIER_1',
     "Japan's premier Olympic sailing venue (1964 + 2020 Tokyo Games); on-site Marine Shop 1964 sells gear 'selected by first-class sailors'; natural home for HL offshore range. en.riviera.co.jp"),
    ('Riviera Zushi Marina', 'MARINA', 'JP', 'Japan', 'Zushi', 35.290, 139.571, 78, 'TIER_1',
     "Riviera Group's flagship resort marina near Tokyo; premium boat-owning clientele; lifestyle retail component; internationally oriented. en.riviera.co.jp"),
    ('Kansai Yacht Club', 'YACHT_CLUB', 'JP', 'Japan', 'Nishinomiya', 34.735, 135.340, 75, 'TIER_2',
     "Japan's major Kansai region sailing club (60+ year history); serves Osaka-Kobe market; gateway to western Japan sailing community. kyc.or.jp"),
    ('Japan Marine Solutions', 'MARINE_CHANDLER', 'JP', 'Japan', 'Tokyo', 35.710, 139.801, 72, 'TIER_2',
     "Tokyo-based marine supply and distribution company (25+ years in Japanese marine industry). Potential distribution partner for HL range into Japan's specialist marine retail network. jmsgroup.jp"),
    ('Enoshima Yacht Club Junior', 'YACHT_CLUB', 'JP', 'Japan', 'Enoshima', 35.302, 139.483, 70, 'TIER_2',
     "Competitive youth and Olympic-class sailing club at the national sailing venue (est. 1965). Strong gear procurement needs; connected to Japan's elite sailing circuit. enoshima-ycj.jp"),

    # ── HONG KONG ───────────────────────────────────────────────────────────
    ('Royal Hong Kong Yacht Club', 'YACHT_CLUB', 'HK', 'Hong Kong', 'Causeway Bay', 22.283, 114.195, 90, 'TIER_1',
     "HK's most prestigious yacht club. On-site Ship Shop is one of the most popular sailing stores in HK — stocks sailing apparel and club gear. Gateway to HK's elite sailing community. rhkyc.org.hk"),
    ('Hebe Haven Yacht Club', 'YACHT_CLUB', 'HK', 'Hong Kong', 'Sai Kung', 22.377, 114.270, 78, 'TIER_1',
     "Active cruising and racing club; club shop; strong expat membership in Sai Kung; eastern HK sailing hub. hhyc.org.hk"),
    ('Aberdeen Boat Club', 'YACHT_CLUB', 'HK', 'Hong Kong', 'Aberdeen', 22.247, 114.158, 72, 'TIER_2',
     "Long-established club on HK Island's south side; international expat base; on-site retail opportunity. abclubhk.com"),
    ('Storm Force Marine', 'MARINE_CHANDLER', 'HK', 'Hong Kong', 'Hong Kong', 22.310, 114.172, 80, 'TIER_1',
     "HK's largest distributor of high-quality marine products (est. 2005). Potential wholesale distribution partner for HL across HK and Greater China. stormforcemarine.com"),
    ('Piercey Marine', 'MARINE_CHANDLER', 'HK', 'Hong Kong', 'Hong Kong', 22.310, 114.172, 75, 'TIER_2',
     "30+ years supplying premium marine supplies to HK, China, and Far East Asia. Potential distribution hub for the China region. pierceymarine.com"),

    # ── BERMUDA ─────────────────────────────────────────────────────────────
    ('Royal Bermuda Yacht Club', 'YACHT_CLUB', 'BM', 'Bermuda', 'Hamilton', 32.294, -64.786, 90, 'TIER_1',
     "Founded 1844; one of the world's most distinguished maritime institutions; co-organiser Newport-Bermuda Race; hosted 2017 America's Cup (HL stocked in official AC store). On-site Dockshop chandlery. rbyc.bm"),
    ('PW Marine', 'MARINE_CHANDLER', 'BM', 'Bermuda', 'Hamilton', 32.294, -64.783, 82, 'TIER_1',
     "Bermuda's primary marine chandlery. Sole specialist chandlery on the island — captive market for visiting offshore fleets. Stocks marine clothing and foul weather gear. pwmarine.bm"),
    ('St Georges Dinghy and Sports Club', 'YACHT_CLUB', 'BM', 'Bermuda', 'St Georges', 32.378, -64.678, 68, 'TIER_2',
     "Founded 1946; waterfront club on St. George's Harbour; marina berths for visiting yachts; covers eastern end of the island. stgdsc.com"),
]


def main():
    db = sqlite3.connect(DB_PATH)
    inserted = skipped = 0

    for (name, outlet_type, cc, country, town, lat, lng,
         opp_score, tier_label, notes) in PROSPECTS:

        existing = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name) = LOWER(?)", (name,)
        ).fetchone()
        if existing:
            skipped += 1
            continue

        org_id = 'atlas_ORG_' + uuid.uuid4().hex[:6].upper()
        loc_id = 'atlas_LOC_' + uuid.uuid4().hex[:6].upper()
        opp_id = 'atlas_OPP_' + uuid.uuid4().hex[:6].upper()
        com_id = 'atlas_COM_' + uuid.uuid4().hex[:6].upper()

        db.execute(
            """INSERT INTO organisations
               (id, name, outlet_type, country_code, status, data_quality, source_primary, source_notes)
               VALUES (?, ?, ?, ?, 'ACTIVE', 'ENRICHED', 'Web Research Jul 2026', ?)""",
            (org_id, name, outlet_type, cc, notes)
        )
        db.execute(
            """INSERT INTO locations (id, org_id, town, country, latitude, longitude, country_code)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (loc_id, org_id, town, country, lat, lng, cc)
        )
        db.execute(
            """INSERT INTO opportunities
               (id, org_id, opportunity_score, score_tier,
                score_marine_relevance, score_premium_pos, score_strategic_imp,
                score_ease_acquisition, priority_notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (opp_id, org_id, opp_score, tier_label,
             8, 9 if tier_label == 'TIER_1' else 7,
             8 if tier_label == 'TIER_1' else 6, 7, notes[:200])
        )
        db.execute(
            "INSERT INTO commercial (id, org_id, positioning) VALUES (?, ?, ?)",
            (com_id, org_id, 'LUXURY' if tier_label == 'TIER_1' else 'PREMIUM')
        )
        inserted += 1

    db.commit()
    db.close()
    print(f"Done: {inserted} inserted, {skipped} skipped\n")

    db2 = sqlite3.connect(DB_PATH)
    print("TIER_1 prospects by country:")
    for cc in ['AU', 'CA', 'JP', 'HK', 'BM']:
        rows = db2.execute("""
            SELECT o.name, op.opportunity_score FROM organisations o
            JOIN opportunities op ON op.org_id = o.id
            WHERE o.country_code = ? AND op.score_tier = 'TIER_1'
              AND o.data_quality = 'ENRICHED'
            ORDER BY op.opportunity_score DESC
        """, (cc,)).fetchall()
        if rows:
            print(f"\n  {cc}:")
            for r in rows:
                print(f"    {r[0]} — {r[1]}")
    db2.close()


if __name__ == '__main__':
    main()
