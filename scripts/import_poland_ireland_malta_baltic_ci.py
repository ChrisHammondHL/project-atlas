"""Import Poland, Ireland, Malta, Baltic states and Channel Islands prospects. Web research Jul 2026."""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # ── POLAND ──────────────────────────────────────────────────────────────
    ('Centrum Jachtingu', 'MARINE_CHANDLER', 'PL', 'Poland', 'Warsaw', 52.243, 21.025, 85, 'TIER_1',
     "Warsaw flagship + Mazury Lakes (Mikołajki) store. Confirmed Henri Lloyd stockist per own website. Highest-priority Poland retail prospect. centrumjachtingu.pl"),
    ('SailService / Sklep Wind', 'MARINE_CHANDLER', 'PL', 'Poland', 'Gdańsk', 54.352, 18.646, 82, 'TIER_1',
     "Exclusive distributor for leading yacht clothing brands in Gdańsk — Baltic sailing hub. Part of Żaglownia Sail Service trade business. sklepwind.pl"),
    ('Aura Marine', 'MARINE_CHANDLER', 'PL', 'Poland', 'Szczecin', 53.428, 14.552, 80, 'TIER_1',
     "One of Poland's most important yachting product distributors (est. 1997) — supplies most Polish sailing shops. Single account = national wholesale reach. auramarine.pl"),
    ('SailStore.pl', 'MARINE_CHANDLER', 'PL', 'Poland', 'Szczecin', 53.428, 14.552, 72, 'TIER_2',
     "Professional sailing specialist on Szczecin's sailing street; premium positioning. sailstore.pl"),
    ('Sailovnia', 'MARINE_CHANDLER', 'PL', 'Poland', 'Poland', 52.069, 19.480, 70, 'TIER_2',
     "Regatta sailing clothing specialist serving athletes, coaches and serious sailors. Premium brand-aligned positioning. sailovnia.pl"),
    ('Jachting.pl', 'MARINE_CHANDLER', 'PL', 'Poland', 'Poland', 52.069, 19.480, 65, 'TIER_2',
     "Professional sailing and motorboat equipment online shop with national delivery reach. jachting.pl"),
    ('Sklep Żeglarz', 'MARINE_CHANDLER', 'PL', 'Poland', 'Warsaw', 52.237, 21.017, 65, 'TIER_2',
     "Described as the best sailing shop in Warsaw — covers the large urban and inland sailing market. sklep-zeglarz.com.pl"),
    ('Maristo.pl', 'MARINE_CHANDLER', 'PL', 'Poland', 'Szczecin', 53.430, 14.555, 62, 'TIER_3',
     "Complementary Szczecin sailing shop; proximity to Germany makes it premium brand-receptive. maristo.pl"),
    ('Sklep Żeglarski Falski', 'MARINE_CHANDLER', 'PL', 'Poland', 'Giżycko', 54.037, 21.769, 65, 'TIER_2',
     "Key retail in Giżycko, main town on the Mazury circuit. High summer footfall from race and leisure sailors — prime impulse-buy for sailing clothing."),
    ('Mazuria Marine', 'MARINE_CHANDLER', 'PL', 'Poland', 'Mazury', 53.800, 21.500, 60, 'TIER_3',
     "Wholesale and retail serving the Mazury Lakes — heartland of Polish recreational sailing."),

    # ── IRELAND ─────────────────────────────────────────────────────────────
    ('Viking Marine', 'MARINE_CHANDLER', 'IE', 'Ireland', 'Dún Laoghaire', 53.294, -6.136, 85, 'TIER_1',
     "Ireland's leading Dún Laoghaire chandlery (3,000 sq ft). Confirmed Henri Lloyd stockist. Formalise relationship. vikingmarine.ie"),
    ('Union Chandlery', 'MARINE_CHANDLER', 'IE', 'Ireland', 'Cork', 51.898, -8.470, 82, 'TIER_1',
     "Self-described Ireland's leading Marine and Yachting supplies store. Confirmed Henri Lloyd stockist alongside Helly Hansen, Gill, Typhoon. Formalise relationship. uchandlery.ie"),
    ('CH Marine', 'MARINE_CHANDLER', 'IE', 'Ireland', 'Skibbereen', 51.553, -9.268, 80, 'TIER_1',
     "Major Irish chandlery chain (Skibbereen + Cork). Stocks Musto, Zhik, Gill, Rooster — Henri Lloyd is a visible gap. chmarine.com"),
    ('Gael Force Marine', 'MARINE_CHANDLER', 'IE', 'Ireland', 'Ireland', 53.500, -8.000, 75, 'TIER_2',
     "Major chandlery and sailing clothing retailer with Irish reach. Explicit sailing clothing range. gaelforcemarine.co.uk"),
    ('Galway Maritime', 'MARINE_CHANDLER', 'IE', 'Ireland', 'Galway', 53.270, -9.055, 70, 'TIER_2',
     "Only dedicated marine chandlery for Galway Bay and west-coast sailing market. galwaymaritime.com"),
    ('Marine Suppliers Ireland', 'MARINE_CHANDLER', 'IE', 'Ireland', 'Ireland', 53.500, -8.000, 62, 'TIER_3',
     "National marine and hardware supplier with clothing lines. Additional distribution channel. marinesuppliers.ie"),
    ('Royal Cork Yacht Club', 'YACHT_CLUB', 'IE', 'Ireland', 'Crosshaven', 51.800, -8.290, 85, 'TIER_1',
     "World's oldest yacht club (est. 1720). Active online shop. Hosts Cork Week (major biennial regatta). Premium brand environment, high-net-worth membership. royalcork.com"),
    ('Howth Yacht Club', 'YACHT_CLUB', 'IE', 'Ireland', 'Howth', 53.391, -6.065, 78, 'TIER_1',
     "Premier Dublin sailing club; 250-berth marina. Active racing programme; affluent north Dublin membership. hyc.ie"),

    # ── MALTA ────────────────────────────────────────────────────────────────
    ('Gauci Borda & Co. Ltd', 'MARINE_CHANDLER', 'MT', 'Malta', 'Msida', 35.900, 14.492, 80, 'TIER_1',
     "Malta's longest-established chandlery (est. 1963, 3rd generation, 22 staff). Two seafront locations adjacent to Ta' Xbiex and Msida marinas. gauciborda.com"),
    ('RLR Yachting', 'MARINE_CHANDLER', 'MT', 'Malta', 'Gzira', 35.902, 14.497, 82, 'TIER_1',
     "Official Malta agents for Musto, Slam, Marinepool and Zhik. Only dedicated superyacht crew uniform space in Malta. Henri Lloyd offshore/crew-wear = direct portfolio complement. rlryachting.com"),
    ('Malta Charters', 'CHARTER', 'MT', 'Malta', 'Kalkara', 35.893, 14.528, 75, 'TIER_2',
     "Largest private sailing charter company in Malta (30 yachts + 4 catamarans, 15 FT staff). Skipper uniforms and charter-guest merchandise = consistent volume clothing opportunity. maltacharters.com"),
    ('Royal Malta Yacht Club', 'YACHT_CLUB', 'MT', 'Malta', 'Ta Xbiex', 35.900, 14.497, 82, 'TIER_1',
     "Only yacht club in Malta (est. 1835). High-net-worth membership. Club shop premium placement opportunity; historic prestige aligns with HL heritage positioning. rmyc.org"),

    # ── ESTONIA ──────────────────────────────────────────────────────────────
    ('Kalev Yacht Club', 'YACHT_CLUB', 'EE', 'Estonia', 'Tallinn', 59.466, 24.847, 80, 'TIER_1',
     "Largest yacht club in Estonia (770+ members); built for 1980 Moscow Olympics sailing. Manages Pirita Marina — on-site sailing equipment shops. kjk.ee"),

    # ── LATVIA ───────────────────────────────────────────────────────────────
    ('Regate', 'MARINE_CHANDLER', 'LV', 'Latvia', 'Riga', 56.942, 24.105, 80, 'TIER_1',
     "Official Harken and North Sails distributor for Latvia (est. 1993). Stocks North Sails apparel. Henri Lloyd = natural complementary premium brand alongside North Sails. regate.lv"),
    ('BoatShop.lv', 'MARINE_CHANDLER', 'LV', 'Latvia', 'Riga', 56.938, 24.128, 72, 'TIER_2',
     "Latvia's #1 boat shop by range (51,000+ products, EU delivery). Current gap in premium sailing clothing = HL opportunity. boatshop.lv"),
    ('City Yacht Club', 'YACHT_CLUB', 'LV', 'Latvia', 'Riga', 56.945, 24.040, 68, 'TIER_2',
     "200-berth marina on Ķīpsala island, Riga city centre. Latvia's capital sailing hub; club shop/pro-shop opportunity."),

    # ── LITHUANIA ────────────────────────────────────────────────────────────
    ('Smiltyne Yacht Club', 'YACHT_CLUB', 'LT', 'Lithuania', 'Klaipeda', 55.714, 21.120, 72, 'TIER_2',
     "Key yacht club and marina in Klaipeda, Lithuania's only port and primary sailing centre. Gateway to Baltic cruising. smiltynesjachtklubas.lt"),
    ('Valtine', 'MARINE_CHANDLER', 'LT', 'Lithuania', 'Vilnius', 54.687, 25.279, 65, 'TIER_2',
     "Lithuania's main online marine retailer (1,845 products). Premium sailing clothing is a current gap in their catalogue — HL fits perfectly. boatshop.lt"),

    # ── CHANNEL ISLANDS ──────────────────────────────────────────────────────
    ('Marine & General Guernsey', 'MARINE_CHANDLER', 'GG', 'Guernsey', 'St Sampson', 49.489, -2.523, 78, 'TIER_1',
     "Guernsey's most comprehensive chandlery (est. 1974, 50+ yrs, 8,000+ products). St Sampson's Marina — different location to existing Boatworks+. Volvo Penta + Yanmar service centre. mge.gg"),
    ('Mainbrayce', 'MARINE_CHANDLER', 'GG', 'Alderney', 'Alderney', 49.713, -2.196, 65, 'TIER_2',
     "Only marine chandlery and yacht broker on Alderney — the third main Channel Island with no Henri Lloyd coverage. Seasonal footfall from offshore passage-makers. mainbrayce.co.uk"),
    ('Quay.je', 'BOAT_DEALER', 'JE', 'Jersey', 'St Helier', 49.182, -2.107, 72, 'TIER_2',
     "Official Princess Yachts, Axopar and Nordstar dealer for all Channel Islands (Jersey + Guernsey teams). High-value boat buyer clientele = natural Henri Lloyd customers. quay.je"),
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
    for cc in ['PL', 'IE', 'MT', 'EE', 'LV', 'LT', 'GG', 'JE']:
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
