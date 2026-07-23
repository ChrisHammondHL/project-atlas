"""Import USA sailing prospects. Web research Jul 2026.

KEY FLAGS (verify in CRM before cold outreach):
- Team One Newport (RI): confirmed existing Henri Lloyd stockist per web search.
- Charleston Yachting (SC): confirmed Henri Lloyd stockist per web search.
May be active accounts not captured in the known customer list.

Channel assessment:
- West Marine: carries Helly Hansen but not Musto/HL; mass-market — brand dilution risk for core HL.
- REI: NOT viable (no sailing apparel category).
- Backcountry.com / EMS: NOT viable (no marine category).
- APS (Annapolis Performance Sailing) and Layline.com: BOTH CLOSED — genuine white space in US specialist online.
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

PROSPECTS = [
    # ── MARINE CHANDLERIES / SPECIALIST SAILING RETAILERS ───────────────────
    ('Team One Newport', 'MARINE_CHANDLER', 'US', 'United States', 'Newport', 41.490, -71.312, 92, 'TIER_1',
     "VERIFY CRM — confirmed Henri Lloyd stockist per search results. Newport RI = sailing capital of USA. Most important US sailing apparel door. teamonenewport.com"),
    ('Defender Marine', 'MARINE_CHANDLER', 'US', 'United States', 'Waterford', 41.356, -72.100, 85, 'TIER_1',
     "Major US online + retail marine specialist; 70+ years; 100,000+ SKUs; active sailing clothing section; CT Long Island Sound hub. defender.com"),
    ('Landfall Navigation', 'MARINE_CHANDLER', 'US', 'United States', 'Stamford', 41.053, -73.538, 85, 'TIER_1',
     "Confirmed Musto AND Helly Hansen stockist — HL is the visible premium gap. Offshore and bluewater sailing specialist in Stamford CT. landfallnav.com"),
    ('Fisheries Supply', 'MARINE_CHANDLER', 'US', 'United States', 'Seattle', 47.629, -122.346, 82, 'TIER_1',
     "West Coast anchor; confirmed Musto + HH stockist with explicit HL gap. PNW offshore and bluewater sailing community. fisheriesupply.com"),
    ('Charleston Yachting', 'MARINE_CHANDLER', 'US', 'United States', 'Charleston', 32.775, -79.936, 82, 'TIER_1',
     "VERIFY CRM — confirmed Henri Lloyd stockist per search results. Charleston SC is a major offshore racing hub (CCA Bermuda Race). charlestonyachting.com"),
    ('Bacon Sails & Marine Supply', 'MARINE_CHANDLER', 'US', 'United States', 'Annapolis', 38.979, -76.493, 80, 'TIER_1',
     "Annapolis MD institution; sailing clothing and equipment; Chesapeake Bay hub. baconsails.com"),
    ('West Marine Newport', 'MARINE_CHANDLER', 'US', 'United States', 'Newport', 41.493, -71.308, 70, 'TIER_2',
     "West Marine's flagship Newport store; carries HH; mass-market risk but Newport location means premium sailing footfall. westmarine.com"),
    ('Pineapple Sails', 'MARINE_CHANDLER', 'US', 'United States', 'Alameda', 37.769, -122.242, 78, 'TIER_1',
     "San Francisco Bay's only premium sailing apparel specialist; curated brand selection aligned with HL positioning; SF Bay offshore racing community. pineapple-sails.com"),
    ('Johnson Yacht Sales', 'MARINE_CHANDLER', 'US', 'United States', 'Annapolis', 38.981, -76.487, 72, 'TIER_2',
     "Annapolis chandlery and yacht equipment; Chesapeake Bay sailing hub; serves the serious cruising and racing community."),
    ('Manhattan Sailing School Shop', 'SAILING_SCHOOL', 'US', 'United States', 'New York City', 40.700, -74.019, 72, 'TIER_2',
     "NYC's largest sailing school with retail; Hudson River based; affluent urban recreational sailor demographic. manhattansailingschool.com"),
    ('Fawcett Boat Supplies', 'MARINE_CHANDLER', 'US', 'United States', 'Annapolis', 38.975, -76.490, 72, 'TIER_2',
     "Annapolis sailing specialist; carries premium sailing brands; serves the Chesapeake racing and cruising community. fawcettboat.com"),

    # ── PREMIUM OUTDOOR ─────────────────────────────────────────────────────
    ('Eastern Mountain Sports', 'OUTDOOR', 'US', 'United States', 'New York City', 40.713, -74.006, 68, 'TIER_2',
     "Premium outdoor chain with sailing-adjacent technical apparel; national footprint; best for HL coastal lifestyle range. ems.com"),

    # ── SAILING CLUBS ────────────────────────────────────────────────────────
    ('New York Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Newport', 41.488, -71.308, 92, 'TIER_1',
     "America's most prestigious sailing institution (est. 1844); Newport Harbour clubhouse; hosts New York Yacht Club Invitational and major offshore events. On-site ship store. nyyc.org"),
    ('Ida Lewis Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Newport', 41.490, -71.325, 82, 'TIER_1',
     "Newport's iconic lighthouse yacht club; elite membership; offshore racing tradition; Bermuda Race participants. ilyc.org"),
    ('Cruising Club of America', 'YACHT_CLUB', 'US', 'United States', 'Newport', 41.489, -71.310, 88, 'TIER_1',
     "Co-organiser Newport-Bermuda Race (biennial 635-mile offshore classic, 150–200 boats); most prestigious offshore sailing organisation in the US. Club kit and brand relationship opportunity. cruisingclub.org"),
    ('Storm Trysail Club', 'YACHT_CLUB', 'US', 'United States', 'New York', 40.750, -73.983, 82, 'TIER_1',
     "Elite offshore racing club (est. 1946); Mt. Desert Rock Race, Block Island Race Week; membership = serious offshore racers — exactly HL's technical customer. stormtrysail.org"),
    ('St. Francis Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'San Francisco', 37.803, -122.448, 85, 'TIER_1',
     "San Francisco Bay's most prestigious yacht club; 1,200+ members; hosts America's Cup defence activities; SF Bay offshore racing programme. stfyc.com"),
    ('Corinthian Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Tiburon', 37.878, -122.458, 78, 'TIER_1',
     "SF Bay's premier amateur racing club; Olympic programme; hosts major US Sailing championships. cych.org"),
    ('Chicago Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Chicago', 41.891, -87.613, 80, 'TIER_1',
     "Founded 1875; organises the famous Chicago-Mackinac Race (333 miles, largest freshwater race in world, 300+ entries). Club store serves an elite Midwest sailing demographic. chicagoyachtclub.org"),
    ('Annapolis Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Annapolis', 38.979, -76.490, 80, 'TIER_1',
     "Annapolis MD — the sailing capital of the US East Coast; major club at the heart of US offshore racing; hosts US Sailing Women's Championship. annapolisyachtclub.org"),
    ('Houston Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Shoreacres', 29.611, -95.010, 65, 'TIER_2',
     "Premier Texas sailing club on Galveston Bay; large affluent membership; gateway to Gulf of Mexico offshore racing. hyc.org"),
    ('California Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Los Angeles', 33.988, -118.446, 72, 'TIER_2',
     "LA's most prestigious sailing club; hosts TransPac Race (2,225-mile offshore classic to Hawaii, 60+ boats); affluent Southern California membership. californiayachtclub.org"),
    ('Balboa Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Corona del Mar', 33.597, -117.883, 68, 'TIER_2',
     "Newport Beach / Corona del Mar; large affluent OC membership; partner club for Transpac and Pacific Cup offshore races. balboayachtclub.com"),
    ('Seattle Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Seattle', 47.635, -122.315, 75, 'TIER_2',
     "Founded 1892; Pacific Northwest premier sailing club; hosts Swiftsure International Race; gateway to PNW offshore sailing community. seattleyachtclub.org"),

    # ── MARINAS / BOAT YARDS WITH RETAIL ────────────────────────────────────
    ('Hinckley Company', 'MARINA', 'US', 'United States', 'Southwest Harbor', 44.272, -68.323, 85, 'TIER_1',
     "America's most prestigious yacht builder and refit facility (Maine + 7 service yards). Affluent owner clientele; on-site retail/boutique opportunity at each yard. hinckleyyachts.com"),
    ('Safe Harbor Marinas', 'MARINA', 'US', 'United States', 'Houston', 29.760, -95.370, 80, 'TIER_1',
     "Largest marina group in the USA (100+ marinas from Maine to California). Corporate retail programme or franchise chandlery deal = national distribution in one partnership. safeharbormarina.com"),
    ('Suntex Marinas', 'MARINA', 'US', 'United States', 'Cleveland', 41.498, -81.694, 72, 'TIER_2',
     "2nd largest US marina group (50+ locations, East Coast + Great Lakes). Secondary marina group retail programme opportunity. suntexmarinas.com"),
    ('Newport Shipyard', 'MARINA', 'US', 'United States', 'Newport', 41.492, -71.316, 78, 'TIER_1',
     "Premium Newport RI boatyard; superyacht service; premium clientele; on-site chandlery catering to offshore racing owners. newportshipyard.com"),
    ('IGY Trident Marinas', 'MARINA', 'US', 'United States', 'Fort Lauderdale', 26.116, -80.109, 75, 'TIER_2',
     "IGY Trident is an existing HL customer (parent: IGY Marinas) — expand from current relationship to group-wide retail programme across their superyacht marinas. igymarinas.com"),

    # ── EVENTS ──────────────────────────────────────────────────────────────
    ('Newport Bermuda Race', 'EVENT', 'US', 'United States', 'Newport', 41.489, -71.309, 85, 'TIER_1',
     "Biennial 635-mile offshore race (CCA + RBYC); 150-200 boats; major apparel sponsor opportunity and official merchandise channel at Newport start. bermudarace.com"),
    ('Transpac Race', 'EVENT', 'US', 'United States', 'Los Angeles', 33.990, -118.444, 80, 'TIER_1',
     "Biennial 2,225-mile offshore classic LA-Honolulu (60+ boats); California Yacht Club organiser; premium offshore brand activation platform. transpacrace.com"),
    ('Chicago-Mackinac Race', 'EVENT', 'US', 'United States', 'Chicago', 41.891, -87.613, 78, 'TIER_1',
     "World's largest freshwater race (333 miles, 300+ entries); Chicago Yacht Club organiser; massive participation = high apparel demand around race week. chicagomackinac.com"),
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
    print("US TIER_1 prospects:")
    for r in db2.execute("""
        SELECT o.name, op.opportunity_score FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code = 'US' AND op.score_tier = 'TIER_1'
          AND o.data_quality = 'ENRICHED'
        ORDER BY op.opportunity_score DESC
    """).fetchall():
        print(f"  {r[0]} — {r[1]}")
    db2.close()


if __name__ == '__main__':
    main()
