"""Motorsport & premium automotive corporate opportunities for Henri Lloyd.
Corporate/teamwear/lifestyle angle — crew kit, event sponsorship, hospitality.
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [

    # ── ICONIC UK MOTORSPORT EVENTS ─────────────────────────────────────────────
    ('Goodwood Festival of Speed', 'EVENT', 'GB', 'United Kingdom', 'Chichester', 50.900, -0.758,
     95, 'TIER_1', 1, 'LUXURY',
     "World's greatest motorsport garden party — 200k+ attendees over 4 days. "
     "Premium hospitality, corporate entertainment, brand activations. "
     "DNA and Originals collections strong fit for automotive/lifestyle audience. "
     "Sponsor/official apparel angle — Goodwood estate is premium positioning. goodwood.com"),

    ('Goodwood Revival', 'EVENT', 'GB', 'United Kingdom', 'Chichester', 50.900, -0.758,
     92, 'TIER_1', 1, 'LUXURY',
     "Vintage racing festival in period dress — 150k+ attendees. "
     "Vintage Henri Lloyd items already circulate here. Originals and DNA collections "
     "perfectly placed. Heritage storytelling opportunity. Official apparel or pop-up retail. goodwood.com"),

    ('Goodwood Members Meeting', 'EVENT', 'GB', 'United Kingdom', 'Chichester', 50.900, -0.758,
     88, 'TIER_1', 1, 'LUXURY',
     "Exclusive invitation-only vintage racing event. 10k members. "
     "Highly curated affluent audience — Originals and DNA at premium price points. goodwood.com"),

    ('Silverstone British Grand Prix', 'EVENT', 'GB', 'United Kingdom', 'Silverstone', 52.073, -1.017,
     90, 'TIER_1', 1, 'PREMIUM',
     "Formula 1 British Grand Prix — 400k+ over race weekend. "
     "Corporate hospitality suites, paddock club, brand activations. "
     "Crew kit, corporate gifting, hospitality staff uniform opportunity. silverstone.co.uk"),

    ('British Touring Car Championship (BTCC)', 'EVENT', 'GB', 'United Kingdom', 'Thruxton', 51.209, -1.605,
     82, 'TIER_1', 1, 'PREMIUM',
     "UK's premier tin-top series — 9 rounds at circuits nationwide, 500k+ aggregate attendance. "
     "Strong corporate hospitality structure, team kit opportunity across all competing teams. "
     "TOCA official apparel partnership angle. btcc.net"),

    ('Le Mans 24 Hours', 'EVENT', 'FR', 'France', 'Le Mans', 47.956, 0.208,
     90, 'TIER_1', 1, 'LUXURY',
     "World's most famous endurance race — 250k spectators, global TV audience. "
     "Many UK teams compete. Corporate hospitality, team kit, fan merchandise at premium end. "
     "Strong crossover with sailing audience (endurance, ocean racing parallel). lemans.org"),

    ('Brands Hatch', 'EVENT', 'GB', 'United Kingdom', 'Fawkham', 51.360, 0.261,
     78, 'TIER_2', 1, 'PREMIUM',
     "Iconic UK circuit hosting BTCC, British F3, Superbikes. Corporate hospitality, team kit. brandshatch.co.uk"),

    ('Donington Park', 'EVENT', 'GB', 'United Kingdom', 'Castle Donington', 52.831, -1.375,
     75, 'TIER_2', 1, 'PREMIUM',
     "Major UK circuit — MotoGP historically, BTCC, BSB. Corporate hospitality and team kit. donington-park.co.uk"),

    # ── F1 TEAMS (UK-BASED) ──────────────────────────────────────────────────────
    ('Williams Racing', 'CORPORATE', 'GB', 'United Kingdom', 'Grove, Oxfordshire', 51.618, -1.416,
     92, 'TIER_1', 1, 'LUXURY',
     "Iconic British F1 team — Grove, Oxfordshire. 9x constructors champions. "
     "Team apparel, crew kit, corporate hospitality wear, driver lifestyle range. "
     "Heritage brand alignment — both Henri Lloyd and Williams are British icons. "
     "Strong DNA and Originals fit for lifestyle/fan product. williamsf1.com"),

    ('McLaren Racing', 'CORPORATE', 'GB', 'United Kingdom', 'Woking, Surrey', 51.319, -0.557,
     92, 'TIER_1', 1, 'LUXURY',
     "McLaren Technology Centre, Woking — F1 team and supercar manufacturer. "
     "Ultra-premium positioning, corporate gifting, team kit, MTC staff wear. "
     "DNA collection natural fit — British, technical, understated luxury. mclaren.com"),

    ('Aston Martin Aramco F1 Team', 'CORPORATE', 'GB', 'United Kingdom', 'Silverstone', 52.073, -1.017,
     88, 'TIER_1', 1, 'LUXURY',
     "Aston Martin F1 team at Silverstone. British heritage brand premium positioning. "
     "Corporate gifting, hospitality wear, team kit. astonmartinf1.com"),

    ('Red Bull Racing', 'CORPORATE', 'GB', 'United Kingdom', 'Milton Keynes', 52.040, -0.759,
     88, 'TIER_1', 1, 'PREMIUM',
     "Dominant F1 team based in Milton Keynes. Team apparel, corporate hospitality wear, "
     "staff kit. Large workforce — significant corporate order potential. redbullracing.com"),

    # ── HISTORIC / CLASSIC MOTORSPORT ───────────────────────────────────────────
    ('Motorsport UK', 'CORPORATE', 'GB', 'United Kingdom', 'Bicester', 51.903, -1.163,
     80, 'TIER_1', 1, 'PREMIUM',
     "Governing body for UK motorsport — 30,000 licence holders, 800 clubs. "
     "Official apparel licensing, marshal kit, event wear. motorsportuk.org"),

    ('Classic & Sports Car Show', 'EVENT', 'GB', 'United Kingdom', 'Birmingham', 52.452, -1.725,
     78, 'TIER_2', 1, 'PREMIUM',
     "UK's largest classic car show — NEC Birmingham. Affluent collector audience. "
     "Originals and DNA collections strong crossover with classic car ownership demographic. "
     "classicsportscarshow.co.uk"),

    ('Salon Privé', 'EVENT', 'GB', 'United Kingdom', 'Blenheim Palace', 51.842, -1.362,
     85, 'TIER_1', 1, 'LUXURY',
     "Ultra-exclusive luxury concours d'élégance at Blenheim Palace. "
     "Invitation-only, HNW audience, supercars and collector cars. "
     "Originals and DNA at top price points — right room for Henri Lloyd. salonpriveconcours.com"),

    ('Prodrive', 'CORPORATE', 'GB', 'United Kingdom', 'Banbury, Oxfordshire', 52.064, -1.339,
     82, 'TIER_1', 1, 'PREMIUM',
     "World-leading motorsport and advanced technology business. "
     "Aston Martin, Subaru WRC, hypercar programmes. Team kit, corporate wear. prodrive.com"),

    # ── SUPERCARS / PERFORMANCE DRIVING ─────────────────────────────────────────
    ('Porsche Experience Centre Silverstone', 'CORPORATE', 'GB', 'United Kingdom', 'Silverstone', 52.073, -1.017,
     82, 'TIER_1', 1, 'LUXURY',
     "Porsche's UK driving experience centre. Affluent customer base, gift retail, "
     "premium branded apparel. porsche.com/uk"),

    ('Ferrari Owners Club GB', 'CORPORATE', 'GB', 'United Kingdom', 'London', 51.507, -0.128,
     80, 'TIER_1', 1, 'LUXURY',
     "7,000+ Ferrari owners. Events, trackdays, social. "
     "DNA and Originals collections — affluent petrolhead lifestyle crossover. ferrariownersclub.co.uk"),

    ('Aston Martin Owners Club', 'CORPORATE', 'GB', 'United Kingdom', 'Drayton St Leonard', 51.659, -1.133,
     80, 'TIER_1', 1, 'LUXURY',
     "Oldest single-marque club in the world. Heritage, exclusivity, British. "
     "Strong DNA and Originals crossover — same customer as sailing. amoc.org"),

]


OUTLET_TYPE_MAP = {
    'CORPORATE': 'CORPORATE',
    'EVENT': 'EVENT',
}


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

        # Extract URL from notes if present
        import re
        url_match = re.search(r'([\w.-]+\.(com|co\.uk|net|org)[\w./\-]*)\s*$', notes.strip())
        website = ('https://' + url_match.group(1)) if url_match else None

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
             6, 9 if positioning == 'LUXURY' else 8,
             9 if tier == 'TIER_1' else 7, 7, notes[:200])
        )
        db.execute(
            "INSERT INTO commercial (id, org_id, positioning) VALUES (?,?,?)",
            (com_id, org_id, positioning)
        )
        if website:
            dig_id = 'atlas_DIG_' + uuid.uuid4().hex[:6].upper()
            db.execute(
                "INSERT OR IGNORE INTO digital (id, org_id, website) VALUES (?,?,?)",
                (dig_id, org_id, website)
            )
        inserted += 1
        print(f"  inserted: {name} ({outlet_type})")

    db.commit()
    db.close()
    print(f"\n{inserted} inserted, {skipped} skipped.")


if __name__ == '__main__':
    main()
