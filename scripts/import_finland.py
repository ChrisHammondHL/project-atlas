"""Import Finland prospects into Atlas. Web research July 2026."""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # CHANDLERIES / MARINE RETAIL
    ('Marinea', 'MARINE_CHANDLER', 'FI', 'Finland', 'Helsinki', 60.159, 24.941, 78, 'TIER_1',
     "Finland's oldest marine specialist est. 1991; serious sailor clientele; Helsinki waterfront. Key account for marine apparel."),
    ('Captain\'s Shop', 'MARINE_CHANDLER', 'FI', 'Finland', 'Helsinki', 60.165, 24.938, 75, 'TIER_2',
     "Quality chandlery operated by Vestek; two doors (Helsinki + Espoo); already stocks Gill — direct HL competitor signals apparel appetite."),
    ('Navy Blue Shop', 'MARINE_CHANDLER', 'FI', 'Finland', 'Helsinki', 60.167, 24.942, 78, 'TIER_1',
     "Premium nautical lifestyle boutique; stocks Sail Racing and similar brands — exactly HL's price point. Key lifestyle account in Helsinki."),
    ('Ocean Spirit', 'MARINE_CHANDLER', 'FI', 'Finland', 'Turku', 60.451, 22.267, 70, 'TIER_2',
     "Maritime clothing boutique on the Aura River; curated lifestyle positioning; Turku is Finland's sailing capital."),
    ('KEA-Marine', 'MARINE_CHANDLER', 'FI', 'Finland', 'Raisio', 60.486, 22.168, 62, 'TIER_3',
     "Potential wholesale/sub-distributor route into smaller Finnish chandleries; Turku area."),
    ('Oy Vestek Ab', 'MARINE_CHANDLER', 'FI', 'Finland', 'Helsinki', 60.165, 24.938, 72, 'TIER_2',
     "Wholesaler behind Captain's Shop; a trade deal here could seed multiple Finnish stockists. Trade/wholesale route."),

    # OUTDOOR RETAILERS
    ('Partioaitta', 'OUTDOOR', 'FI', 'Finland', 'Helsinki', 60.169, 24.938, 85, 'TIER_1',
     "Finland's leading outdoor specialist; 19 stores nationwide (Helsinki x2, Espoo, Turku, Tampere, Lahti, Jyväskylä, Oulu, Lapland). One buying conversation covers the country. HIGHEST LEVERAGE TARGET in Finland. partioaitta.fi"),
    ('Scandinavian Outdoor', 'OUTDOOR', 'FI', 'Finland', 'Helsinki', 60.168, 24.937, 75, 'TIER_2',
     "6 Finnish stores; premium outdoor specialist; better brand fit than mass sport chains. scandinavianoutdoor.fi"),
    ('Intersport Finland', 'OUTDOOR', 'FI', 'Finland', 'Helsinki', 60.170, 24.940, 70, 'TIER_2',
     "3 Helsinki locations plus national reach. Existing Intersport Sello relationship is a reference — use to open other doors. intersport.fi"),
    ('Stadium Finland', 'OUTDOOR', 'FI', 'Finland', 'Helsinki', 60.171, 24.941, 62, 'TIER_3',
     "Major Finnish sporting goods chain; lower price positioning than HL but high footfall; suitable for lifestyle range if brand equity is protected."),
    ('Halti', 'OUTDOOR', 'FI', 'Finland', 'Tampere', 61.498, 23.761, 65, 'TIER_2',
     "Finnish premium outdoor brand with own stores; crossover technical apparel audience. Brand-to-brand relationship potential. halti.fi"),

    # SAILING CLUBS — Helsinki
    ('Nyländska Jaktklubben (NJK)', 'YACHT_CLUB', 'FI', 'Finland', 'Helsinki', 60.155, 24.958, 88, 'TIER_1',
     "Finland's oldest and most prestigious yacht club; 2,800 members; founded 1861; hosts major offshore races; premier club contact in Helsinki. njk.fi"),
    ('Helsingfors Segelsklubb (HSS)', 'YACHT_CLUB', 'FI', 'Finland', 'Helsinki', 60.162, 24.960, 82, 'TIER_1',
     "1,000+ members; 130-year heritage; strong racing programme; Helsinki archipelago sailing hub. hss.fi"),
    ('Merenkävijät', 'YACHT_CLUB', 'FI', 'Finland', 'Helsinki', 60.157, 24.962, 72, 'TIER_2',
     "Active Helsinki cruising club; Finnish-speaking counterpart to NJK/HSS. Strong offshore and coastal racing. merenkavijat.fi"),
    ('Helsingfors Motorbåtssällskap (HMS)', 'YACHT_CLUB', 'FI', 'Finland', 'Helsinki', 60.155, 24.955, 62, 'TIER_3',
     "Helsinki motorboat club; crossover audience for HL lifestyle range among powerboat owners."),
    ('Espoon Meriseura', 'YACHT_CLUB', 'FI', 'Finland', 'Espoo', 60.205, 24.657, 65, 'TIER_2',
     "Active sailing club in Espoo (Helsinki suburb); affluent Espoo demographic — one of Finland's wealthiest municipalities."),
    ('Suomen Purjehdus ja Veneily (SPV)', 'YACHT_CLUB', 'FI', 'Finland', 'Helsinki', 60.169, 24.938, 72, 'TIER_2',
     "Finnish Sailing and Boating Federation — national governing body; 25,000+ members through affiliated clubs. Relationship here gives access to all Finnish clubs."),

    # SAILING CLUBS — Turku / Southwest Archipelago
    ('Turun Pursiseura (TPS)', 'YACHT_CLUB', 'FI', 'Finland', 'Turku', 60.451, 22.267, 80, 'TIER_1',
     "Largest and oldest sailing club in Turku; Finland's sailing capital; major regatta programme; offshore and coastal racing. pursiseura.fi"),
    ('Åbo Segelsällskap (ÅSS)', 'YACHT_CLUB', 'FI', 'Finland', 'Turku', 60.449, 22.265, 72, 'TIER_2',
     "Swedish-speaking Turku sailing club; long heritage; SW archipelago cruising and racing. ass.fi"),
    ('Hangö Segelklubb (HaSK)', 'YACHT_CLUB', 'FI', 'Finland', 'Hanko', 59.822, 22.968, 72, 'TIER_2',
     "Hanko — Finland's southernmost sailing town; Hanko Regatta is Finland's biggest open sea race event; strategic race town club."),
    ('Ekenäs Segelsällskap', 'YACHT_CLUB', 'FI', 'Finland', 'Tammisaari', 59.973, 23.437, 62, 'TIER_3',
     "Historic SW coast sailing club; Finnish archipelago cruising community."),

    # SAILING CLUBS — Tampere / Inland Lakes
    ('Näsijärven Purjehdusseura (NPS)', 'YACHT_CLUB', 'FI', 'Finland', 'Tampere', 61.511, 23.773, 75, 'TIER_2',
     "Finland's largest inland sailing club; 936 members; Näsijärvi lake north of Tampere; active racing and cruising. nps.fi"),
    ('Tampereen Purjehtijat', 'YACHT_CLUB', 'FI', 'Finland', 'Tampere', 61.499, 23.762, 65, 'TIER_2',
     "Second major Tampere sailing club; Pyhäjärvi lake; active fleet and regatta programme."),
    ('Jyväskylän Purjehdusseura', 'YACHT_CLUB', 'FI', 'Finland', 'Jyväskylä', 62.241, 25.748, 60, 'TIER_3',
     "Central Finland inland sailing; Lake Jyväsjärvi; serves the central lakes sailing community."),

    # SAILING CLUBS — Åland Islands
    ('Åländska Segelsällskapet (ÅSS Åland)', 'YACHT_CLUB', 'FI', 'Finland', 'Mariehamn', 60.097, 19.934, 78, 'TIER_1',
     "Premier sailing club in Åland Islands; marina shop already sells sailing clothes to transiting cruisers. Åland's duty-free status may offer commercial advantages. Key island gateway club."),
    ('Mariehamn Sailing Club', 'YACHT_CLUB', 'FI', 'Finland', 'Mariehamn', 60.097, 19.934, 68, 'TIER_2',
     "Åland Islands second club; Mariehamn is the main cruising waypoint for Baltic sailors on passage."),

    # MARINAS
    ('Vierasvenesatama Mariehamn (Åland Marina)', 'MARINA', 'FI', 'Finland', 'Mariehamn', 60.096, 19.934, 72, 'TIER_2',
     "Main visitor marina in Mariehamn, Åland; transit point for Baltic cruisers; marina shop actively sells sailing apparel. Duty-free status is a commercial advantage."),
    ('Forum Marinum Turku Marina', 'MARINA', 'FI', 'Finland', 'Turku', 60.449, 22.265, 65, 'TIER_2',
     "Turku's main waterfront marina adjacent to the maritime museum; high footfall from sailing tourists and race visitors."),
    ('Helsinki Guest Harbour (Katajanokka)', 'MARINA', 'FI', 'Finland', 'Helsinki', 60.167, 24.963, 68, 'TIER_2',
     "Central Helsinki visitor marina; transit sailors and international visiting boats; retail opportunity in high-footfall summer location."),

    # NAUTOR SWAN ECOSYSTEM (not duplicating existing customers)
    ('Nautor Swan Club Finland', 'YACHT_CLUB', 'FI', 'Finland', 'Pietarsaari', 63.673, 22.694, 80, 'TIER_1',
     "Nautor Swan is already an existing HL customer (built in Pietarsaari). Swan Club Finland = the owner community — premium HL buyers by definition. Club shop or recommended brand programme alongside existing Nautor relationship."),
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
    print(f"Done: {inserted} inserted, {skipped} skipped")

    db2 = sqlite3.connect(DB_PATH)
    print("\nFI TIER_1 prospects:")
    for r in db2.execute("""
        SELECT o.name, op.opportunity_score FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code = 'FI' AND op.score_tier = 'TIER_1'
          AND o.data_quality = 'ENRICHED'
        ORDER BY op.opportunity_score DESC
    """).fetchall():
        print(f"  {r[0]} — {r[1]}")
    db2.close()


if __name__ == '__main__':
    main()
