"""Sweden sailing/marine/retail prospects — Henri Lloyd Atlas import Jul 2026.
Sweden is a priority HL market: strong sailing culture (west coast Gothenburg/Marstrand
corridor), high disposable income, premium outdoor retail mature. DB had clubs but was
missing key retail chains and premium wholesale accounts. This script fills that gap.
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
SOURCE   = 'Market Research Jul 2026'

# fmt: (name, outlet_type, cc, country, town, lat, lng,
#        opp_score, tier, chain_count_or_None, positioning, notes)
PROSPECTS = [

    # ── OUTDOOR / SPORTING GOODS CHAINS ──────────────────────────────────────
    ('XXL Sport Sweden', 'OUTDOOR', 'SE', 'Sweden', 'Stockholm', 59.334, 18.063,
     90, 'TIER_1', 40, 'PREMIUM',
     "Scandinavia's largest sporting goods chain in Sweden — 40+ stores, major cities. Already stocks HH and Musto; Henri Lloyd gap is clear. Chain-wide placement would deliver immediate national distribution across Gothenburg, Stockholm, Malmö flagship doors. Priority approach."),

    ('Intersport Sweden', 'OUTDOOR', 'SE', 'Sweden', 'Stockholm', 59.331, 18.059,
     88, 'TIER_1', 250, 'MID',
     "Sweden's largest sporting goods franchise network — 250+ stores nationally. Mid-market positioning suits Henri Lloyd DNA/Technical Sailing performance range. Franchise model means regional buyer negotiations; key accounts in Gothenburg and Stockholm should anchor the range."),

    ('Stadium Sweden', 'OUTDOOR', 'SE', 'Sweden', 'Stockholm', 59.336, 18.072,
     85, 'TIER_1', 170, 'MID',
     "Swedish-owned sporting goods chain with 170+ stores; strong in outdoor/water sports. Competes directly with XXL. HL Technical Sailing range is a natural fit; securing placement alongside or ahead of HH/Musto would reinforce brand credibility at retail."),

    ('Naturkompaniet', 'OUTDOOR', 'SE', 'Sweden', 'Stockholm', 59.339, 18.061,
     88, 'TIER_1', 50, 'PREMIUM',
     "Sweden's premium outdoor specialist — 50+ stores, curated technical brands only. Key account for Henri Lloyd Technical Sailing and DNA collections; buying team actively seeks premium Scandinavian-relevant outdoor brands. Comparable to Cotswold Outdoor (UK) in status and buying power."),

    ('Outdoorexperten', 'OUTDOOR', 'SE', 'Sweden', 'Stockholm', 59.330, 18.050,
     78, 'TIER_1', None, 'PREMIUM',
     "Online-led outdoor specialist with strong Swedish following; curates premium technical brands. Henri Lloyd waterproofs and layering sit naturally alongside their range. Online-first model offers low-friction national reach without physical store rollout."),

    ('Outnorth', 'ONLINE', 'SE', 'Sweden', 'Umeå', 63.825, 20.263,
     85, 'TIER_1', None, 'PREMIUM',
     "Major Scandinavian outdoor e-commerce platform (serves SE, NO, FI, DK). Headquartered Umeå; competes with Addnature. Securing HL listing here delivers multi-market Scandinavian online distribution from a single wholesale account — high strategic value."),

    ('Addnature', 'ONLINE', 'SE', 'Sweden', 'Gothenburg', 57.706, 11.967,
     82, 'TIER_1', None, 'PREMIUM',
     "Swedish online outdoor retailer with broad Scandinavian reach; strong sailing/watersports category. Complementary to Outnorth; together they cover the majority of Swedish premium online outdoor spend. HL core technical range (offshore jackets, base layers) is a natural fit."),

    # ── DEPARTMENT STORES / PREMIUM FASHION ──────────────────────────────────
    ('NK Nordiska Kompaniet Stockholm', 'DEPT_STORE', 'SE', 'Sweden', 'Stockholm', 59.335, 18.071,
     92, 'TIER_1', None, 'LUXURY',
     "Sweden's most prestigious department store — the Selfridges of Stockholm. DNA and Originals collections are perfectly aligned. NK stocks Helly Hansen and other sailing-lifestyle brands; HL Originals range would be a credible fit in menswear/sportswear. Single highest-prestige retail door in Sweden."),

    ('NK Nordiska Kompaniet Gothenburg', 'DEPT_STORE', 'SE', 'Sweden', 'Gothenburg', 57.706, 11.965,
     88, 'TIER_1', None, 'LUXURY',
     "NK Gothenburg — Sweden's second-largest NK flagship, anchors Gothenburg premium retail. Gothenburg is the capital of Swedish offshore sailing; NK placement here alongside the yacht club circuit at GKSS/Marstrand is strategically important. HL DNA and Originals fit the NK buyer brief."),

    ('Åhléns City Stockholm', 'DEPT_STORE', 'SE', 'Sweden', 'Stockholm', 59.332, 18.063,
     82, 'TIER_1', None, 'PREMIUM',
     "Åhléns City flagship — Sweden's largest department store by floor area; central Stockholm. HL Technical Sailing and mid-premium range appropriate for the sportswear floor. The flagship alone justifies the account; chain rollout (60 stores) is upside."),

    ('Åhléns', 'DEPT_STORE', 'SE', 'Sweden', 'Stockholm', 59.331, 18.062,
     78, 'TIER_1', 60, 'PREMIUM',
     "Åhléns chain — 60 stores nationally, accessible premium positioning. Mid-tier Henri Lloyd product (Technical Sailing / DNA) appropriate. Chain-wide listing would complement NK and Naturkompaniet to give HL broad Swedish retail coverage at different price points."),

    ('Grandpa Stockholm', 'PREMIUM_FASHION', 'SE', 'Sweden', 'Stockholm', 59.341, 18.058,
     78, 'TIER_1', None, 'PREMIUM',
     "Independent premium menswear multi-brand boutique, Stockholm; influential buyer with strong editorial credibility. Stocks curated international labels; HL Originals range (logo crewneck, classic waterproofs) fits the Grandpa aesthetic. Good editorial/PR signal for Swedish market entry."),

    ('Nitty Gritty Stockholm', 'PREMIUM_FASHION', 'SE', 'Sweden', 'Stockholm', 59.336, 18.059,
     80, 'TIER_1', None, 'PREMIUM',
     "Stockholm's leading premium streetwear/lifestyle boutique — influential early-adopter door. Strong online presence amplifies in-store placements. HL Originals nautical pieces (wax cotton, heritage waterproofs) are credible candidates alongside Arc'teryx and similar technical-lifestyle brands."),

    ('Stutterheim Stockholm', 'PREMIUM_FASHION', 'SE', 'Sweden', 'Stockholm', 59.339, 18.062,
     72, 'TIER_2', None, 'PREMIUM',
     "Swedish premium rainwear brand with own-brand retail stores in Stockholm. Not a typical multi-brand stockist but a potential collaboration/capsule opportunity given brand overlap in nautical/rain aesthetic. Primarily a brand relationship rather than wholesale account."),

    ('Dressing Room Stockholm', 'PREMIUM_FASHION', 'SE', 'Sweden', 'Stockholm', 59.337, 18.056,
     75, 'TIER_2', None, 'PREMIUM',
     "Independent premium fashion multi-brand store, Stockholm; style-forward buyer audience. HL Originals lifestyle range appropriate; a Stockholm independent stockist adds credibility beyond chains and dept stores, supporting PR narrative of HL Swedish relaunch."),

    ('MQ Marqet', 'PREMIUM_FASHION', 'SE', 'Sweden', 'Stockholm', 59.333, 18.065,
     72, 'TIER_2', 100, 'MID',
     "Swedish premium fashion chain — 100 stores, mid-to-premium positioning. Secondary priority behind Naturkompaniet/NK but chain scale is attractive. HL DNA casual/lifestyle range could work within MQ's buying mix for spring/summer sailing season."),

    # ── MARINE CHANDLERS ─────────────────────────────────────────────────────
    ('Båtspecialisten', 'MARINE_CHANDLER', 'SE', 'Sweden', 'Gothenburg', 57.707, 11.970,
     88, 'TIER_1', 5, 'PREMIUM',
     "Major Swedish chandlery chain with stores in Gothenburg and Stockholm — 5 locations. One of the largest specialist chandleries in Sweden. HL offshore and inshore range is a natural fit; Gothenburg is the offshore sailing capital so the flagship store is the key door. Important wholesale account."),

    ('Fridhemsplan Båtliv', 'MARINE_CHANDLER', 'SE', 'Sweden', 'Stockholm', 59.332, 18.028,
     85, 'TIER_1', None, 'PREMIUM',
     "Premium sailing retailer at Fridhemsplan, Stockholm — well-known destination for Stockholm sailors. Strong clothing and equipment mix; currently likely stocks HH/Musto. HL approach here should be direct and offer exclusivity on DNA/Technical Sailing in the Stockholm chandlery market."),

    ('Capo Nord Gothenburg', 'MARINE_CHANDLER', 'SE', 'Sweden', 'Gothenburg', 57.704, 11.968,
     82, 'TIER_1', None, 'PREMIUM',
     "Sailing specialist chandlery in Gothenburg; serves the racing and cruising fleet of the Bohuslän coast. HL offshore range (coastal, offshore jackets, foul weather gear) directly relevant to the west-coast sailing demographic. Gothenburg presence critical given GKSS/Marstrand circuit."),

    ('Segel & Motor Gothenburg', 'MARINE_CHANDLER', 'SE', 'Sweden', 'Gothenburg', 57.708, 11.966,
     80, 'TIER_1', None, 'PREMIUM',
     "Established Gothenburg chandlery serving sailing and motor boat market. Secondary chandlery account to Capo Nord and Båtspecialisten in Gothenburg, but adds coverage of the broader boating market (not just racing sailors) — useful for HL mid-range Technical Sailing line."),

    ('BoatShed Sweden', 'MARINE_CHANDLER', 'SE', 'Sweden', 'Stockholm', 59.325, 18.070,
     78, 'TIER_2', None, 'PREMIUM',
     "Swedish arm of BoatShed international yacht brokerage network; often carries chandlery/accessories alongside brokerage. HL brand presence in a brokerage setting targets serious boat buyers — high-intent audience with premium spending power."),

    ('Anckonet', 'ONLINE', 'SE', 'Sweden', 'Sweden', 59.334, 18.063,
     80, 'TIER_1', None, 'PREMIUM',
     "Major Swedish online chandlery covering the full boating market. Online-first with national delivery; strong SEO presence for Swedish nautical search. HL listing on Anckonet delivers nationwide chandlery-channel distribution without individual store negotiations."),

    ('Sail Racing Store Stockholm', 'MARINE_CHANDLER', 'SE', 'Sweden', 'Stockholm', 59.338, 18.070,
     82, 'TIER_1', None, 'PREMIUM',
     "Multi-brand sailing apparel store in Stockholm connected to Swedish performance sailing brand Sail Racing. Stocks competitive sailing and technical sailing brands alongside Sail Racing own-label. HL Technical Sailing would differentiate from the Sail Racing brand without direct conflict; high-credibility door for the racing audience."),

    ('Marström Composite', 'MARINE_CHANDLER', 'SE', 'Sweden', 'Gothenburg', 57.700, 11.975,
     75, 'TIER_2', None, 'PREMIUM',
     "Gothenburg-based race boat builder and retailer (known for Marstrom catamarans/foiling boats). Serves the elite racing market in Sweden — Olympic programme, offshore racing. HL brand sponsorship/presence at Marström touches the highest-performance sailors in Sweden; credibility play rather than volume."),

    # ── YACHT CLUBS ──────────────────────────────────────────────────────────
    ('KSSS Kungliga Svenska Segel Sällskapet', 'YACHT_CLUB', 'SE', 'Sweden', 'Stockholm', 59.320, 18.102,
     92, 'TIER_1', None, 'LUXURY',
     "Royal Swedish Yacht Club — founded 1830, most prestigious sailing club in Sweden. Nacka Strand, Stockholm. Hosts major offshore race starts and international events. HL club partnership/shop-in-shop would be the highest-credibility door in the Swedish market; comparable to RORC (UK) relationship. Essential target."),

    ('GKSS Göteborgs Kungliga Segel Sällskap', 'YACHT_CLUB', 'SE', 'Sweden', 'Gothenburg', 57.719, 11.882,
     90, 'TIER_1', None, 'LUXURY',
     "Royal Gothenburg Yacht Club — Sweden's premier offshore racing club. Hosts Gotland Runt start and ÅF Offshore Race. Marstrand Race Week closely affiliated. A Henri Lloyd partnership here would embed HL into the most active offshore racing community in Scandinavia. Critical west-coast anchor account."),

    ('Malmö Segelsällskap', 'YACHT_CLUB', 'SE', 'Sweden', 'Malmö', 55.605, 13.003,
     82, 'TIER_1', None, 'PREMIUM',
     "Malmö's principal sailing club — Öresund racing; close proximity to Copenhagen market. Serves the third-largest Swedish sailing population (Malmö-Lund conurbation). HL club shop opportunity would complement NK Malmö-area retail distribution."),

    ('Helsingborg Segelsällskap', 'YACHT_CLUB', 'SE', 'Sweden', 'Helsingborg', 56.046, 12.694,
     80, 'TIER_1', None, 'PREMIUM',
     "Active sailing club in Helsingborg on the Öresund strait — significant racing programme and club membership. Secondary priority to KSSS/GKSS but important for HL coverage of Skåne coast. Club shop or clothing partnership opportunity."),

    ('Sundsvalls Segelsällskap', 'YACHT_CLUB', 'SE', 'Sweden', 'Sundsvall', 62.390, 17.306,
     75, 'TIER_2', None, 'PREMIUM',
     "Active sailing club on the Gulf of Bothnia, northern Sweden. Covers an underserved market for HL in mid-Sweden; lower volume but establishes brand presence beyond the traditional south/west sailing corridor."),

    ('Ystad Segelsällskap', 'YACHT_CLUB', 'SE', 'Sweden', 'Ystad', 55.430, 13.820,
     75, 'TIER_2', None, 'PREMIUM',
     "Sailing club in Ystad, southern Sweden (Skåne coast); active racing calendar including Baltic offshore. Secondary priority but adds southern Skåne coverage to complement Malmö Segelsällskap."),

    ('Kalmar Segelsällskap', 'YACHT_CLUB', 'SE', 'Sweden', 'Kalmar', 56.661, 16.357,
     78, 'TIER_1', None, 'PREMIUM',
     "Active sailing club in Kalmar on the east coast, close to Gotland race corridor. Kalmar Strait is a key passage for Gotland Runt participants. HL brand visibility here is tactically useful alongside the Gotland Runt sponsorship opportunity."),

    ('Vänersborgs Segelsällskap', 'YACHT_CLUB', 'SE', 'Sweden', 'Vänersborg', 58.378, 12.323,
     72, 'TIER_2', None, 'PREMIUM',
     "Sailing club on Lake Vänern — Sweden's largest lake and Europe's third largest, with a significant inland sailing population. Lower priority than coastal clubs but represents a distinct inland market for dinghy and keelboat sailing clothing."),

    # ── EVENTS ───────────────────────────────────────────────────────────────
    ('Gotland Runt', 'EVENT', 'SE', 'Sweden', 'Stockholm', 59.320, 18.100,
     95, 'TIER_1', None, 'LUXURY',
     "Sweden's biggest offshore race — 1,500 boats, 10,000+ sailors, starts from KSSS Stockholm and finishes at Sandhamn/Visby. Largest offshore race in the world by boat count. Henri Lloyd clothing sponsorship / official gear supply would be the single most impactful HL marketing activation in Sweden. CRITICAL priority."),

    ('Tjörn Runt', 'EVENT', 'SE', 'Sweden', 'Tjörn', 58.025, 11.579,
     85, 'TIER_1', None, 'PREMIUM',
     "Major Swedish coastal race circumnavigating the island of Tjörn on the west coast; hundreds of boats. Popular with cruiser-racers and families — a broader demographic than pure offshore racing. HL sponsorship here complements Gotland Runt and Marstrand Race Week to cover the full west-coast racing calendar."),

    ('Marstrand Race Week', 'EVENT', 'SE', 'Sweden', 'Marstrand', 57.888, 11.592,
     88, 'TIER_1', None, 'LUXURY',
     "Marstrand is Sweden's most prestigious sailing village — hosts the TP52 Super Series and other elite regattas. Race Week attracts international fleets and wealthy Swedish boat owners. HL brand presence at Marstrand is essential; the venue's premium positioning is perfectly aligned with HL DNA and Originals."),

    ('Stockholm Archipelago Race', 'EVENT', 'SE', 'Sweden', 'Stockholm', 59.330, 18.050,
     82, 'TIER_1', None, 'PREMIUM',
     "Offshore race through Stockholm's 30,000-island archipelago — iconic sailing destination with strong media profile. Attracts Swedish and international entries. HL presence here adds to the KSSS/Sandhamn/Gotland Runt cluster — Stockholm archipelago is a coherent sponsorship geography."),

    ('ÅF Offshore Race', 'EVENT', 'SE', 'Sweden', 'Gothenburg', 57.706, 11.967,
     85, 'TIER_1', None, 'PREMIUM',
     "Major offshore race starting from Gothenburg (GKSS); one of the most significant races in Northern Europe. Corporate naming sponsor is ÅF (engineering group) signalling the premium corporate audience. HL sponsorship alongside or post-ÅF title would give HL west-coast race calendar presence to complement Gotland Runt on the east."),

    ('Skärgårdsracet', 'EVENT', 'SE', 'Sweden', 'Stockholm', 59.320, 18.095,
     78, 'TIER_1', None, 'PREMIUM',
     "Popular archipelago race in the Stockholm islands; strong cruiser-racer participation. Broader demographic than offshore blue-water racing — relevant for HL inshore and coastal product ranges. Secondary event priority behind Gotland Runt and Marstrand Race Week."),

    # ── MARINAS ──────────────────────────────────────────────────────────────
    ('Marstrand Marina', 'MARINA', 'SE', 'Sweden', 'Marstrand', 57.888, 11.591,
     88, 'TIER_1', None, 'LUXURY',
     "Sweden's most prestigious sailing marina and village — a premium destination comparable to Cowes (UK) or Porto Cervo (Italy). High-spend boat-owner demographic throughout summer. A permanent HL retail presence or pop-up in Marstrand during race season would generate outsized brand impact relative to investment."),

    ('Sandhamn Marina', 'MARINA', 'SE', 'Sweden', 'Sandhamn', 59.279, 18.916,
     85, 'TIER_1', None, 'PREMIUM',
     "Sandhamn is the finish of Gotland Runt and an iconic Stockholm archipelago destination; marina receives 10,000+ visiting boats per summer. Retail opportunity is acute during Gotland Runt race period (July); permanent chandlery/clothing outlet here would capture a captive high-spend sailing audience."),

    ('Göteborg Maritima', 'MARINA', 'SE', 'Sweden', 'Gothenburg', 57.707, 11.946,
     80, 'TIER_1', None, 'PREMIUM',
     "Major Gothenburg marina complex on the Göta river; serves the west-coast offshore racing fleet. Strategically important as the base marina for GKSS race fleet. HL retail or chandlery partnership here extends brand presence from the yacht club to the marina setting."),

    ('Visby Marina', 'MARINA', 'SE', 'Sweden', 'Visby', 57.636, 18.289,
     82, 'TIER_1', None, 'PREMIUM',
     "Visby, Gotland — finish port for Gotland Runt; the island is the destination for Sweden's biggest race. All 1,500 Gotland Runt boats arrive here. A temporary HL retail activation at Visby Marina during race week (late July) would reach virtually the entire Swedish offshore racing community in one location."),

    # ── SAILING SCHOOLS ──────────────────────────────────────────────────────
    ('Seglarskolan Stockholm', 'SAILING_SCHOOL', 'SE', 'Sweden', 'Stockholm', 59.330, 18.065,
     75, 'TIER_2', None, 'PREMIUM',
     "Stockholm sailing school; trains dinghy and keelboat sailors across all ages. Instructor and student kit supply opportunity; school endorsement of HL builds brand familiarity with the next generation of Swedish sailors. Secondary priority but consistent with HL's sailing-school programme in UK."),

    ('Göteborgs Seglarskola', 'SAILING_SCHOOL', 'SE', 'Sweden', 'Gothenburg', 57.706, 11.970,
     75, 'TIER_2', None, 'PREMIUM',
     "Gothenburg sailing school; trains west-coast sailors who feed into the offshore racing community. Clothing supply and logo-wear partnership would build HL visibility at the grassroots level in Sweden's most important sailing region."),

    ('Svenska Seglarförbundet', 'SAILING_SCHOOL', 'SE', 'Sweden', 'Stockholm', 59.330, 18.068,
     80, 'TIER_1', None, 'PREMIUM',
     "Swedish Sailing Federation — national governing body for sailing in Sweden. Controls national team kit supply, youth development, and all class associations. A federation-level partnership (team kit, official clothing supplier) would give HL institutional endorsement across all of Swedish competitive sailing — comparable to RYA partnership value in the UK."),
]


def main():
    db = sqlite3.connect(DB_PATH)
    inserted = skipped = 0

    for row in PROSPECTS:
        (name, outlet_type, cc, country, town, lat, lng,
         opp_score, tier, chain_count, positioning, notes) = row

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

        db.execute(
            """INSERT INTO organisations
               (id, name, outlet_type, country_code, status, data_quality,
                source_primary, source_notes, chain_count)
               VALUES (?, ?, ?, ?, 'ACTIVE', 'ENRICHED', ?, ?, ?)""",
            (org_id, name, outlet_type, cc, SOURCE, notes, chain_count)
        )
        db.execute(
            """INSERT INTO locations
               (id, org_id, town, country, latitude, longitude, country_code)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (loc_id, org_id, town, country, lat, lng, cc)
        )

        # Sub-scores vary by outlet type and tier
        if outlet_type in ('YACHT_CLUB', 'EVENT', 'MARINA'):
            s_marine = 10; s_prem = 8; s_strat = 9; s_ease = 6
        elif outlet_type in ('MARINE_CHANDLER', 'SAILING_SCHOOL'):
            s_marine = 9; s_prem = 7; s_strat = 8; s_ease = 8
        elif outlet_type in ('DEPT_STORE', 'PREMIUM_FASHION'):
            s_marine = 5; s_prem = 10; s_strat = 9; s_ease = 7
        else:  # OUTDOOR, ONLINE
            s_marine = 7; s_prem = 8; s_strat = 8; s_ease = 8

        db.execute(
            """INSERT INTO opportunities
               (id, org_id, opportunity_score, score_tier,
                score_marine_relevance, score_premium_pos, score_strategic_imp,
                score_ease_acquisition, priority_notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (opp_id, org_id, opp_score, tier,
             s_marine, s_prem, s_strat, s_ease, notes[:200])
        )
        db.execute(
            "INSERT INTO commercial (id, org_id, positioning) VALUES (?, ?, ?)",
            (com_id, org_id, positioning)
        )
        inserted += 1

    db.commit()
    db.close()

    print(f"\nDone: {inserted} inserted, {skipped} skipped\n")

    db2 = sqlite3.connect(DB_PATH)
    print("SE TIER_1 prospects (score desc):")
    for r in db2.execute("""
        SELECT o.name, o.outlet_type, op.opportunity_score
        FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code = 'SE' AND op.score_tier = 'TIER_1'
          AND o.data_quality = 'ENRICHED'
        ORDER BY op.opportunity_score DESC
    """).fetchall():
        print(f"  [{r[1]:20s}] {r[0]} — {r[2]}")

    print("\nSE TIER_2 prospects:")
    for r in db2.execute("""
        SELECT o.name, o.outlet_type, op.opportunity_score
        FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code = 'SE' AND op.score_tier = 'TIER_2'
          AND o.data_quality = 'ENRICHED'
        ORDER BY op.opportunity_score DESC
    """).fetchall():
        print(f"  [{r[1]:20s}] {r[0]} — {r[2]}")

    total_se = db2.execute(
        "SELECT COUNT(*) FROM organisations WHERE country_code='SE'"
    ).fetchone()[0]
    print(f"\nTotal SE organisations in DB: {total_se}")
    db2.close()


if __name__ == '__main__':
    main()
