"""
Import major marina groups and missing premium marinas as strategic prospects.
Covers UK marina groups (MDL, Premier, Quay, etc.) + key Scandi/Italian marinas.
"""

import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# (name, outlet_type, country_code, country, town, lat, lng, opp_score, tier, notes)
MARINA_GROUPS = [

    # ── UK MARINA GROUPS (HQ / group accounts) ──────────────────────────────
    (
        'MDL Marinas Group HQ',
        'MARINA', 'GB', 'England', 'Southampton', 50.897, -1.404,
        85, 'TIER_1',
        'UK\'s largest marina group — 20 marinas, 7,000+ berths. Solent-heavy. '
        'Group deal = Henri Lloyd in every MDL chandlery/shop. KEY STRATEGIC ACCOUNT.'
    ),
    (
        'Premier Marinas Group HQ',
        'MARINA', 'GB', 'England', 'Brighton', 50.814, -0.103,
        85, 'TIER_1',
        '8 marinas across South coast + East (Brighton, Gosport, Chichester, Swanwick, '
        'Eastbourne, Noss on Dart, Falmouth, Chatham). Group B2B = one buyer, 8 sites.'
    ),
    (
        'Quay Marinas Group HQ',
        'MARINA', 'GB', 'England', 'Ipswich', 52.057, 1.155,
        75, 'TIER_2',
        '5 marinas: Ipswich (Woolverstone, Levington, Fox\'s), Suffolk Yacht Harbour, Tollesbury. '
        'Strong East Anglia presence. Racing/cruising sailors — good HL fit.'
    ),
    (
        'Pelagian Marina Group HQ',
        'MARINA', 'GB', 'England', 'Fareham', 50.852, -1.176,
        75, 'TIER_2',
        'Swanwick Marina, Port Hamble Marina, Mercury Yacht Harbour — all Hamble River. '
        'Hamble is the highest-density racing sailor location in the UK.'
    ),
    (
        'Fairways Marine Group HQ',
        'MARINA', 'GB', 'England', 'Milford Haven', 51.710, -5.040,
        65, 'TIER_2',
        'Wales marina group — Neyland Yacht Haven, Milford Haven. Covers Welsh cruising market.'
    ),
    (
        'Cove Sailing Association / Clyde Marinas',
        'MARINA', 'GB', 'Scotland', 'Inverkip', 55.904, -4.873,
        65, 'TIER_2',
        'Kip Marina + Largs Yacht Haven group. Gateway to Clyde sailing — largest Scottish '
        'marina cluster. Strong offshore racing and cruising community.'
    ),
    (
        'Associated British Ports (Marina Division)',
        'MARINA', 'GB', 'England', 'London', 51.507, -0.128,
        70, 'TIER_2',
        'ABP operates marinas at Troon, Fowey and others. Port authority with marina retail '
        'concessions. Worth approaching as group for licensed/wholesale deal.'
    ),
    (
        'Crown Estate Marine (Licensing)',
        'MARINA', 'GB', 'England', 'London', 51.507, -0.128,
        60, 'TIER_3',
        'Crown Estate manages seabed licences — not direct retail. Note only: policy affects '
        'all UK marina retail concessions. Relationship useful for regulatory intelligence.'
    ),

    # ── KEY INDIVIDUAL UK MARINAS NOT YET IN DB ─────────────────────────────
    (
        'Hamble Point Marina',
        'MARINA', 'GB', 'England', 'Hamble', 50.854, -1.313,
        80, 'TIER_1',
        'Premier Marinas site on the Hamble. Highest concentration of racing yachts in UK. '
        'Strong HL demographic. Chandlery on site. PRIORITY VISIT.'
    ),
    (
        'Port Hamble Marina',
        'MARINA', 'GB', 'England', 'Hamble', 50.857, -1.318,
        80, 'TIER_1',
        'Pelagian group, Hamble River. Adjacent to Hamble Point — both should stock HL. '
        'Admiral HQ nearby, strong brand-awareness area.'
    ),
    (
        'Mercury Yacht Harbour',
        'MARINA', 'GB', 'England', 'Hamble', 50.861, -1.316,
        78, 'TIER_1',
        'Third Hamble River marina (Pelagian). Racing and offshore cruising sailors. '
        'Part of group deal with Port Hamble if approached together.'
    ),
    (
        'Swanwick Marina',
        'MARINA', 'GB', 'England', 'Southampton', 50.888, -1.272,
        75, 'TIER_2',
        'Pelagian group, River Hamble. 400+ berths. Active race programme. Good HL profile.'
    ),
    (
        'Lymington Yacht Haven',
        'MARINA', 'GB', 'England', 'Lymington', 50.763, -1.528,
        82, 'TIER_1',
        'Premier Solent location. Ferries to Yarmouth IoW. Affluent cruising sailors, '
        'strong racing scene. Chandlery/retail already on site. HIGH PRIORITY.'
    ),
    (
        'Berthon Lymington Marina',
        'MARINA', 'GB', 'England', 'Lymington', 50.762, -1.533,
        78, 'TIER_1',
        'Historic Berthon boatyard/marina. Premium clientele. Berthon also brokers — '
        'retail and brokerage clients overlap perfectly with HL buyer profile.'
    ),
    (
        'Cowes Yacht Haven',
        'MARINA', 'GB', 'England', 'Cowes', 50.759, -1.301,
        85, 'TIER_1',
        'HQ of UK offshore racing. Cowes Week host marina. Retail in the haven itself. '
        'ONE OF THE MOST IMPORTANT UK MARINA ACCOUNTS — must stock HL during Cowes Week.'
    ),
    (
        'East Cowes Marina',
        'MARINA', 'GB', 'England', 'East Cowes', 50.762, -1.291,
        72, 'TIER_2',
        'Island Harbour / East Cowes — secondary IoW marina. Worth grouping with '
        'Cowes Yacht Haven in a single IoW visit.'
    ),
    (
        'Haslar Marina',
        'MARINA', 'GB', 'England', 'Gosport', 50.793, -1.126,
        78, 'TIER_1',
        'MDL marina, largest in UK (600 berths). Gosport, opposite Portsmouth. '
        'Significant chandlery. Strong racing/offshore sailor base.'
    ),
    (
        'Ocean Village Marina',
        'MARINA', 'GB', 'England', 'Southampton', 50.897, -1.390,
        75, 'TIER_2',
        'Southampton city marina with retail units. Lifestyle demographic. '
        'HL lifestyle range suits the mixed retail/berth environment.'
    ),
    (
        'Port Solent Marina',
        'MARINA', 'GB', 'England', 'Portsmouth', 50.849, -1.073,
        70, 'TIER_2',
        'MDL. Large retail village within marina complex. Mixed sailing/lifestyle audience. '
        'HL apparel alongside existing retailers possible.'
    ),
    (
        'Chichester Marina',
        'MARINA', 'GB', 'England', 'Chichester', 50.817, -0.879,
        78, 'TIER_1',
        'Premier Marinas. One of South coast\'s busiest. Chichester Harbour is premium '
        'sailing territory. Chandlery on site. High HL demographic match.'
    ),
    (
        'Brighton Marina',
        'MARINA', 'GB', 'England', 'Brighton', 50.812, -0.101,
        72, 'TIER_2',
        'Premier Marinas HQ location. Large retail complex within marina. '
        'High footfall, mixed demographic but good premium potential.'
    ),
    (
        'Suffolk Yacht Harbour',
        'MARINA', 'GB', 'England', 'Levington', 51.985, 1.259,
        72, 'TIER_2',
        'Quay Marinas. Premier East Anglia offshore racing base. Ipswich to Harwich '
        'offshore circuit. Very strong racing sailor demographic.'
    ),
    (
        'Fox\'s Marina Ipswich',
        'MARINA', 'GB', 'England', 'Ipswich', 52.033, 1.153,
        70, 'TIER_2',
        'Quay Marinas. Large East Anglia marina with chandlery. Round the Island / '
        'offshore racers — active race programme.'
    ),
    (
        'Kip Marina',
        'MARINA', 'GB', 'Scotland', 'Inverkip', 55.904, -4.874,
        72, 'TIER_2',
        'Scotland\'s largest marina. Gateway to Clyde. RORC races, Round Britain. '
        'Key account for Scottish offshore racing sailors.'
    ),
    (
        'Largs Yacht Haven',
        'MARINA', 'GB', 'Scotland', 'Largs', 55.790, -4.870,
        70, 'TIER_2',
        'Major Clyde marina. Chandlery, brokerage, boatyard. Strong cruising sailor base. '
        'Approached with Kip as Clyde marina cluster.'
    ),
    (
        'Peel Ports / Clydeport Marinas',
        'MARINA', 'GB', 'Scotland', 'Glasgow', 55.858, -4.290,
        65, 'TIER_2',
        'Peel Ports operates commercial and leisure berths on the Clyde. '
        'Less pure retail play but worth contact for events/sponsorship.'
    ),
    (
        'Dartmouth Boat Float',
        'MARINA', 'GB', 'England', 'Dartmouth', 50.351, -3.578,
        68, 'TIER_2',
        'Dartmouth — Royal Regatta host town. Premium South West cruising area. '
        'RNSA and Royal Dart nearby. Dartmouth is a high-value seasonal market.'
    ),
    (
        'Torquay Marina',
        'MARINA', 'GB', 'England', 'Torquay', 50.459, -3.527,
        65, 'TIER_2',
        'Premier Marinas. Large SW marina. Torbay Week racing. Mixed demographic '
        'but good volume opportunity.'
    ),
    (
        'Falmouth Marina',
        'MARINA', 'GB', 'England', 'Falmouth', 50.152, -5.052,
        72, 'TIER_2',
        'Premier Marinas. Key SW hub — ARC rally stopover, RORC Fastnet finish nearby. '
        'Year-round offshore sailors passing through. Good HL opportunity.'
    ),
    (
        'Plymouth Yacht Haven',
        'MARINA', 'GB', 'England', 'Plymouth', 50.362, -4.135,
        72, 'TIER_2',
        'Key South West racing/cruising hub. Fastnet Race start (was), Transat, '
        'ARC departures. Highly active offshore sailor demographic.'
    ),
    (
        'Ipswich Haven Marina (ABP)',
        'MARINA', 'GB', 'England', 'Ipswich', 52.057, 1.155,
        68, 'TIER_2',
        'ABP-operated marina in Ipswich Wet Dock. East Anglia cruising/racing. '
        'Alongside Fox\'s and Woolverstone covers Orwell river cluster.'
    ),
    (
        'Woolverstone Marina',
        'MARINA', 'GB', 'England', 'Ipswich', 51.985, 1.192,
        68, 'TIER_2',
        'Quay Marinas. Orwell River. Popular with club racers from east of England.'
    ),
    (
        'Northney Marina',
        'MARINA', 'GB', 'England', 'Hayling Island', 50.845, -0.974,
        68, 'TIER_2',
        'MDL. Hayling Island — active sailing community, Hayling Island SC nearby.'
    ),
    (
        'Universal Marina',
        'MARINA', 'GB', 'England', 'Sarisbury Green', 50.890, -1.275,
        68, 'TIER_2',
        'Solent marina, River Hamble. Part of active Hamble cluster.'
    ),

    # ── SCANDINAVIA — MARINAS ───────────────────────────────────────────────
    (
        'Neptun Marina Oslo',
        'MARINA', 'NO', 'Norway', 'Oslo', 59.908, 10.751,
        72, 'TIER_2',
        'Central Oslo marina. Key account for Norwegian market entry. '
        'Premium location, urban sailing community.'
    ),
    (
        'Skjebergkilen Marina',
        'MARINA', 'NO', 'Norway', 'Fredrikstad', 59.185, 11.032,
        62, 'TIER_3',
        'Østfold coast marina. Southern Norway cruising route.'
    ),
    (
        'Stavanger Yacht Club Marina',
        'MARINA', 'NO', 'Norway', 'Stavanger', 58.963, 5.732,
        65, 'TIER_2',
        'Oil industry wealth + strong sailing culture. Stavanger is a key NO account.'
    ),
    (
        'Bergen Båtforening',
        'MARINA', 'NO', 'Norway', 'Bergen', 60.391, 5.322,
        65, 'TIER_2',
        'Bergen boat owners association / marina. Major Norwegian sailing city.'
    ),
    (
        'Stockholms Segelsällskap / Wasahamnen',
        'MARINA', 'SE', 'Sweden', 'Stockholm', 59.330, 18.068,
        72, 'TIER_2',
        'Stockholm\'s premier sailing marina/club combined. Archipelago gateway. '
        'High affluence, strong HL demographic.'
    ),
    (
        'Marstrand Marina',
        'MARINA', 'SE', 'Sweden', 'Marstrand', 57.886, 11.582,
        75, 'TIER_2',
        'Sweden\'s most prestigious sailing destination. Marstrand Regatta, Match Racing. '
        'Premium tourist and racing sailor audience. Priority SW account.'
    ),
    (
        'Gothenburg City Marina (Lilla Bommen)',
        'MARINA', 'SE', 'Sweden', 'Gothenburg', 57.710, 11.960,
        68, 'TIER_2',
        'Central Gothenburg marina. Gateway to West Coast archipelago sailing.'
    ),
    (
        'Sandhamn Marina',
        'MARINA', 'SE', 'Sweden', 'Sandhamn', 59.284, 18.913,
        75, 'TIER_2',
        'Iconic Stockholm archipelago island marina. KSSS race finish point. '
        'Ultra-premium seasonal destination — affluent Swedish sailors, international visitors.'
    ),
    (
        'Copenhagen Nordhavn Marina',
        'MARINA', 'DK', 'Denmark', 'Copenhagen', 55.712, 12.587,
        72, 'TIER_2',
        'North Harbour — Copenhagen\'s main sailing marina. '
        'Premium urban location, strong racing community, KDY nearby.'
    ),
    (
        'Aarhus Havn Marina',
        'MARINA', 'DK', 'Denmark', 'Aarhus', 56.148, 10.219,
        70, 'TIER_2',
        'Aarhus Harbour marina. Denmark\'s sailing capital. '
        'Marselisborg and Aarhus SC both adjacent. Key DK account.'
    ),
    (
        'Rungsted Havn',
        'MARINA', 'DK', 'Denmark', 'Rungsted', 55.888, 12.551,
        72, 'TIER_2',
        'North Zealand coast — most affluent sailing catchment in Denmark. '
        'KDY is based here. Premium demographic, Øresund racing community.'
    ),
    (
        'Hellerup Havn',
        'MARINA', 'DK', 'Denmark', 'Hellerup', 55.729, 12.571,
        68, 'TIER_2',
        'North Copenhagen. Affluent suburb marina, proximity to KDY and Hellerup SC.'
    ),

    # ── ITALY — MARINAS ──────────────────────────────────────────────────────
    (
        'Porto Cervo Marina (Smeralda Holding)',
        'MARINA', 'IT', 'Italy', 'Porto Cervo', 41.128, 9.527,
        95, 'TIER_1',
        'THE most prestigious marina in the Mediterranean. Aga Khan\'s Costa Smeralda. '
        'YCCS races, Rolex Cup. Ultra-HNWI clientele, superyachts. '
        'SINGLE HIGHEST PRIORITY MARINA ACCOUNT IN ATLAS.'
    ),
    (
        'Marina di Portofino',
        'MARINA', 'IT', 'Italy', 'Portofino', 44.303, 9.210,
        88, 'TIER_1',
        'Ultra-premium Ligurian destination marina. Superyachts, international jet-set. '
        'HL lifestyle range directly competes with luxury boutiques on the waterfront.'
    ),
    (
        'Marina di Varazze',
        'MARINA', 'IT', 'Italy', 'Varazze', 44.358, 8.576,
        72, 'TIER_2',
        'Major Ligurian marina. Serious racing sailors, Genoa regatta circuit. '
        'Gateway to Liguria offshore racing scene.'
    ),
    (
        'Porto Antico Genova',
        'MARINA', 'IT', 'Italy', 'Genoa', 44.407, 8.929,
        72, 'TIER_2',
        'Genoa waterfront marina/tourist port. High footfall, sailing heritage city. '
        'Salone Nautico di Genova (boat show) held here annually.'
    ),
    (
        'Marina di Sanremo',
        'MARINA', 'IT', 'Italy', 'Sanremo', 43.817, 7.778,
        75, 'TIER_2',
        'Home base for Giraglia Rolex Cup start. Riviera location, affluent clientele. '
        'Yacht Club Sanremo adjacent — approach both together.'
    ),
    (
        'Yacht Club Costa Smeralda Marina',
        'MARINA', 'IT', 'Italy', 'Porto Cervo', 41.131, 9.529,
        92, 'TIER_1',
        'YCCS-operated marina facilities. Separate from Smeralda Holding commercial marina '
        'but overlapping clientele. Race entries, Maxi fleet. Top-tier account.'
    ),
    (
        'Marina di Olbia',
        'MARINA', 'IT', 'Italy', 'Olbia', 40.924, 9.497,
        68, 'TIER_2',
        'Gateway marina to Costa Smeralda and Sardinia interior. '
        'Feeder location for Porto Cervo — sailors transit here first.'
    ),
    (
        'Marina Porto Rotondo',
        'MARINA', 'IT', 'Italy', 'Porto Rotondo', 40.975, 9.537,
        80, 'TIER_1',
        'Sardinia — near Porto Cervo. Slightly less exclusive but same ultra-premium '
        'demographic. Aga Khan-adjacent development. HL fits perfectly.'
    ),
    (
        'Fraglia Vela Riva Marina (Lake Garda)',
        'MARINA', 'IT', 'Italy', 'Riva del Garda', 45.886, 10.840,
        72, 'TIER_2',
        'Lake Garda — hosts major regattas. Freshwater sailing, northern affluent market. '
        'Combine with Malcesine and Torbole marinas on single Lake Garda visit.'
    ),
    (
        'Marina Torbole (Lake Garda)',
        'MARINA', 'IT', 'Italy', 'Torbole', 45.870, 10.873,
        68, 'TIER_2',
        'Torbole sul Garda — windy north end of Garda, world-class racing destination. '
        'International windsurfing and dinghy racing audience.'
    ),
    (
        'Circolo Velico Barcola Marina (Trieste)',
        'MARINA', 'IT', 'Italy', 'Trieste', 45.696, 13.740,
        70, 'TIER_2',
        'Trieste waterfront — Barcolana base. During race week (October) this is the '
        'most visited sailing location in Italy (100k+ visitors). Seasonal priority.'
    ),
]


def main():
    db = sqlite3.connect(DB_PATH)
    inserted = skipped = 0

    for (name, outlet_type, cc, country, town, lat, lng,
         opp_score, tier_label, notes) in MARINA_GROUPS:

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
               (id, name, outlet_type, country_code, status, data_quality,
                source_primary, source_notes)
               VALUES (?, ?, ?, ?, 'ACTIVE', 'ENRICHED', 'Manual Research 2026', ?)""",
            (org_id, name, outlet_type, cc, notes)
        )

        db.execute(
            """INSERT INTO locations
               (id, org_id, town, country, latitude, longitude, country_code)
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
             9,
             9 if tier_label == 'TIER_1' else 7,
             9 if tier_label == 'TIER_1' else 7,
             7, notes[:200])
        )

        db.execute(
            """INSERT INTO commercial (id, org_id, positioning)
               VALUES (?, ?, ?)""",
            (com_id, org_id, 'LUXURY' if tier_label == 'TIER_1' else 'PREMIUM')
        )

        inserted += 1

    db.commit()
    db.close()

    print(f"Done: {inserted} inserted, {skipped} skipped\n")

    db2 = sqlite3.connect(DB_PATH)

    print("Marina accounts by country:")
    rows = db2.execute("""
        SELECT o.country_code, COUNT(*) as n
        FROM organisations o
        WHERE o.outlet_type = 'MARINA'
        GROUP BY o.country_code ORDER BY n DESC
    """).fetchall()
    for r in rows:
        print(f"  {r[0]}: {r[1]}")

    print("\nTIER_1 marinas across all countries:")
    rows = db2.execute("""
        SELECT o.name, o.country_code, op.opportunity_score
        FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.outlet_type = 'MARINA' AND op.score_tier = 'TIER_1'
        ORDER BY op.opportunity_score DESC
    """).fetchall()
    for r in rows:
        print(f"  [{r[1]}] {r[0]} — score {r[2]}")

    db2.close()


if __name__ == '__main__':
    main()
