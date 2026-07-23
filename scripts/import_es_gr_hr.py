"""Import Spain, Greece and Croatia prospects. Web research Jul 2026.

KEY FLAGS (check before cold outreach):
- Mallorca Clothing Company: confirmed HL stockist — may be dormant account, verify in CRM first.
- Nautilus Yacht Equipment (GR, 9 stores): explicitly lists HL as exclusive rep — likely active.
  DISTINCT from existing customer "Nautilus Yachting" (charter company).
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # ── SPAIN ───────────────────────────────────────────────────────────────
    # Chandleries / Marine Retail
    ('Velas y Motores', 'MARINE_CHANDLER', 'ES', 'Spain', 'Barcelona', 41.380, 2.189, 80, 'TIER_1',
     "Spain's leading sailing chandlery chain — Barcelona + Palma + Valencia + Tarragona. Stocks Musto and Gill; HL is the visible premium gap in their clothing range. velasyMotores.com"),
    ('Mallorca Clothing Company', 'MARINE_CHANDLER', 'ES', 'Spain', 'Palma de Mallorca', 39.569, 2.652, 82, 'TIER_1',
     "CONFIRMED HENRI LLOYD STOCKIST — verify CRM for dormant account before cold approach. Superyacht crew uniform specialist; lists HL alongside Musto, Helly Hansen, Slam. Significant volume channel."),
    ('Nautic Palma', 'MARINE_CHANDLER', 'ES', 'Spain', 'Palma de Mallorca', 39.570, 2.653, 78, 'TIER_1',
     "Premier chandlery in Palma — largest sailing fleet concentration in the Mediterranean. Covers the global superyacht and racing circuit visiting Mallorca."),
    ('Base Náutica', 'MARINE_CHANDLER', 'ES', 'Spain', 'Barcelona', 41.378, 2.195, 72, 'TIER_2',
     "Barcelona sailing specialist adjacent to Port Olimpic; race crew and offshore sailor customer base. Barcelona is an AC heritage city with year-round racing."),
    ('Salinas Náutica', 'MARINE_CHANDLER', 'ES', 'Spain', 'Valencia', 39.453, -0.325, 70, 'TIER_2',
     "Key Valencia chandlery; city hosted AC33 and AC34; year-round sailing scene on the Spanish Levante. salinas-nautica.com"),
    ('Galería Náutica', 'MARINE_CHANDLER', 'ES', 'Spain', 'Vigo', 42.237, -8.723, 70, 'TIER_2',
     "Leading sailing retailer in Galicia; Vigo is Spain's Atlantic offshore racing hub; hosts Global Solo Challenge 2027-28 start."),

    # Sailing Clubs — Spain
    ('Real Club Náutico de Barcelona', 'YACHT_CLUB', 'ES', 'Spain', 'Barcelona', 41.376, 2.190, 85, 'TIER_1',
     "Spain's most prestigious sailing club; founded 1881; hosts Copa del Rey qualifying and offshore races; affluent Barcelona professional membership; club shop opportunity. rcnb.com"),
    ('Real Club Náutico de Palma', 'YACHT_CLUB', 'ES', 'Spain', 'Palma de Mallorca', 39.567, 2.647, 88, 'TIER_1',
     "Flagship sailing club of Mallorca; hosts Copa del Rey de Vela (Spain's biggest annual regatta, 800+ entries); central to the global Med racing circuit; exceptionally high-value membership. rcnp.es"),
    ('Real Club Náutico de Vigo', 'YACHT_CLUB', 'ES', 'Spain', 'Vigo', 42.239, -8.724, 80, 'TIER_1',
     "Atlantic offshore hub; hosting Global Solo Challenge 2027-28 start (26,000nm solo circumnavigation) — large concentration of offshore sailors in Vigo for race prep. rcnvigo.com"),
    ('Real Club de Regatas de Alicante', 'YACHT_CLUB', 'ES', 'Spain', 'Alicante', 38.343, -0.481, 78, 'TIER_1',
     "Alicante is the Volvo Ocean Race / The Ocean Race start city; club is central to the biggest offshore race ecosystem in southern Spain. rcra.es"),
    ('Club Nàutic Roses', 'YACHT_CLUB', 'ES', 'Spain', 'Roses', 42.267, 3.178, 65, 'TIER_2',
     "Costa Brava sailing hub; gateway to southern French and northern Spanish sailing community. cnroses.cat"),
    ('Club Náutico de San Sebastián', 'YACHT_CLUB', 'ES', 'Spain', 'San Sebastián', 43.320, -1.979, 72, 'TIER_2',
     "Basque Country premier sailing club; affluent Basque demographic; northern Spanish offshore racing gateway. cnss.es"),

    # Marinas — Spain
    ('Port Adriano', 'MARINA', 'ES', 'Spain', 'Mallorca', 39.508, 2.490, 88, 'TIER_1',
     "Philippe Starck-designed luxury marina (350 berths); 50+ boutiques and premium retail tenants; ultra-HNW superyacht clientele. HL lifestyle range ideal for concept store tenancy. portadriano.com"),
    ('Marina Ibiza', 'MARINA', 'ES', 'Spain', 'Ibiza', 38.908, 1.437, 78, 'TIER_1',
     "Premier superyacht marina in Ibiza; international luxury clientele; marina retail opportunity at the height of Med season. marinaibiza.com"),
    ('Port Olimpic Barcelona', 'MARINA', 'ES', 'Spain', 'Barcelona', 41.386, 2.197, 75, 'TIER_2',
     "40-berth superyacht quay + 740 regular berths; major Barcelona sailing and leisure hub; marina retail/pop-up opportunity. portolimpic.es"),

    # ── GREECE ──────────────────────────────────────────────────────────────
    # Chandleries / Marine Retail
    ('Nautilus Yacht Equipment', 'MARINE_CHANDLER', 'GR', 'Greece', 'Athens', 37.963, 23.728, 85, 'TIER_1',
     "CONFIRM EXISTING STATUS: 9 stores (Athens, Rhodes, Corfu/Kontokali etc); published brand list explicitly includes Henri Lloyd as exclusive rep. DISTINCT from existing customer 'Nautilus Yachting' (charter). Verify CRM."),
    ('Navtec Marine Greece', 'MARINE_CHANDLER', 'GR', 'Greece', 'Piraeus', 37.942, 23.647, 75, 'TIER_2',
     "Piraeus-based marine chandlery serving the largest sailing hub in Greece. Piraeus/Kallithea is the gateway for all Aegean charter and racing fleets."),
    ('Kavas Yachts Chandlery', 'MARINE_CHANDLER', 'GR', 'Greece', 'Piraeus', 37.940, 23.643, 72, 'TIER_2',
     "Associated with Kavas Yachts charter/management; combined chandlery and charter operation serving both owners and charterers — volume clothing opportunity."),

    # Sailing Clubs — Greece
    ('Hellenic Offshore Racing Club (HORC)', 'YACHT_CLUB', 'GR', 'Greece', 'Palaio Faliro', 37.929, 23.695, 88, 'TIER_1',
     "Organises the Aegean 600 and multiple offshore races. 30,000+ students trained through its sailing school since 1969 — highest density of HL's core technical offshore customer in Greece. horc.gr"),
    ('Yacht Club of Greece', 'YACHT_CLUB', 'GR', 'Greece', 'Piraeus', 37.942, 23.650, 85, 'TIER_1',
     "Founded 1933; Greece's most prestigious sailing institution; 1,100+ members; hosts major Mediterranean offshore races; strong offshore and ocean racing DNA. ycg.gr"),
    ('Corfu Sailing Club', 'YACHT_CLUB', 'GR', 'Greece', 'Corfu', 39.624, 19.922, 72, 'TIER_2',
     "Ionian sailing hub; Corfu is the gateway for ARC Atlantic rally and Med cruising circuit; high international visitor footfall. csc.gr"),
    ('Ionian Sailing Club', 'YACHT_CLUB', 'GR', 'Greece', 'Lefkada', 38.833, 20.707, 70, 'TIER_2',
     "Lefkada hosts the largest sailing regatta in Greece (Ionian Regatta); club at the centre of Ionian charter fleet operations."),

    # Marinas — Greece
    ('Kalamaki Marina Athens', 'MARINA', 'GR', 'Greece', 'Kalamaki', 37.913, 23.711, 75, 'TIER_2',
     "1,200-berth marina south of Athens; Athens Riviera location; transit point for Aegean charter and racing fleets."),
    ('Zea Marina Piraeus', 'MARINA', 'GR', 'Greece', 'Piraeus', 37.942, 23.648, 72, 'TIER_2',
     "800-berth marina in heart of Piraeus; largest concentration of sailing yachts in Greece; marina retail opportunity."),
    ('Lefkada Marina', 'MARINA', 'GR', 'Greece', 'Lefkada', 38.832, 20.708, 68, 'TIER_2',
     "Main transit marina for the Ionian sailing circuit; 600+ berths; high seasonal footfall from international charter sailors."),

    # Charter companies with retail potential
    ('Kiriacoulis Mediterranean', 'CHARTER', 'GR', 'Greece', 'Piraeus', 37.945, 23.646, 72, 'TIER_2',
     "One of Greece's largest charter operators; multiple bases across Aegean and Ionian; potential crew uniform and client merchandise volume."),
    ('Hellenic Charters', 'CHARTER', 'GR', 'Greece', 'Athens', 37.975, 23.734, 68, 'TIER_2',
     "Premium bareboat and crewed charter operator; internationally oriented client base; potential charter-guest apparel partnership."),

    # ── CROATIA ─────────────────────────────────────────────────────────────
    # THE strategic prize
    ('ACI Marina Croatia', 'MARINA', 'HR', 'Croatia', 'Split', 43.508, 16.440, 92, 'TIER_1',
     "22 marinas across Croatia operating the ACI Shop retail brand. Group partnership = HL in front of every charter sailor in the world's largest bareboat charter market. Pursue at senior level. aci-marinas.com"),

    # Chandleries
    ('Šipić Nautika', 'MARINE_CHANDLER', 'HR', 'Croatia', 'Split', 43.508, 16.438, 82, 'TIER_1',
     "Split's leading chandlery; established, well-stocked sailing specialist serving the largest charter fleet base in Croatia. Key account for the Dalmatian sailing market."),
    ('Naut d.o.o.', 'MARINE_CHANDLER', 'HR', 'Croatia', 'Split', 43.507, 16.437, 75, 'TIER_2',
     "Second major Split chandlery; extensive sailing equipment and apparel range; complementary coverage to Šipić."),
    ('Nautika Centar Nava', 'MARINE_CHANDLER', 'HR', 'Croatia', 'Zagreb', 45.814, 15.978, 72, 'TIER_2',
     "Zagreb-based nautical centre supplying the Croatian inland and coastal sailing community; additional distribution reach beyond the coast."),
    ('Adriatic Marine', 'MARINE_CHANDLER', 'HR', 'Croatia', 'Dubrovnik', 42.650, 18.094, 70, 'TIER_2',
     "Dubrovnik's marine chandlery; southern Dalmatian coast gateway; high international tourist and charter footfall."),

    # Marinas
    ('Marina Frapa Rogoznica', 'MARINA', 'HR', 'Croatia', 'Rogoznica', 43.531, 15.961, 78, 'TIER_1',
     "Multi-award winning 400-berth superyacht marina; premium retail tenancies; high-end charter and owner clientele; Dalmatia's prestige marina destination. marinafrapa.com"),
    ('D-Marin Dalmatia', 'MARINA', 'HR', 'Croatia', 'Sukošan', 44.044, 15.311, 75, 'TIER_2',
     "D-Marin group's major Croatian presence (Dalmacija Marina 1,200 berths + Mandalina Marina Šibenik). Group marina operator with retail opportunities across multiple locations."),
    ('Marina Agana', 'MARINA', 'HR', 'Croatia', 'Trogir', 43.524, 16.257, 70, 'TIER_2',
     "500-berth marina near Trogir; premium mid-Dalmatia location; superyacht and performance boat clientele."),

    # Charter companies (Croatia has world's largest bareboat charter fleet)
    ('Sunsail Croatia', 'CHARTER', 'HR', 'Croatia', 'Split', 43.505, 16.434, 78, 'TIER_1',
     "Sunsail's Croatian operations from Split — one of their largest global bases. Global charter groups buy sailing apparel for skipper uniforms, guest kits and fleet crew. sunsail.com"),
    ('Ultra Sailing', 'CHARTER', 'HR', 'Croatia', 'Split', 43.507, 16.436, 75, 'TIER_2',
     "One of Croatia's leading independent charter companies; premium fleet positioning; potential for branded crew apparel partnership. ultra-sailing.com"),
    ('Cosmos Yachting', 'CHARTER', 'HR', 'Croatia', 'Split', 43.506, 16.435, 72, 'TIER_2',
     "Croatia-based premium charter operator; international clientele; consistent crew and guest uniform clothing requirement. cosmosyachting.com"),

    # Sailing Clubs
    ('Jedriličarski Klub Split', 'YACHT_CLUB', 'HR', 'Croatia', 'Split', 43.508, 16.442, 72, 'TIER_2',
     "Split's main sailing club; training and racing programmes; gateway to the Dalmatian sailing community. jksplit.hr"),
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
    for cc in ['ES', 'GR', 'HR']:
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
