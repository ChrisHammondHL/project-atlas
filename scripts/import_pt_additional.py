"""Portugal additional prospects from deep-dive research Jul 2026.
Extends the initial Portugal import with verified prospects.
Ocean Race 2027 Cascais stopover = major near-term catalyst.
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # ── CHANDLERIES ──────────────────────────────────────────────────────────
    ('Loja do Mar', 'MARINE_CHANDLER', 'PT', 'Portugal', 'Oeiras', 38.688, -9.310, 88, 'TIER_1',
     "Largest Portuguese online chandlery (45,000+ products); physical store + e-commerce for national distribution. Logical first approach for Henri Lloyd launch in Portugal. lojadomar.pt"),
    ('Lisnautica', 'MARINE_CHANDLER', 'PT', 'Portugal', 'Lisbon', 38.706, -9.207, 78, 'TIER_1',
     "Established trade chandlery near Doca de Belém; large stock; RWO Marine dealer. Serves cruising and racing yachtsmen in Lisbon's boating corridor. lisnautica.com"),
    ('Centro Náutico de Algés', 'MARINE_CHANDLER', 'PT', 'Portugal', 'Algés', 38.701, -9.231, 82, 'TIER_1',
     "30,000 sqm yard, 50-ton travelift; described as 'one of the biggest marine chandleries in Europe.' Largest boatyard in Lisbon region — high-intent retail for boat owners in long-term storage. cnalges.pt"),
    ('West Coast Sailing Centre', 'SAILING_SCHOOL', 'PT', 'Portugal', 'Oeiras', 38.689, -9.312, 80, 'TIER_1',
     "RYA Training Centre + chandlery + charter + corporate events. Already stocks 'prestigious nautical brands.' Three channels (students, charter clients, walk-in) = multiple Henri Lloyd touchpoints. westcoast.pt"),
    ('nauti4u', 'MARINE_CHANDLER', 'PT', 'Portugal', 'Cascais', 38.698, -9.421, 85, 'TIER_1',
     "Dominant Portuguese online nautical retailer (founded 2010, leading by site visits). Adding Henri Lloyd gives immediate national e-commerce distribution. nauti4u.com.pt"),

    # ── AZORES / MADEIRA OFFSHORE WAYPOINTS ──────────────────────────────────
    ('Mid Atlantic Yacht Services', 'MARINE_CHANDLER', 'PT', 'Azores', 'Horta', 38.533, -28.636, 85, 'TIER_1',
     "Primary chandlery at Horta, Faial — most important offshore waypoint for Atlantic crossings. Every transatlantic sailor transits here. Henri Lloyd gear purchased to replace kit worn out on passage — high-value, need-driven. midatlanticyachtservices.com"),
    ('Loja do Mar Funchal', 'MARINE_CHANDLER', 'PT', 'Madeira', 'Funchal', 32.650, -16.908, 75, 'TIER_2',
     "Chandlery at Funchal Marina (210 berths, Madeira); major Atlantic stopover 530nm from Lisbon. Sailors en route Canaries/transatlantic = same high-need opportunistic purchase as Horta."),

    # ── SAILING CLUBS ─────────────────────────────────────────────────────────
    ('Associação Naval de Lisboa', 'YACHT_CLUB', 'PT', 'Portugal', 'Lisbon', 38.695, -9.207, 80, 'TIER_1',
     "Oldest nautical club in Portugal and Iberian Peninsula (founded 1855); one of thirty oldest in Europe. Active sailing school (Optimist/ILCA/420). Heritage institution + racing section = club shop opportunity. anl.pt"),
    ('Clube Naval de Portimão', 'YACHT_CLUB', 'PT', 'Portugal', 'Portimão', 37.136, -8.538, 75, 'TIER_2',
     "Founded 1960; national titles; connected to Marina Portimão Yacht Club (620 berths, Best Marina Southern Europe 2025). Active Algarve racing club. clubenavaldeportimao.com"),
    ('Clube de Vela de Lagos', 'YACHT_CLUB', 'PT', 'Portugal', 'Lagos', 37.100, -8.675, 80, 'TIER_1',
     "Founded 1950; hosts GC32 Lagos Cup (elite foiling catamaran circuit). Lagos Bay regarded internationally as among Europe's best sailing water. Elite racing environment, perfect HL fit. cvlagos.com"),
    ('Clube de Vela Atlântico', 'YACHT_CLUB', 'PT', 'Portugal', 'Leça da Palmeira', 41.199, -8.703, 72, 'TIER_2',
     "Founded 1944; Porto-area sailing hub; one of three founding clubs of Marina Porto Atlântico. Northern Portugal anchor for premium sailing clothing launch. clubevelaatlantico.pt"),
    ('SailCascais', 'SAILING_SCHOOL', 'PT', 'Portugal', 'Cascais', 38.697, -9.420, 78, 'TIER_1',
     "Olympic-standard coaching; J70 and SB20 fleet; national team training (led by Olympic sailor Álvaro Marinho). Ocean Race 2027 proximity amplifies profile. Kit sponsorship to professional coaching team. sailcascais.com"),

    # ── MARINAS ───────────────────────────────────────────────────────────────
    ('Marina de Portimão', 'MARINA', 'PT', 'Portugal', 'Portimão', 37.136, -8.535, 80, 'TIER_1',
     "620 berths; Best Marina Southern Europe (World Luxury Awards 2025); expanding for megayachts; Olympic sailing support base. Southern Europe's most awarded marina — premium HL brand alignment is strong. marinadeportimao.com"),
    ('Marina Porto Atlântico', 'MARINA', 'PT', 'Portugal', 'Matosinhos', 41.199, -8.705, 72, 'TIER_2',
     "240 berths; 4 yacht clubs as founding members; only significant marina serving Porto metropolitan area (pop. 1.7M). Northern Portugal sailing hub with no confirmed premium sailing clothing retailer. marinaportoatlantico.net"),

    # ── EVENTS ────────────────────────────────────────────────────────────────
    ('Vilamoura International Boat Show', 'EVENT', 'PT', 'Portugal', 'Vilamoura', 37.071, -8.121, 88, 'TIER_1',
     "Annual 9-day event at Portugal's largest marina (confirmed June 2026); international attendance. Premier Portuguese boat show — ideal launch/presence event for Henri Lloyd entry into Portugal."),
    ('The Ocean Race 2027 Cascais Stopover', 'EVENT', 'PT', 'Portugal', 'Cascais', 38.696, -9.421, 92, 'TIER_1',
     "Ocean Race confirmed Cascais stopover (late May/June 2027). Tens of thousands of visitors projected. Henri Lloyd needs retail presence in Cascais/Marina area by that date. Single biggest PT market catalyst."),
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
    print("PT TIER_1 prospects (full):")
    for r in db2.execute("""
        SELECT o.name, op.opportunity_score FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code = 'PT' AND op.score_tier = 'TIER_1'
          AND o.data_quality = 'ENRICHED'
        ORDER BY op.opportunity_score DESC
    """).fetchall():
        print(f"  {r[0]} — {r[1]}")
    db2.close()


if __name__ == '__main__':
    main()
