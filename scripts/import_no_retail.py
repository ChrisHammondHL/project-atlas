"""Norway retail gaps — Høyer, Anton Sport and other key accounts missing from initial import."""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # ── PREMIUM FASHION / DEPT STORE ────────────────────────────────────────────
    ('Høyer', 'PREMIUM_FASHION', 'NO', 'Norway', 'Oslo', 59.912, 10.752, 92, 'TIER_1', 6, 'LUXURY',
     "Norway's leading premium fashion retailer — 6 stores in Oslo, Bergen, Stavanger, Trondheim. "
     "Stocks Barbour, Belstaff, Canada Goose, Helly Hansen. Perfect door for HL DNA and Originals collections. "
     "Strong heritage/lifestyle positioning matches HL brand values exactly. hoyer.no"),

    ('Volt', 'PREMIUM_FASHION', 'NO', 'Norway', 'Oslo', 59.910, 10.747, 80, 'TIER_1', 3, 'LUXURY',
     "Premium Norwegian fashion boutique group — Oslo, Bergen, Stavanger. Curates niche European brands. "
     "DNA and Originals collections would sit well alongside current brand mix. volt.no"),

    ('Brandstad', 'PREMIUM_FASHION', 'NO', 'Norway', 'Oslo', 59.914, 10.738, 75, 'TIER_2', 5, 'PREMIUM',
     "Norwegian menswear chain, 5 locations. Mid-premium positioning. Good entry point for DNA range "
     "— merino, chinos, caps. Reaches male professional demographic. brandstad.no"),

    ('Moods of Norway', 'PREMIUM_FASHION', 'NO', 'Norway', 'Stryn', 61.905, 6.724, 72, 'TIER_2', 4, 'PREMIUM',
     "Norwegian fashion brand with own retail stores and wholesale. Playful Nordic aesthetic — "
     "DNA range crossover potential. Own stores in Oslo and Bergen plus wholesale. moodsofnorway.com"),

    ('Eger Karl Johan', 'DEPT_STORE', 'NO', 'Norway', 'Oslo', 59.913, 10.739, 82, 'TIER_1', 1, 'LUXURY',
     "Oslo's most prestigious luxury shopping destination on Karl Johans gate. Multi-brand luxury retail. "
     "Originals and DNA at premium price points — comparable to Liberty or Selfridges positioning. eger.no"),

    # ── OUTDOOR / SPORT CHAINS ────────────────────────────────────────────────
    ('Anton Sport', 'OUTDOOR', 'NO', 'Norway', 'Oslo', 59.921, 10.758, 88, 'TIER_1', 60, 'PREMIUM',
     "Major Norwegian sporting goods chain with ~60 stores nationwide. Strong outdoor and sailing section. "
     "Stocks Musto, Helly Hansen, Bergans, Norrøna. Technical Sailing and DNA collections natural fit. "
     "Key wholesale account — national distribution footprint. antonsport.no"),

    ('Skandinavisk Høyfjellsutstyr (SHU)', 'OUTDOOR', 'NO', 'Norway', 'Oslo', 59.929, 10.763, 82, 'TIER_1', 8, 'PREMIUM',
     "Established Norwegian premium outdoor chain, 8 stores. Long heritage in technical outdoor kit. "
     "Stocks Norrøna, Arc'teryx, Patagonia. Technical Sailing range would extend their sailing offer. shu.no"),

    ('Milrab', 'ONLINE', 'NO', 'Norway', 'Oslo', 59.905, 10.754, 80, 'TIER_1', 1, 'MID',
     "Norway's largest outdoor and military surplus online retailer. High traffic, sailing and outdoor "
     "crossover audience. Technical Sailing and DNA good fit. milrab.no"),

    ('Fjellsport', 'ONLINE', 'NO', 'Norway', 'Bergen', 60.391, 5.322, 75, 'TIER_2', 1, 'MID',
     "Norwegian outdoor e-commerce. Bergen base — strong sailing coastal audience. "
     "Technical Sailing and DNA. fjellsport.no"),

    ('Outnorth Norway', 'ONLINE', 'NO', 'Norway', 'Oslo', 59.913, 10.752, 82, 'TIER_1', 1, 'PREMIUM',
     "Scandinavian premium outdoor online retailer. High AOV, curated brands. "
     "Strong Helly Hansen and Musto sales — HL Technical Sailing natural addition. outnorth.com"),

    ('Sportamore', 'ONLINE', 'NO', 'Norway', 'Oslo', 59.913, 10.752, 78, 'TIER_2', 1, 'MID',
     "Pan-Scandinavian online sports retailer with strong Norwegian audience. "
     "Wide range across sailing, outdoor, running. sportamore.com"),

    # ── MARINE CHANDLER ───────────────────────────────────────────────────────
    ('Biltema Norway', 'MARINE_CHANDLER', 'NO', 'Norway', 'Oslo', 59.944, 10.720, 72, 'TIER_2', 25, 'MID',
     "Large Scandinavian DIY and marine chain — 25 Norway locations. Mass-market marine accessories. "
     "Lower-end but very high footfall, good for branded basics and entry sailing kit. biltema.no"),

    ('Marinelageret', 'MARINE_CHANDLER', 'NO', 'Norway', 'Asker', 59.833, 10.430, 78, 'TIER_1', 1, 'PREMIUM',
     "Premium Norwegian chandlery and sailing outfitter near Oslo Fjord. Specialist focus, "
     "knowledgeable staff. Core Technical Sailing range. marinelageret.no"),

    ('Seilas.no', 'ONLINE', 'NO', 'Norway', 'Oslo', 59.913, 10.752, 76, 'TIER_2', 1, 'PREMIUM',
     "Norwegian sailing specialist online retailer. Curated sailing brands, good customer base "
     "of committed sailors. Technical Sailing collection natural fit. seilas.no"),

    # ── YACHT CLUBS (additional) ─────────────────────────────────────────────
    ('Asker Seilforening', 'YACHT_CLUB', 'NO', 'Norway', 'Asker', 59.833, 10.430, 72, 'TIER_2', 1, 'PREMIUM',
     "Active racing and cruising club on Oslo Fjord west shore. Strong junior programme. "
     "Club uniform and Technical Sailing opportunity."),

    ('Nesodden Seilforening', 'YACHT_CLUB', 'NO', 'Norway', 'Nesoddtangen', 59.795, 10.663, 72, 'TIER_2', 1, 'PREMIUM',
     "Oslo Fjord east peninsula sailing club. Competitive fleet, active membership."),

    ('Horten Seilforening', 'YACHT_CLUB', 'NO', 'Norway', 'Horten', 59.414, 10.487, 70, 'TIER_2', 1, 'MID',
     "Established fjord sailing club, Vestfold. Active race programme."),

    ('Tjøme Seilforening', 'YACHT_CLUB', 'NO', 'Norway', 'Tjøme', 59.121, 10.414, 72, 'TIER_2', 1, 'PREMIUM',
     "Premium outer Oslofjord sailing venue. Active racing fleet."),

    # ── EVENTS ────────────────────────────────────────────────────────────────
    ('Skagen Race', 'EVENT', 'NO', 'Norway', 'Skagen', 57.723, 10.588, 82, 'TIER_1', 1, 'PREMIUM',
     "Major offshore race from Norway to Skagen Denmark. Hundreds of offshore boats. "
     "Strong Henri Lloyd Technical Sailing opportunity — offshore kit, foul weather gear."),

    ('Norwegian Offshore Club', 'EVENT', 'NO', 'Norway', 'Oslo', 59.913, 10.752, 80, 'TIER_1', 1, 'PREMIUM',
     "Organises offshore racing programme across Norway. Kit sponsorship and race branding opportunity."),
]


def main():
    db = sqlite3.connect(DB_PATH)
    inserted = skipped = 0

    for row in PROSPECTS:
        (name, outlet_type, cc, country, town, lat, lng,
         opp_score, tier, chain_count, positioning, notes) = row

        existing = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name)=LOWER(?)", (name,)
        ).fetchone()
        if existing:
            print(f"  skip (exists): {name}")
            skipped += 1
            continue

        org_id = 'atlas_ORG_' + uuid.uuid4().hex[:6].upper()
        loc_id = 'atlas_LOC_' + uuid.uuid4().hex[:6].upper()
        opp_id = 'atlas_OPP_' + uuid.uuid4().hex[:6].upper()
        com_id = 'atlas_COM_' + uuid.uuid4().hex[:6].upper()

        db.execute(
            """INSERT INTO organisations
               (id, name, outlet_type, country_code, status, data_quality,
                source_primary, source_notes, chain_count)
               VALUES (?,?,?,?,'ACTIVE','ENRICHED','Market Research Jul 2026',?,?)""",
            (org_id, name, outlet_type, cc, notes, chain_count)
        )
        db.execute(
            """INSERT INTO locations (id, org_id, town, country, latitude, longitude, country_code, is_primary)
               VALUES (?,?,?,?,?,?,?,1)""",
            (loc_id, org_id, town, country, lat, lng, cc)
        )
        db.execute(
            """INSERT INTO opportunities
               (id, org_id, opportunity_score, score_tier,
                score_marine_relevance, score_premium_pos, score_strategic_imp, score_ease_acquisition,
                priority_notes)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (opp_id, org_id, opp_score, tier,
             8, 9 if tier == 'TIER_1' else 7,
             8 if tier == 'TIER_1' else 6, 7, notes[:200])
        )
        db.execute(
            "INSERT INTO commercial (id, org_id, positioning) VALUES (?,?,?)",
            (com_id, org_id, positioning)
        )
        inserted += 1
        print(f"  inserted: {name}")

    db.commit()
    db.close()
    print(f"\n{inserted} inserted, {skipped} skipped.")


if __name__ == '__main__':
    main()
