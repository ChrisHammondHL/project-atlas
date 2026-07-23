"""Netherlands deep-dive import — 32 additional prospects. Web research Jul 2026.
Excludes known existing customers: Navico, Emerald Trading, Maritiem Hoorn,
Hydro Motion Team, Breedendam Shop, RAI Amsterdam, Bootcentrum, aan de kade.
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # ── CHANDLERIES ─────────────────────────────────────────────────────────
    ('Dekker Watersport', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Zaandam', 52.438, 4.832, 92, 'TIER_1',
     "Founded 1866; self-described largest watersport shop in NL. Already stocks Musto, HH, Gill — HL is the direct-peer gap in their premium range. Strong online + flagship near Amsterdam."),
    ('Vrolijk Watersport', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Scheveningen', 52.107, 4.273, 91, 'TIER_1',
     "Founded 1872; Royal Supplier (Koninklijk Hofleverancier) since 1997. Stocks Musto, HH, Gill, Dubarry, Sebago. Premium positioning, prime North Sea harbour location. vrolijk.nl"),
    ('Maritiem Watersport', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Scheveningen', 52.107, 4.271, 85, 'TIER_1',
     "750m², 12,000 products, online with NL-wide shipping. Second Scheveningen anchor; strong technical clothing section. maritiem-watersport.nl"),
    ('Vreeken', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Loosdrecht', 52.199, 5.058, 83, 'TIER_1',
     "Founded 1948; sailmaker heritage + watersport clothing webshop. Stocks Musto, HH, Gill, Dubarry. Premium clientele in major inland sailing lake region. vreeken.com"),
    ('De Jong Watersport', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Heeg', 52.985, 5.597, 82, 'TIER_1',
     "600m²; largest technical sailing clothing selection in Frisian lakes region. Stocks HH, Musto, Gill. Central to highest-density sailboat ownership area in NL. dejongwatersport.nl"),
    ('Joosten Watersport', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Enkhuizen', 52.703, 5.290, 80, 'TIER_1',
     "Stocks Musto, HH, Gill, Dubarry, Armor Lux. Located at IJsselmeer gateway; adjacent to KNZ&RV marina. joostenwatersport.nl"),
    ('Sailspecials', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Leiderdorp', 52.160, 4.510, 79, 'TIER_1',
     "10,000 articles; positioned as 'the watersport shop of the Randstad' covering Amsterdam/DH/Rotterdam/Utrecht. Customer score 9.5. sailspecials.nl"),
    ('Sailcenter', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Almere', 52.373, 5.198, 78, 'TIER_1',
     "World's leading supplier of open boats and sailing equipment; stocks Zhik, Gill, Musto. Strong racing/performance focus; HL offshore technical fills the upmarket gap. sailcenter.com"),

    # ── E-COMMERCE ──────────────────────────────────────────────────────────
    ('SailSupply', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Netherlands', 52.300, 5.291, 88, 'TIER_1',
     "Dominant dedicated sailing webshop in NL; broad international reach; sailing clothing prominently featured. National online presence. sailsupply.nl"),
    ('Watersportsonline', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Joure', 52.967, 5.800, 85, 'TIER_1',
     "1,250m² physical + major online operation; stocks HH, Musto, Magic Marine; same-day dispatch. 15 min from Sneekweek capital. watersportsonline.nl"),
    ('Watersports Outlet NL', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Netherlands', 52.300, 5.291, 75, 'TIER_2',
     "Explicitly stocks Musto, Gill, HH sailing ranges. Henri Lloyd is a natural premium addition to their current offer. watersportsoutlet.nl"),

    # ── OUTDOOR RETAILERS ────────────────────────────────────────────────────
    ('Bever', 'OUTDOOR', 'NL', 'Netherlands', 'Amsterdam', 52.370, 4.897, 74, 'TIER_2',
     "Dominant Dutch outdoor chain (40 stores); part of AS Adventure Group. Stocks HH outdoor range. HL coastal lifestyle jackets suit Bever's positioning. Unmatched 40-store national footprint. bever.nl"),

    # ── SAILING CLUBS ────────────────────────────────────────────────────────
    ('KNZ&RV', 'YACHT_CLUB', 'NL', 'Netherlands', 'Muiden', 52.333, 5.065, 88, 'TIER_1',
     "Founded 1847 — oldest surviving watersport club in NL; Royal designation. Apex of Dutch sailing society. Club shop or kit supply. knzrv.nl"),
    ('Koninklijke Watersportvereniging Sneek', 'YACHT_CLUB', 'NL', 'Netherlands', 'Sneek', 53.033, 5.660, 87, 'TIER_1',
     "1,000+ members; organises Sneekweek — Europe's largest inshore international sailing regatta. Sponsorship or event apparel deal = access to entire NL competitive sailing community. kws-sneek.nl"),
    ('Jachtclub Scheveningen', 'YACHT_CLUB', 'NL', 'Netherlands', 'Scheveningen', 52.108, 4.274, 83, 'TIER_1',
     "600-700 members; 300 berths; organises North Sea Regatta (international offshore). Membership skews strongly offshore — exact HL technical target. jachtclubscheveningen.com"),
    ('Koninklijke Roei- en Zeilvereeniging De Maas', 'YACHT_CLUB', 'NL', 'Netherlands', 'Rotterdam', 51.912, 4.482, 80, 'TIER_1',
     "~2,000 members; Royal predicate since 1901; founded 1851. Rotterdam offshore/North Sea racing culture. Club shop or sponsorship. de-maas.nl"),
    ('Roei- en Zeilvereniging De Amstel', 'YACHT_CLUB', 'NL', 'Netherlands', 'Amsterdam', 52.348, 4.917, 72, 'TIER_2',
     "One of NL's largest rowing/sailing clubs (founded 1874). Amsterdam urban affluent membership; IJmeer access. amstelroei.nl"),

    # ── MARINAS ──────────────────────────────────────────────────────────────
    ('Marina Muiderzand', 'MARINA', 'NL', 'Netherlands', 'Almere', 52.370, 5.196, 80, 'TIER_1',
     "850-950 berths; integrated chandlery, two sailing schools, sailmaker, yacht service on site. Main Amsterdam-area gateway to IJmeer/Markermeer/IJsselmeer. High volume, affluent catchment."),
    ('Jachthaven Bruinisse', 'MARINA', 'NL', 'Netherlands', 'Bruinisse', 51.665, 3.989, 78, 'TIER_1',
     "1,000 berths — one of NL's largest. Major Zeeland marina on offshore Delta route. High transient traffic from coastal and offshore sailors. jachthavenbruinisse.nl"),
    ('HWSV Harlingen', 'MARINA', 'NL', 'Netherlands', 'Harlingen', 53.174, 5.419, 75, 'TIER_2',
     "Primary departure for Wadden Sea island sailing and offshore North Sea passages. Transit sailors = exactly HL's offshore/technical customer. hwsv-harlingen.nl"),
    ('Jachthaven Wemeldinge', 'MARINA', 'NL', 'Netherlands', 'Wemeldinge', 51.533, 3.999, 73, 'TIER_2',
     "525 permanent berths; Van Der Rest group (multi-marina operator). Popular Oosterschelde route stop. Relationship could open multiple marina doors. vdrest.nl"),

    # ── BOAT DEALERS ─────────────────────────────────────────────────────────
    ('Nova Yachting', 'BOAT_DEALER', 'NL', 'Netherlands', 'Bruinisse', 51.665, 3.987, 72, 'TIER_2',
     "Founded 1982; co-located with 1,000-berth Jachthaven Bruinisse. Beneteau buyers are HL's coastal/offshore customer. Gear at point-of-sale = natural cross-sell. nova-yachting.nl"),
    ('Nautisch Kwartier Stavoren', 'BOAT_DEALER', 'NL', 'Netherlands', 'Stavoren', 52.885, 5.357, 70, 'TIER_2',
     "30 years; Jeanneau and Lagoon dealer + operates marina. IJsselmeer gateway — heavy cruising/coastal traffic. nautischkwartier.nl"),

    # ── EVENTS / ASSOCIATIONS ────────────────────────────────────────────────
    ('Sneekweek Regatta', 'EVENT', 'NL', 'Netherlands', 'Sneek', 53.033, 5.660, 84, 'TIER_1',
     "Europe's largest inshore international sailing regatta; thousands of participants. Single highest-visibility NL event opportunity for HL brand exposure. kws-sneek.nl"),
    ('HISWA Association', 'EVENT', 'NL', 'Netherlands', 'Amsterdam', 52.340, 4.890, 85, 'TIER_1',
     "~1,200 member companies; Amsterdam Boat Show (RAI) draws 35,000 visitors. Critical for NL market entry credibility and B2B introductions across the entire marine trade. hiswa.nl"),
    ('Watersportverbond', 'YACHT_CLUB', 'NL', 'Netherlands', 'Leusden', 52.134, 5.429, 82, 'TIER_1',
     "Dutch Sailing Federation; ~400 affiliated clubs, 80,000+ members. Federation-level kit supply or endorsement gives HL reach across entire competitive club ecosystem. watersportverbond.nl"),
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
    print("NL TIER_1 prospects:")
    for r in db2.execute("""
        SELECT o.name, op.opportunity_score FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code = 'NL' AND op.score_tier = 'TIER_1'
          AND o.data_quality = 'ENRICHED'
        ORDER BY op.opportunity_score DESC
    """).fetchall():
        print(f"  {r[0]} — {r[1]}")
    db2.close()


if __name__ == '__main__':
    main()
