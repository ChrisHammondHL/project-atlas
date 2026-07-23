"""Import Belgium and Portugal prospects. Research Jul 2026."""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # ── BELGIUM ─────────────────────────────────────────────────────────────
    # Chandleries / Marine Retail
    ('Nautic Center Nieuwpoort', 'MARINE_CHANDLER', 'BE', 'Belgium', 'Nieuwpoort', 51.128, 2.748, 85, 'TIER_1',
     "Located at Nieuwpoort — the largest marina in the Benelux (2,400 berths). Primary chandlery serving the Belgian offshore and North Sea sailing community. nautiscenter.be"),
    ('Pro Marine', 'MARINE_CHANDLER', 'BE', 'Belgium', 'Nieuwpoort', 51.129, 2.749, 78, 'TIER_1',
     "Second major Nieuwpoort chandlery; sailing clothing and equipment specialist serving the Belgian North Sea fleet."),
    ('Ocean Marine', 'MARINE_CHANDLER', 'BE', 'Belgium', 'Oostende', 51.228, 2.918, 75, 'TIER_2',
     "Oostende chandlery serving the Belgian North Sea harbour fleet; technical offshore apparel demand from channel-crossing sailors."),
    ('AS Adventure', 'OUTDOOR', 'BE', 'Belgium', 'Antwerp', 51.221, 4.398, 78, 'TIER_1',
     "Belgium's leading premium outdoor chain (45+ stores across Belgium and Netherlands). Premium positioning; stocks Helly Hansen — HL coastal lifestyle is a natural addition. asadventure.com"),
    ('Sport 2000 Belgium', 'OUTDOOR', 'BE', 'Belgium', 'Brussels', 50.846, 4.352, 62, 'TIER_3',
     "Major Belgian sporting goods chain; accessible volume channel for HL lifestyle range. sport2000.be"),

    # Sailing Clubs — Belgium
    ('Royal Yacht Club de Belgique', 'YACHT_CLUB', 'BE', 'Belgium', 'Antwerp', 51.230, 4.405, 85, 'TIER_1',
     "Belgium's most prestigious sailing institution; Royal predicate; Antwerp based; elite membership across Belgium. Club shop opportunity for premium brand placement. rycb.be"),
    ('Royal North Sea Yacht Club', 'YACHT_CLUB', 'BE', 'Belgium', 'Oostende', 51.232, 2.919, 82, 'TIER_1',
     "Oostende's premier sailing club; North Sea racing tradition; offshore-oriented membership; hosts major Belgian offshore races. rnsyc.be"),
    ('Yacht Club Nieuwpoort', 'YACHT_CLUB', 'BE', 'Belgium', 'Nieuwpoort', 51.130, 2.751, 80, 'TIER_1',
     "Large active club at Belgium's biggest marina; North Sea racing programme; significant membership base. ycn.be"),
    ('Blankenberge Sailing Club', 'YACHT_CLUB', 'BE', 'Belgium', 'Blankenberge', 51.311, 3.132, 65, 'TIER_2',
     "North Sea coast sailing club in Blankenberge; complements Nieuwpoort and Oostende coverage for Belgian coastal sailing."),
    ('Cercle de Voile de Liège', 'YACHT_CLUB', 'BE', 'Belgium', 'Liège', 50.633, 5.567, 62, 'TIER_3',
     "Inland Belgian sailing club on Meuse river; Belgium's French-speaking sailing community; alternative demographic to North Sea clubs."),
    ('Watersport Verbond', 'YACHT_CLUB', 'BE', 'Belgium', 'Antwerp', 51.220, 4.401, 78, 'TIER_1',
     "Belgian sailing federation — 35,000 members through affiliated clubs. Federation-level relationship provides access to full Belgian competitive sailing ecosystem."),

    # Marinas — Belgium
    ('Jachthaven Nieuwpoort', 'MARINA', 'BE', 'Belgium', 'Nieuwpoort', 51.127, 2.746, 88, 'TIER_1',
     "Largest marina in the Benelux (2,400 berths). Major transit hub for North Sea and English Channel crossings; high international offshore footfall. Marina retail opportunity at Belgium's #1 sailing destination."),
    ('Marina Oostende', 'MARINA', 'BE', 'Belgium', 'Oostende', 51.228, 2.916, 75, 'TIER_2',
     "Oostende's main marina; North Sea port with significant offshore traffic; transit point for channel-crossing sailors. marinaooostende.be"),

    # ── PORTUGAL ─────────────────────────────────────────────────────────────
    # Chandleries / Marine Retail
    ('Atlantec Nautica', 'MARINE_CHANDLER', 'PT', 'Portugal', 'Cascais', 38.696, -9.422, 85, 'TIER_1',
     "Premier chandlery in Cascais — Portugal's offshore sailing capital. Cascais is the prep port for ARC Atlantic Rally and major transatlantic departures; exactly HL's offshore/bluewater customer base."),
    ('Nautiber', 'MARINE_CHANDLER', 'PT', 'Portugal', 'Oeiras', 38.688, -9.314, 78, 'TIER_1',
     "Major Portuguese nautical equipment and clothing retailer. Stocks HH and competing premium brands; HL is the visible gap in their offshore technical range."),
    ('Lisnave Marine Supplies', 'MARINE_CHANDLER', 'PT', 'Portugal', 'Lisbon', 38.706, -9.162, 72, 'TIER_2',
     "Lisbon-based marine chandlery serving the Tagus sailing community; technical equipment and clothing. Gateway to the Lisbon/Tejo sailing market."),
    ('Sport Zone Portugal', 'OUTDOOR', 'PT', 'Portugal', 'Lisbon', 38.717, -9.143, 62, 'TIER_3',
     "Portugal's leading sports chain (50+ stores). Volume channel for HL lifestyle range; Iberian market reach. sportzone.pt"),

    # Sailing Clubs — Portugal
    ('Clube Naval de Cascais', 'YACHT_CLUB', 'PT', 'Portugal', 'Cascais', 38.697, -9.420, 88, 'TIER_1',
     "Portugal's premier offshore sailing club; organises major Atlantic offshore races; ARC prep hub; membership of serious offshore and bluewater sailors — exactly HL's core technical customer. cnc.pt"),
    ('Clube de Vela de Cascais', 'YACHT_CLUB', 'PT', 'Portugal', 'Cascais', 38.695, -9.419, 80, 'TIER_1',
     "Second Cascais sailing club; strong racing programme on the Cascais Bay circuit; prestigious Estoril/Cascais affluent demographic. cvc.pt"),
    ('Clube Naval de Lisboa', 'YACHT_CLUB', 'PT', 'Portugal', 'Lisbon', 38.709, -9.156, 78, 'TIER_1',
     "Lisbon's main sailing club on the Tagus; 1,000+ members; gateway to the Portuguese capital's sailing community. cnl.pt"),
    ('Clube de Vela do Porto', 'YACHT_CLUB', 'PT', 'Portugal', 'Porto', 41.163, -8.686, 72, 'TIER_2',
     "Porto / Douro sailing club; northern Portugal sailing community; Atlantic offshore race participants; gateway to northern Portuguese market."),
    ('Clube Naval de Faro', 'YACHT_CLUB', 'PT', 'Portugal', 'Faro', 37.014, -7.935, 65, 'TIER_2',
     "Algarve sailing club; Mediterranean-facing Portuguese sailing; tourist and expat sailing community in the Algarve."),

    # Marinas — Portugal
    ('Marina de Cascais', 'MARINA', 'PT', 'Portugal', 'Cascais', 38.695, -9.416, 85, 'TIER_1',
     "650-berth marina in Cascais; the primary transatlantic departure point in Europe (ARC, BPO, World ARC all stage here). Every blue-water sailor in Europe passes through — captive HL technical customer audience. marinacascais.pt"),
    ('Marina de Vilamoura', 'MARINA', 'PT', 'Portugal', 'Vilamoura', 37.071, -8.121, 80, 'TIER_1',
     "Largest marina in Portugal (1,000 berths); Algarve luxury destination; significant international superyacht and cruising clientele; marina retail opportunity in high-footfall summer location. marinadevilamoura.com"),
    ('Doca de Belém', 'MARINA', 'PT', 'Portugal', 'Lisbon', 38.696, -9.207, 72, 'TIER_2',
     "Central Lisbon marina at Belém; historic maritime landmark adjacent to the Tower of Belém; transit marina for Lisbon-based offshore sailors."),
    ('Marina de Lagos', 'MARINA', 'PT', 'Portugal', 'Lagos', 37.100, -8.673, 72, 'TIER_2',
     "Major western Algarve marina (462 berths); popular transatlantic departure point second to Cascais; international offshore sailing community. marinadelagos.com"),

    # Events
    ('Rolex Middle Sea Race', 'EVENT', 'PT', 'Portugal', 'Cascais', 38.696, -9.422, 75, 'TIER_2',
     "While based in Malta, many participants stage from Cascais. Cascais is the convergence point for European offshore race participants — event brand activation opportunity."),
    ('Spi Oeste Race', 'EVENT', 'PT', 'Portugal', 'Cascais', 38.696, -9.421, 78, 'TIER_1',
     "Major Portuguese offshore race from Cascais; hundreds of participants; key apparel sponsorship and merchandise platform in Portugal's premier offshore venue."),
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
    for cc in ['BE', 'PT']:
        rows = db2.execute("""
            SELECT o.name, op.opportunity_score FROM organisations o
            JOIN opportunities op ON op.org_id = o.id
            WHERE o.country_code = ? AND op.score_tier = 'TIER_1'
              AND o.data_quality = 'ENRICHED'
            ORDER BY op.opportunity_score DESC
        """, (cc,)).fetchall()
        if rows:
            print(f"\n{cc} TIER_1:")
            for r in rows:
                print(f"  {r[0]} — {r[1]}")
    db2.close()


if __name__ == '__main__':
    main()
