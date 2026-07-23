"""Import Germany prospects into Atlas. Web research July 2026."""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # CHANDLERIES
    ('SVB Spezialversand GmbH', 'MARINE_CHANDLER', 'DE', 'Germany', 'Bremen', 53.079, 8.801, 90, 'TIER_1',
     "Europe's largest mail-order sailing/boat equipment company; 18,000m² warehouse; 16,000 SKUs; already stocks Musto. Single highest-priority account in Germany. svb24.com"),
    ('SVB Filiale Kiel', 'MARINE_CHANDLER', 'DE', 'Germany', 'Kiel', 54.323, 10.139, 82, 'TIER_1',
     "SVB's 1,000m² dedicated retail store in Kiel — largest stationary sailing equipment retailer on Baltic coast; 8,000+ products, 200+ brands. Separate activation from SVB HQ."),
    ('Yachtausrüstung Hamburg OHG', 'MARINE_CHANDLER', 'DE', 'Germany', 'Hamburg', 53.547, 9.999, 80, 'TIER_1',
     "Last ship's chandler on Hamburg's historic Sailing Mile; two floors of sailing clothing + technical equipment; prime HarbourCity/Elbe tourist footfall. yachtausruestung-hh.de"),
    ('Hanseatic Classic', 'MARINE_CHANDLER', 'DE', 'Germany', 'Hamburg', 53.544, 9.997, 80, 'TIER_1',
     "No.1 at Hamburg Harbour and Travemünde for maritime fashion and sailing/outdoor clothing since 1999 (heritage Carl Bollwitt est. 1933); two prime locations. hanseaticclassic.de"),
    ('Gründl Bootsimport GmbH', 'MARINE_CHANDLER', 'DE', 'Germany', 'Bönningstedt', 53.671, 9.917, 72, 'TIER_2',
     "700m² retail; 69 years in business; premium yacht dealership (Prestige, Jeanneau, Nauticat) + boat accessories + outdoor clothing. Affluent boat-owner base. gruendl.de"),
    ('MARITIM Bootszubehör GmbH', 'MARINE_CHANDLER', 'DE', 'Germany', 'Kiel', 54.323, 10.139, 68, 'TIER_2',
     "Kiel-based specialist; sailing clothing, boat accessories and shoes; Germany's sailing capital. maritim-bootszubehoer-kiel.de"),
    ('Flensburger Yacht-Service GmbH', 'MARINE_CHANDLER', 'DE', 'Germany', 'Flensburg', 54.792, 9.436, 78, 'TIER_1',
     "30 staff; founded 1970; Nautor Swan authorised service centre; fully-stocked chandlery; premium positioning; previously Pelle Petersen partner — strong apparel appetite. fys.de"),
    ('FOR-SAIL.de', 'MARINE_CHANDLER', 'DE', 'Germany', 'Münster', 51.961, 7.628, 62, 'TIER_3',
     "14+ years; carries Gill, Musto, Zhik — confirmed sailing apparel focus; NRW inland lake and canal sailors. for-sail.de"),
    ('Segel-Shop Boldt', 'MARINE_CHANDLER', 'DE', 'Germany', 'Stralsund', 54.314, 13.090, 60, 'TIER_3',
     "Baltic coast specialist near the harbour; boat accessories, sailing clothing; only notable sailing retail in Stralsund. boldt-segel-shop.de"),
    ('AquaEquip.de', 'MARINE_CHANDLER', 'DE', 'Germany', 'Germany', 51.165, 10.451, 60, 'TIER_3',
     "Dedicated German online retailer for sailing clothing and boat accessories; serves nationwide. aquaequip.de"),
    ('Hanseheld.de', 'MARINE_CHANDLER', 'DE', 'Germany', 'Germany', 51.165, 10.451, 62, 'TIER_3',
     "Specialist online maritime fashion and sailing clothing; brand positioning compatible with HL lifestyle range. hanseheld.de"),
    ('Segelservice.com', 'MARINE_CHANDLER', 'DE', 'Germany', 'Übersee', 47.836, 12.445, 60, 'TIER_3',
     "Bavaria-based sailing service and chandlery at Chiemsee; serves southern Bavaria lake sailing community. segelservice.com"),

    # OUTDOOR RETAILERS
    ('Globetrotter Ausrüstung', 'OUTDOOR', 'DE', 'Germany', 'Hamburg', 53.550, 9.993, 80, 'TIER_1',
     "Founded Hamburg 1979; 35,000 products, 400+ brands; 4,000m² flagship 5 floors; 22 stores nationally; strong sailing/water sports section. Part of Fenix Outdoor Group. globetrotter.de"),
    ('Sport Scheck GmbH', 'OUTDOOR', 'DE', 'Germany', 'Munich', 48.137, 11.576, 75, 'TIER_2',
     "Major national sporting goods chain; dedicated sailing departments; stores in Hamburg, Munich, Cologne, Konstanz. 34+ stores nationally. sportscheck.com"),
    ('Bergzeit GmbH', 'OUTDOOR', 'DE', 'Germany', 'Holzkirchen', 47.878, 11.702, 70, 'TIER_2',
     "22 years; 500+ premium outdoor brands; Bavaria-focused near Munich/lakes; two stores near Starnberger See — natural fit for HL technical and lifestyle among affluent Munich demographic. bergzeit.de"),

    # SAILING CLUBS — Hamburg
    ('Norddeutscher Regatta Verein (NRV)', 'YACHT_CLUB', 'DE', 'Germany', 'Hamburg', 53.569, 10.027, 85, 'TIER_1',
     "Founded 1868; ~2,000 members; co-organiser Kiel Week (world's largest sailing regatta); Außenalster clubhouse; extremely high-profile affluent membership. HL visibility at Kiel Week via NRV = transformational. nrv.de"),
    ('Hamburger Segel-Club (HSC)', 'YACHT_CLUB', 'DE', 'Germany', 'Hamburg', 53.571, 10.028, 75, 'TIER_2',
     "Founded 1892; largest harbour on Außenalster (178 berths); strong racing tradition; upper-income Hamburg membership. hamburger-segel-club.de"),

    # SAILING CLUBS — Kiel
    ('Kieler Yacht-Club (KYC)', 'YACHT_CLUB', 'DE', 'Germany', 'Kiel', 54.335, 10.150, 82, 'TIER_1',
     "Founded 1887; ~1,500 members; Germany's most prestigious sailing address; hosts Kiel Week. Note: exclusive Musto/KYC co-branded collection exists — position HL as lifestyle complement or post-Musto alternative. kyc.de"),

    # SAILING CLUBS — Schleswig-Holstein coast
    ('Segelclub Eckernförde (SCE)', 'YACHT_CLUB', 'DE', 'Germany', 'Eckernförde', 54.472, 9.836, 68, 'TIER_2',
     "One of the largest clubs on German Baltic coast; 700+ members; 320+ water berths; active sailing population. segelclub-eckernfoerde.de"),
    ('Lister Yacht-Club Sylt', 'YACHT_CLUB', 'DE', 'Germany', 'List', 55.018, 8.437, 75, 'TIER_2',
     "Premium island location; Sylt is Germany's most exclusive coastal resort; membership among highest net-worth in Germany. Ideal for HL lifestyle range placement."),
    ('Flensborg Yacht Club', 'YACHT_CLUB', 'DE', 'Germany', 'Flensburg', 54.792, 9.436, 62, 'TIER_3',
     "Active regatta club at Flensburg Fjord; gateway to Danish sailing community. flensborg-yacht-club.de"),

    # SAILING CLUBS — Baltic / Mecklenburg
    ('Mecklenburgischer Yachtclub Rostock (MYCR)', 'YACHT_CLUB', 'DE', 'Germany', 'Rostock', 54.090, 12.140, 68, 'TIER_2',
     "Founded 1884; one of Germany's oldest yacht clubs; manages marina; prominent in Baltic racing scene. mycr.de"),
    ('Rostocker Yachtclub (ROYC)', 'YACHT_CLUB', 'DE', 'Germany', 'Rostock', 54.089, 12.138, 62, 'TIER_3',
     "Sailing tradition since 1905; vibrant community and racing; second major club in Rostock. royc.de"),
    ('Yacht Club Strelasund', 'YACHT_CLUB', 'DE', 'Germany', 'Stralsund', 54.310, 13.085, 60, 'TIER_3',
     "Located on Dänholm island between Stralsund and Rügen; growing sailing hub; premium Hanseatic city."),
    ('Fürstlicher Yachtclub Putbus', 'YACHT_CLUB', 'DE', 'Germany', 'Putbus', 54.347, 13.479, 62, 'TIER_3',
     "Prestigious historic club on Rügen island; affluent tourist and second-home sailing demographic. 'Fürstlicher' (Princely) heritage — premium positioning."),

    # SAILING CLUBS — Bavaria (Starnberger See / Ammersee / Chiemsee)
    ('Bayerischer Yacht-Club (BYC)', 'YACHT_CLUB', 'DE', 'Germany', 'Starnberg', 47.999, 11.341, 78, 'TIER_1',
     "Largest and oldest yacht club in southern Germany; 1,000+ members; founded 1888; Munich professional/executive membership — very high purchasing power for HL lifestyle range. Note: Marinepool partnership exists. byc.de"),
    ('Münchner Yacht-Club (MYC)', 'YACHT_CLUB', 'DE', 'Germany', 'Starnberg', 47.997, 11.339, 75, 'TIER_2',
     "700+ members; 111+ years; active racing at national level (Bundesliga sailing); organises Starnbergsee Classics. Strong lifestyle purchasing behaviour. myc.de"),
    ('Deutscher Touring Yacht-Club (DTYC)', 'YACHT_CLUB', 'DE', 'Germany', 'Tutzing', 47.905, 11.276, 78, 'TIER_1',
     "Founded 1909; 720 members; 8 Olympic qualifications; German champion sailing club 2015/16; Sailing Champions League 2016 winner. Elite performance DNA — perfectly aligned with HL technical range. dtyc.de"),
    ('Herrschinger Segelclub Ammersee', 'YACHT_CLUB', 'DE', 'Germany', 'Herrsching', 47.995, 11.175, 62, 'TIER_3',
     "Principal sailing club on Ammersee; active regatta programme; Munich-commuter demographic. herrschinger-segelclub.de"),
    ('Segel-Club Breitbrunn-Chiemsee (SCBC)', 'YACHT_CLUB', 'DE', 'Germany', 'Breitbrunn', 47.887, 12.382, 62, 'TIER_3',
     "Est. 1978; Bavaria's largest lake (Chiemsee); strong local sailing scene; Munich day-trip demographic. scbc.de"),

    # SAILING CLUBS — Bodensee
    ('Bodensee-Yacht-Club Überlingen (BYCÜ)', 'YACHT_CLUB', 'DE', 'Germany', 'Überlingen', 47.769, 9.153, 72, 'TIER_2',
     "Oldest sailing club in Baden-Württemberg; ~700 members; 110 years; affluent cross-border demographic (Germany/Switzerland/Austria). bycue.de"),
    ('Lindauer Segler-Club (LSC)', 'YACHT_CLUB', 'DE', 'Germany', 'Lindau', 47.547, 9.682, 68, 'TIER_2',
     "Historic Bavarian island town at eastern end of Lake Constance; owns club yacht BODAN (since 1937); J/70 training fleet; premium lake town with tourism. lsc.de"),
    ('Yachtclub Ludwigshafen Bodensee (YLB)', 'YACHT_CLUB', 'DE', 'Germany', 'Ludwigshafen am Bodensee', 47.762, 9.175, 62, 'TIER_3',
     "Active regatta club in Überlingen bay area; organises regular Bodensee regattas. ylb.de"),

    # MARINAS
    ('Sonwik Yacht Harbour', 'MARINA', 'DE', 'Germany', 'Flensburg', 54.799, 9.454, 80, 'TIER_1',
     "4-star IMCI-certified marina; 400+ berths; 300m² dedicated chandlery for clothing and equipment; Flensburg Fjord gateway. Highest-priority marina retail site in Germany. transeuropemarinas.com"),
    ('Marina Yachtzentrum Greifswald', 'MARINA', 'DE', 'Germany', 'Greifswald', 54.095, 13.382, 62, 'TIER_3',
     "City-centre Greifswald marina; sailmaking and chandlery on site; gateway for Rügen and Pomeranian coast. marina-yachtzentrum.de"),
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
    print("TIER_1 Germany prospects:")
    rows = db2.execute("""
        SELECT o.name, op.opportunity_score FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code = 'DE' AND op.score_tier = 'TIER_1'
        ORDER BY op.opportunity_score DESC
    """).fetchall()
    for r in rows:
        print(f"  {r[0]} — {r[1]}")
    db2.close()


if __name__ == '__main__':
    main()
