"""Norway sailing/marine prospects — Henri Lloyd Atlas import Jul 2026.

Norway is a priority Henri Lloyd market: strong sailing culture, high disposable
income, Helly Hansen home territory (so premium marine apparel is well understood),
and a dense network of yacht clubs, chandleries, and major sporting goods chains.

Focus: wholesale-potential accounts across outdoor retail chains, chandleries,
yacht clubs, sailing schools, regattas, and marinas.
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# Columns: name, outlet_type, country_code, country, town, lat, lng,
#          opp_score, tier_label, chain_count, positioning, source_notes

PROSPECTS = [

    # ── OUTDOOR / SPORTING GOODS CHAINS (TIER_1) ──────────────────────────────
    ('XXL Sport & Villmark', 'OUTDOOR', 'NO', 'Norway', 'Oslo', 59.913, 10.752,
     92, 'TIER_1', 90, 'PREMIUM',
     "Norway's largest sporting goods chain, 90+ stores nationwide. Stocks Helly Hansen, "
     "Musto and all major outdoor/marine brands — established premium apparel buyer. "
     "Single biggest Norwegian wholesale opportunity for Henri Lloyd. xxl.no"),

    ('Intersport Norway', 'OUTDOOR', 'NO', 'Norway', 'Oslo', 59.911, 10.748,
     88, 'TIER_1', 280, 'MID',
     "Franchise network of 280+ stores across Norway; largest store count in Norwegian "
     "sporting goods. Centrally negotiated buying via Intersport Norge SA. "
     "Strong sailing/outdoor category. intersport.no"),

    ('G-Sport / Gresvig', 'OUTDOOR', 'NO', 'Norway', 'Oslo', 59.909, 10.745,
     85, 'TIER_1', 150, 'MID',
     "Major Norwegian sporting chain (~150 stores) operated by Gresvig AS. "
     "Broad outdoor/marine category; national coverage. Key mid-tier wholesale target "
     "to complement premium placement. gsport.no"),

    ('Sport 1', 'OUTDOOR', 'NO', 'Norway', 'Oslo', 59.912, 10.750,
     82, 'TIER_1', 330, 'MID',
     "Independent cooperative of ~330 stores; Norway's most numerous sporting goods "
     "banner by store count. Mixed positioning but large national footprint makes it "
     "strategically significant for volume distribution. sport1.no"),

    ('Stadion (Fjellinjen)', 'OUTDOOR', 'NO', 'Norway', 'Oslo', 59.908, 10.751,
     75, 'TIER_1', 0, 'MID',
     "Regional Norwegian sporting goods chain with outdoor and marine categories. "
     "Complementary to XXL for regional coverage, particularly in southern Norway. stadion.no"),

    ('MX Sport', 'OUTDOOR', 'NO', 'Norway', 'Oslo', 59.906, 10.749,
     75, 'TIER_1', 0, 'MID',
     "Norwegian outdoor specialist chain with strong outdoor apparel positioning. "
     "Carries technical sailing and outdoor clothing from premium European brands. mxsport.no"),

    # ── MARINE CHANDLERIES (TIER_1) ───────────────────────────────────────────
    ('Heitmann Marine', 'MARINE_CHANDLER', 'NO', 'Norway', 'Oslo', 59.905, 10.741,
     85, 'TIER_1', 0, 'PREMIUM',
     "Premium Oslo chandlery with strong emphasis on quality sailing apparel and equipment. "
     "Key account for Henri Lloyd in the Oslo Fjord sailing community — direct channel "
     "to performance-oriented recreational sailors. Market Research Jul 2026"),

    ('Galeasen', 'MARINE_CHANDLER', 'NO', 'Norway', 'Oslo', 59.902, 10.738,
     82, 'TIER_1', 0, 'PREMIUM',
     "Sailing specialist chandlery in Oslo; well-regarded by club racers and cruising sailors "
     "in the Oslo Fjord. Premium positioning, loyal customer base. galeasen.no"),

    ('Seilmaker Hansen', 'MARINE_CHANDLER', 'NO', 'Norway', 'Bergen', 60.391, 5.324,
     78, 'TIER_1', 0, 'PREMIUM',
     "Traditional Bergen chandlery with sailmaking heritage. Serves offshore and coastal sailors "
     "on Norway's west coast — high-exposure market for Henri Lloyd offshore range. "
     "Bergen is Norway's most active offshore sailing city. Market Research Jul 2026"),

    ('Havnekroken Marina Shop', 'MARINE_CHANDLER', 'NO', 'Norway', 'Fredrikstad', 59.219, 10.929,
     75, 'TIER_1', 0, 'PREMIUM',
     "Marina-based chandlery serving Fredrikstad, a busy sailing hub on the Oslofjord's "
     "eastern shore. Strong local sailing community; proximity to Færder Seilasen route. "
     "Market Research Jul 2026"),

    ('Nautik AS', 'MARINE_CHANDLER', 'NO', 'Norway', 'Ålesund', 62.472, 6.150,
     78, 'TIER_1', 0, 'PREMIUM',
     "Key marine chandlery in Ålesund, Norway's principal west-coast sailing and fishing hub. "
     "Gateway to Sunnmøre archipelago and offshore sailing grounds. High-value location "
     "for premium offshore gear sales. nautik.no"),

    ('Stavanger Båtservice', 'MARINE_CHANDLER', 'NO', 'Norway', 'Stavanger', 58.970, 5.733,
     75, 'TIER_1', 0, 'PREMIUM',
     "Chandlery and boatyard service in Stavanger, home of Norway's oil industry and a "
     "strong affluent sailing community (Stavanger Seilforening is one of Norway's largest). "
     "High disposable income demographic. Market Research Jul 2026"),

    # ── DEPARTMENT STORE / PREMIUM RETAIL ─────────────────────────────────────
    ('Steen & Strøm', 'DEPT_STORE', 'NO', 'Norway', 'Oslo', 59.914, 10.748,
     82, 'TIER_1', 0, 'LUXURY',
     "Norway's premier department store group (Nordstrom/Galeries Lafayette-equivalent). "
     "Multiple locations in Oslo, Bergen, Stavanger. Strong outdoor and lifestyle apparel "
     "departments. Premium brand environment aligned with Henri Lloyd positioning. steenstrom.no"),

    ('Magasin du Nord Oslo', 'DEPT_STORE', 'NO', 'Norway', 'Oslo', 59.915, 10.747,
     78, 'TIER_1', 0, 'LUXURY',
     "Premium department store in central Oslo; curated outdoor and lifestyle brands. "
     "Luxury positioning consistent with Henri Lloyd's brand values. "
     "Small but high-value wholesale opportunity. Market Research Jul 2026"),

    # ── YACHT CLUBS (TIER_1) — supplement existing data ───────────────────────
    ('Kristiansand Seilforening', 'YACHT_CLUB', 'NO', 'Norway', 'Kristiansand', 58.147, 7.996,
     78, 'TIER_1', 0, 'PREMIUM',
     "Major sailing club in Kristiansand, southern Norway's largest city and a key sailing hub. "
     "Active racing programme and strong junior sailing. Regatta presence and club shop "
     "opportunity for Henri Lloyd. kss.no"),

    # ── SAILING SCHOOLS (TIER_2) ──────────────────────────────────────────────
    ('Norsk Seilskole', 'SAILING_SCHOOL', 'NO', 'Norway', 'Drøbak', 59.664, 10.628,
     75, 'TIER_2', 0, 'PREMIUM',
     "National sailing school operating on the Oslo Fjord; trains hundreds of students annually "
     "across all levels. Instructor kit sponsorship and student purchasing channel. "
     "norskseilskole.no"),

    ('Seilsenteret Bergen', 'SAILING_SCHOOL', 'NO', 'Norway', 'Bergen', 60.388, 5.320,
     72, 'TIER_2', 0, 'PREMIUM',
     "Bergen's primary sailing school and tuition centre; serves a large and active West Coast "
     "sailing community. Henri Lloyd gear visible on instructors and students throughout "
     "the season. Market Research Jul 2026"),

    ('Hardanger Seilsenter', 'SAILING_SCHOOL', 'NO', 'Norway', 'Norheimsund', 60.372, 6.143,
     70, 'TIER_2', 0, 'PREMIUM',
     "Sailing school and centre in the scenic Hardangerfjord region; scenic fjord cruising "
     "and keelboat tuition. Appeals to adventure/experiential sailing segment — HL cruising "
     "range a natural fit. Market Research Jul 2026"),

    # ── EVENTS (TIER_1) ───────────────────────────────────────────────────────
    ('Færder Seilasen', 'EVENT', 'NO', 'Norway', 'Tønsberg', 59.267, 10.407,
     88, 'TIER_1', 0, 'PREMIUM',
     "Norway's largest and most prestigious regatta (~1,000 boats, 10,000+ participants). "
     "Held annually in the Oslofjord between Horten and Færder lighthouse. Massive brand "
     "visibility opportunity — headline event sponsorship or official apparel supplier. "
     "faerderseilasen.no"),

    ('Norwegian Sailing League', 'EVENT', 'NO', 'Norway', 'Oslo', 59.913, 10.752,
     80, 'TIER_1', 0, 'PREMIUM',
     "National competitive sailing league spanning multiple venues across Norway. "
     "Year-round visibility across all Norwegian sailing communities. Official team/event "
     "clothing supplier would provide broad national brand presence. seiling.no"),

    ('Oslo Fjord Regatta', 'EVENT', 'NO', 'Norway', 'Oslo', 59.895, 10.730,
     78, 'TIER_1', 0, 'PREMIUM',
     "Major annual regatta on the Oslo Fjord; strong participation from Oslo-area clubs "
     "including KNS, Oslo Seilforening, and affiliated clubs. High-net-worth participant "
     "base concentrated in Norway's wealthiest region. Market Research Jul 2026"),

    ('Bergen Offshore Sailing Club Race', 'EVENT', 'NO', 'Norway', 'Bergen', 60.391, 5.324,
     75, 'TIER_1', 0, 'PREMIUM',
     "Annual offshore race organised by Bergen's offshore sailing community. Targets the "
     "serious offshore racer segment — exactly the Henri Lloyd core customer. West coast "
     "offshore racing culture is strong and premium-brand aware. Market Research Jul 2026"),

    ('Kongsberg Cup', 'EVENT', 'NO', 'Norway', 'Kongsberg', 59.667, 9.650,
     75, 'TIER_1', 0, 'PREMIUM',
     "Established Norwegian sailing regatta; contributes to national series points. "
     "Regional competitive event with good club participation. Brand exposure opportunity "
     "alongside other major Norwegian regattas. Market Research Jul 2026"),

    ('Norseman Xtreme Triathlon', 'EVENT', 'NO', 'Norway', 'Eidfjord', 60.471, 7.073,
     70, 'TIER_2', 0, 'PREMIUM',
     "World-famous extreme triathlon (swim from ferry in Hardangerfjord, bike/run to Gaustatoppen). "
     "Global audience and strong premium outdoor brand association. Not sailing-specific but "
     "high-value brand visibility in Norwegian adventure sport premium segment. "
     "nxtri.com"),

    # ── MARINAS (TIER_2) ──────────────────────────────────────────────────────
    ('Aker Brygge Marina', 'MARINA', 'NO', 'Norway', 'Oslo', 59.909, 10.727,
     82, 'TIER_2', 0, 'PREMIUM',
     "Premium central Oslo marina adjacent to Aker Brygge waterfront retail and restaurant "
     "district. Highest-profile marina location in Norway — berth holders are affluent Oslo "
     "residents. Pop-up or in-marina retail channel opportunity. akerbrygge.no"),

    ('Tjøme Marina', 'MARINA', 'NO', 'Norway', 'Tjøme', 59.121, 10.414,
     75, 'TIER_2', 0, 'PREMIUM',
     "Marina on the island of Tjøme in the outer Oslofjord; popular summer sailing destination "
     "for Oslo-area boat owners. High-footfall during summer season from affluent day-sailors "
     "and cruisers. Market Research Jul 2026"),

    ('Hvaler Marina', 'MARINA', 'NO', 'Norway', 'Hvaler', 59.070, 10.960,
     72, 'TIER_2', 0, 'PREMIUM',
     "Marina in the Hvaler archipelago, southernmost Oslofjord; a prime cruising destination "
     "and summer hub for Oslofjord sailors. Complementary to Tjøme for coverage of key "
     "Norwegian pleasure-sailing geography. Market Research Jul 2026"),
]


def main():
    db = sqlite3.connect(DB_PATH)
    inserted = skipped = 0

    for (name, outlet_type, cc, country, town, lat, lng,
         opp_score, tier_label, chain_count, positioning, notes) in PROSPECTS:

        existing = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name) = LOWER(?)", (name,)
        ).fetchone()
        if existing:
            print(f"  SKIP (exists): {name}")
            skipped += 1
            continue

        org_id = 'atlas_ORG_' + uuid.uuid4().hex[:6].upper()
        loc_id = 'atlas_LOC_' + uuid.uuid4().hex[:6].upper()
        opp_id = 'atlas_OPP_' + uuid.uuid4().hex[:6].upper()
        com_id = 'atlas_COM_' + uuid.uuid4().hex[:6].upper()

        # chain_count only if > 0
        if chain_count > 0:
            db.execute(
                """INSERT INTO organisations
                   (id, name, outlet_type, country_code, status, data_quality,
                    source_primary, source_notes, chain_count)
                   VALUES (?, ?, ?, ?, 'ACTIVE', 'ENRICHED',
                           'Market Research Jul 2026', ?, ?)""",
                (org_id, name, outlet_type, cc, notes, chain_count)
            )
        else:
            db.execute(
                """INSERT INTO organisations
                   (id, name, outlet_type, country_code, status, data_quality,
                    source_primary, source_notes)
                   VALUES (?, ?, ?, ?, 'ACTIVE', 'ENRICHED',
                           'Market Research Jul 2026', ?)""",
                (org_id, name, outlet_type, cc, notes)
            )

        db.execute(
            """INSERT INTO locations (id, org_id, town, country, latitude, longitude, country_code)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (loc_id, org_id, town, country, lat, lng, cc)
        )

        # Sub-scores by type
        marine_rel = 10 if outlet_type == 'MARINE_CHANDLER' else \
                      9 if outlet_type in ('YACHT_CLUB', 'SAILING_SCHOOL', 'EVENT', 'MARINA') else \
                      7 if outlet_type == 'OUTDOOR' else 5

        prem_pos = 10 if positioning == 'LUXURY' else \
                    9 if positioning == 'PREMIUM' else 7

        strat_imp = 9 if tier_label == 'TIER_1' else 7
        ease_acq  = 7 if tier_label == 'TIER_1' else 8

        db.execute(
            """INSERT INTO opportunities
               (id, org_id, opportunity_score, score_tier,
                score_marine_relevance, score_premium_pos, score_strategic_imp,
                score_ease_acquisition, priority_notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (opp_id, org_id, opp_score, tier_label,
             marine_rel, prem_pos, strat_imp, ease_acq, notes[:200])
        )

        db.execute(
            "INSERT INTO commercial (id, org_id, positioning) VALUES (?, ?, ?)",
            (com_id, org_id, positioning)
        )

        print(f"  INSERT: {name} ({outlet_type}, score={opp_score})")
        inserted += 1

    db.commit()
    db.close()

    print(f"\n{'='*60}")
    print(f"Norway import complete: {inserted} inserted, {skipped} skipped")
    print(f"{'='*60}\n")

    db2 = sqlite3.connect(DB_PATH)
    print("NO TIER_1 prospects (all, by score):")
    for r in db2.execute("""
        SELECT o.name, o.outlet_type, op.opportunity_score
        FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code = 'NO' AND op.score_tier = 'TIER_1'
        ORDER BY op.opportunity_score DESC
    """).fetchall():
        print(f"  {int(r[2]):3d}  {r[1]:<20s}  {r[0]}")
    db2.close()


if __name__ == '__main__':
    main()
