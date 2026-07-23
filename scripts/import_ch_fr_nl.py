"""
Import Switzerland, France and Netherlands prospects into Atlas.
Sources: web research July 2026.
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# (name, outlet_type, cc, country, town, lat, lng, opp_score, tier, notes)
PROSPECTS = [

    # ── SWITZERLAND ──────────────────────────────────────────────────────────
    ('Compass24 / Compass Yachtzubehör AG', 'MARINE_CHANDLER', 'CH', 'Switzerland', 'Altendorf', 47.177, 8.831, 78, 'TIER_1',
     'Premier Swiss online + physical marine chandlery; sailing clothing, boat accessories; serves Zürichsee and Bodensee. compass24.ch'),
    ('Marina Sport Shop', 'MARINE_CHANDLER', 'CH', 'Switzerland', 'Horw', 47.010, 8.316, 65, 'TIER_2',
     'Specialist sailing clothing and yacht accessories at Lake Lucerne (Vierwaldstättersee). marinasport.ch'),
    ('Bächli Bergsport', 'OUTDOOR', 'CH', 'Switzerland', 'Zürich', 47.376, 8.541, 75, 'TIER_1',
     "Switzerland's leading premium outdoor retailer; 13 stores; technical gear focus; strong crossover with sailing apparel. bachli.ch"),
    ('Transa', 'OUTDOOR', 'CH', 'Switzerland', 'Zürich', 47.376, 8.541, 70, 'TIER_2',
     "No. 2 outdoor specialist in Switzerland; 9 stores + 2 outlets; travel and outdoor gear; coastal/sailing crossover. transa.ch"),
    ('Société Nautique de Genève (SNG)', 'YACHT_CLUB', 'CH', 'Switzerland', 'Geneva', 46.213, 6.158, 88, 'TIER_1',
     'Founded 1872; 3,000+ members; America\'s Cup holder 2003-2010 (Alinghi); organises Bol d\'Or Mirabaud. Switzerland\'s most prestigious sailing club. nautique.ch'),
    ('Yacht Club de Genève (YCG)', 'YACHT_CLUB', 'CH', 'Switzerland', 'Geneva', 46.210, 6.152, 78, 'TIER_1',
     "Active racing and sailing on Lake Léman; strong regatta programme; separate from SNG. ycg.ch"),
    ('Zürcher Yacht Club (ZYC)', 'YACHT_CLUB', 'CH', 'Switzerland', 'Zürich', 47.356, 8.543, 75, 'TIER_2',
     "Founded 1902; 800+ members; active racing on Zürichsee; affluent city membership. zyc.ch"),
    ('ZISC (Zürich International Sailing Club)', 'YACHT_CLUB', 'CH', 'Switzerland', 'Zürich', 47.356, 8.543, 72, 'TIER_2',
     "International/English-speaking club; RYA-standard training; expat-heavy affluent membership. Natural fit for British premium brand. zisc.club"),
    ('Yacht-Club Luzern (YCL)', 'YACHT_CLUB', 'CH', 'Switzerland', 'Lucerne', 47.050, 8.310, 68, 'TIER_2',
     "Lake Lucerne (Vierwaldstättersee); founded 1941; active sailing and racing. ycl.ch"),
    ('Cruising Club der Schweiz (CCS)', 'YACHT_CLUB', 'CH', 'Switzerland', 'Basel', 47.558, 7.587, 82, 'TIER_1',
     "Switzerland's largest sailing/offshore club; 6,000 members; 13 regional groups; offshore racing focus. Highest-value club opportunity in Switzerland. cruisingclub.ch"),
    ('CCS Zürich', 'YACHT_CLUB', 'CH', 'Switzerland', 'Zürich', 47.376, 8.541, 68, 'TIER_2',
     "Zürich regional group of CCS; offshore certification training; technically-minded membership seeking performance gear."),
    ('Yacht Club Kreuzlingen (YCK)', 'YACHT_CLUB', 'CH', 'Switzerland', 'Kreuzlingen', 47.638, 9.175, 65, 'TIER_2',
     "Oldest sailing club on Swiss shore of Lake Constance, founded 1920; ~200 members; Bodensee market gateway. yck.ch"),
    ('Seglervereinigung Kreuzlingen (SVK)', 'YACHT_CLUB', 'CH', 'Switzerland', 'Kreuzlingen', 47.638, 9.177, 68, 'TIER_2',
     "Swiss Sailing Super League champions 2019/2020/2022; competitive excellence; technically demanding membership. svk-kreuzlingen.ch"),
    ('Société Nautique de Nyon', 'YACHT_CLUB', 'CH', 'Switzerland', 'Nyon', 46.383, 6.237, 62, 'TIER_3',
     "Founded 1953; sailing school and regattas on north shore of Lake Geneva."),
    ('Club Nautique Morgien', 'YACHT_CLUB', 'CH', 'Switzerland', 'Morges', 46.508, 6.499, 62, 'TIER_3',
     "Founded 1916; Pierre Fehlmann (Whitbread) connection; active racing and youth sailing on Lake Geneva."),
    ('Cercle de la Voile de Neuchâtel', 'YACHT_CLUB', 'CH', 'Switzerland', 'Neuchâtel', 46.992, 6.936, 60, 'TIER_3',
     "Active on Lac de Neuchâtel / Bielersee; Swiss Sailing Federation affiliated; strong racing tradition."),
    ('Yacht Club du Lac de Bienne', 'YACHT_CLUB', 'CH', 'Switzerland', 'Biel', 47.137, 7.247, 58, 'TIER_3',
     "Active on Lake Biel (Bielersee); Swiss Sailing affiliated; bilingual German/French region."),
    ('Port de Nyon', 'MARINA', 'CH', 'Switzerland', 'Nyon', 46.383, 6.237, 60, 'TIER_3',
     "Busy commuter marina on Lake Geneva; racing and liveaboard community; retail opportunity."),

    # ── FRANCE ───────────────────────────────────────────────────────────────
    ('Uship France', 'MARINE_CHANDLER', 'FR', 'France', 'Lorient', 47.749, -3.369, 85, 'TIER_1',
     "France's largest chandlery chain; 140 stores nationwide; Breton roots. Key national route to market. Coordinate with VDM-REYA distributor first. uship.fr"),
    ('BigShip', 'MARINE_CHANDLER', 'FR', 'France', 'La Rochelle', 46.159, -1.151, 82, 'TIER_1',
     "Atlantic-focused chandlery chain; 44 stores; 18,000 products; La Rochelle flagship 1,200m². Coordinate with VDM-REYA. bigship.com"),
    ('Accastillage Diffusion (AD Nautic)', 'MARINE_CHANDLER', 'FR', 'France', 'Paris', 48.856, 2.352, 85, 'TIER_1',
     "France and Europe's No.1 boat equipment distributor since 1975; 130+ stores; 400+ brands. Coordinate with VDM-REYA distributor before approaching. adnautic.com"),
    ('Antibes Ship Services', 'MARINE_CHANDLER', 'FR', 'France', 'Antibes', 43.581, 7.128, 80, 'TIER_1',
     "Established 1964; 3 specialist stores at Port Vauban; 10,000+ products; go-to chandlery for superyacht crews and racing sailors at Europe's largest Med marina. antibesship.com"),
    ('Nautic Pro Shop Marseille', 'MARINE_CHANDLER', 'FR', 'France', 'Marseille', 43.296, 5.381, 68, 'TIER_2',
     "400m² specialist in maritime rigging and sailing gear near Marseille old port. nauticproshop.fr"),
    ('NaviOuest', 'MARINE_CHANDLER', 'FR', 'France', 'Brest', 48.391, -4.486, 68, 'TIER_2',
     "Integrated voilerie and chandlery at Moulin Blanc; serves offshore racing teams based in Brest. naviouest.fr"),
    ('Armor Voiles', 'MARINE_CHANDLER', 'FR', 'France', 'Saint-Malo', 48.650, -2.026, 65, 'TIER_2',
     "French voilerie since 1981; northern Brittany; Saint-Malo is a key offshore racing port. armorvoiles.com"),
    ('Voilerie Technique Voile', 'MARINE_CHANDLER', 'FR', 'France', 'La Trinité-sur-Mer', 47.586, -3.016, 72, 'TIER_2',
     "Sail manufacture and accessories in France's premier offshore racing village; serves IMOCA and Class40 teams. technique-voile.com"),
    ('Antibes Ship Services - Med', 'MARINE_CHANDLER', 'FR', 'France', 'Villefranche-sur-Mer', 43.705, 7.310, 68, 'TIER_2',
     "Boutique chandlery serving Med marinas between Nice and Monaco. Affluent leisure and superyacht crew audience."),
    ('Au Vieux Campeur - Nautisme', 'OUTDOOR', 'FR', 'France', 'Paris', 48.851, 2.346, 75, 'TIER_2',
     "France's No.1 outdoor specialist; dedicated nautisme boutique in Paris; sailing clothing and instruments; premium brand placement aligns with HL. auvieuxcampeur.fr"),
    ('Yacht Club de France (YCF)', 'YACHT_CLUB', 'FR', 'France', 'Paris', 48.856, 2.352, 82, 'TIER_1',
     "France's senior nautical club, founded 1867; co-organiser 2024 Offshore Double-Handed World Championship; prestigious membership; global outlook. ycf-club.fr"),
    ('Lorient Grand Large', 'YACHT_CLUB', 'FR', 'France', 'Lorient', 47.749, -3.369, 85, 'TIER_1',
     "France's offshore racing centre of excellence; home to IMOCA, Ocean 50, Figaro, Class40 and Mini teams; hosted 2024 Offshore World Championship. Highest technical demand for offshore gear. lorientgrandlarge.org"),
    ('Société des Régates de Brest (SRB)', 'YACHT_CLUB', 'FR', 'France', 'Brest', 48.391, -4.486, 72, 'TIER_2',
     "Founded 1847; 600+ sailors; top French club for 20 years; runs Optimist to offshore multihulls at Moulin Blanc."),
    ('Société Nautique de La Trinité-sur-Mer (SNT)', 'YACHT_CLUB', 'FR', 'France', 'La Trinité-sur-Mer', 47.586, -3.016, 80, 'TIER_1',
     "130+ year history; 85+ race days/year; organises Spi Ouest France, Armen Race, Trinité-Cowes. France's most famous offshore racing village. snt-voile.org"),
    ('Cercle de la Voile de Paris (CVP)', 'YACHT_CLUB', 'FR', 'France', 'Les Mureaux', 48.998, 1.954, 68, 'TIER_2',
     "Founded 1858; originated the One Ton Cup and Bol d'Or; Seine-based; offshore heritage; affluent Île-de-France membership."),
    ('Société Nautique de Marseille', 'YACHT_CLUB', 'FR', 'France', 'Marseille', 43.296, 5.381, 68, 'TIER_2',
     "One of France's oldest clubs; Med offshore and inshore racing; strong local community."),
    ('Club Nautique d\'Antibes', 'YACHT_CLUB', 'FR', 'France', 'Antibes', 43.581, 7.128, 70, 'TIER_2',
     "Local club adjacent to Port Vauban; racing and cruising; high income Riviera sailor profile."),
    ('Port Camargue Marina', 'MARINA', 'FR', 'France', 'Le Grau-du-Roi', 43.536, 4.132, 72, 'TIER_2',
     "Largest purpose-built marina in Europe; 4,500 berths; marina-side retail serving vast cruising population in western Med."),
    ('Les Minimes Marina La Rochelle', 'MARINA', 'FR', 'France', 'La Rochelle', 46.148, -1.175, 80, 'TIER_1',
     "Route du Rhum start. France's largest Atlantic marina; 3,500+ berths; intense gear retail demand especially around major race events."),
    ('Port Vauban Antibes', 'MARINA', 'FR', 'France', 'Antibes', 43.581, 7.128, 80, 'TIER_1',
     "Europe's largest Med marina. Superyacht HQ of the Riviera. Antibes Ship Services already here. Combined approach."),

    # ── NETHERLANDS ──────────────────────────────────────────────────────────
    ('George Kniest Boat Equipment', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Almere', 52.370, 5.219, 80, 'TIER_1',
     "Watersports specialist since 1963; 1,500m² megastore; 15,000+ articles; full sailing clothing range. georgekniest.nl"),
    ('Dekker Watersport', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Zaandam', 52.438, 4.820, 75, 'TIER_2',
     "Self-described largest watersport store in Netherlands; Amsterdam-accessible; B&G authorised dealer; high footfall. dekkerwatersport.nl"),
    ('Vrolijk Watersport', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Scheveningen', 52.109, 4.272, 80, 'TIER_1',
     "Court supplier; 145 years trading; 8,000+ products; carries Musto, Helly Hansen, Raymarine. Scheveningen is major offshore port. vrolijk.nl"),
    ('Maritiem Watersport Scheveningen', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Scheveningen', 52.109, 4.272, 72, 'TIER_2',
     "750m²; 12,000 products; specialist for sailing and motorboating; premium Scheveningen harbour location. maritiem-watersport.nl"),
    ('Watersportsonline', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Joure', 52.967, 5.799, 72, 'TIER_2',
     "1,250m² megastore in Friesland sailing heartland; extensive boat accessories and sailing clothing; IJsselmeer and Waddenzee access."),
    ('Sailspecials', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Leiderdorp', 52.149, 4.495, 68, 'TIER_2',
     "Specialist sailing shop in Randstad; weekly brand promotions; formerly Tijssen Watersport; Amsterdam/Rotterdam/Utrecht catchment. sailspecials.nl"),
    ('The Nautical Group', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Hoorn', 52.643, 5.059, 65, 'TIER_2',
     "Watersport specialist at Hoorn on IJsselmeer; serves the IJsselmeer circuit marina community. thenauticalgroup.nl"),
    ('SailSupply', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Amsterdam', 52.370, 4.895, 65, 'TIER_2',
     "Established Dutch online watersport retailer; sailing clothing prominently featured; digital-first route to Dutch sailors. sailsupply.nl"),
    ('North Sails Rotterdam', 'MARINE_CHANDLER', 'NL', 'Netherlands', 'Rotterdam', 51.918, 4.477, 72, 'TIER_2',
     "World's No.1 sailmaker loft; racing sailors buying sails are prime HL clothing prospects; premium adjacency."),
    ('Royal Maas Yacht Club (KR&ZV De Maas)', 'YACHT_CLUB', 'NL', 'Netherlands', 'Rotterdam', 51.918, 4.477, 82, 'TIER_1',
     "Founded 1851; 2,500 members; Admiral's Cup pedigree; Conny van Rietschoten (2x Whitbread) was honorary member. Dutch offshore elite — prime HL technical buyer. de-maas.nl"),
    ('KNZ&RV (Koninklijke Nederlandsche Zeil- en Roeivereeniging)', 'YACHT_CLUB', 'NL', 'Netherlands', 'Muiden', 52.333, 5.073, 78, 'TIER_1',
     "Founded 1847; oldest water sports club in Netherlands; marinas in Muiden AND Enkhuizen; organises national and international championships. knzrv.nl"),
    ('Royal Scheveningen Yacht Club', 'YACHT_CLUB', 'NL', 'Netherlands', 'Scheveningen', 52.109, 4.272, 72, 'TIER_2',
     "North Sea offshore-capable location; active racing; North Sea passages demand proper offshore gear — strong HL fit."),
    ('Watersport Vereniging Lelystad', 'YACHT_CLUB', 'NL', 'Netherlands', 'Lelystad', 52.514, 5.471, 65, 'TIER_2',
     "~900 members; 600 mooring places; central IJsselmeer marina; large active membership. wvlelystad.nl"),
    ('Enkhuizer Watersport Vereniging (EWVA)', 'YACHT_CLUB', 'NL', 'Netherlands', 'Enkhuizen', 52.703, 5.295, 62, 'TIER_3',
     "IJsselmeer circuit racing club; active dinghy and keelboat fleet. ewva.nl"),
    ('Sneek Sailing / Sneekweek Clubs', 'YACHT_CLUB', 'NL', 'Netherlands', 'Sneek', 53.032, 5.658, 70, 'TIER_2',
     "Sneekweek is one of Europe's largest inland sailing events (8,000+ boats); enormous active sailing population across Frisian lakes. Multiple clubs and retail in area."),
    ('Medemblik Marina', 'MARINA', 'NL', 'Netherlands', 'Medemblik', 52.769, 5.119, 65, 'TIER_2',
     "IJsselmeer circuit historic sailing town; active Medemblik Regatta; marina-side retail serving competitive sailors."),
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
             8,
             9 if tier_label == 'TIER_1' else 7,
             8 if tier_label == 'TIER_1' else 6,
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
    print("Prospects added by country:")
    rows = db2.execute("""
        SELECT country_code, COUNT(*) as n
        FROM organisations
        WHERE country_code IN ('CH','FR','NL') AND data_quality = 'ENRICHED'
        GROUP BY country_code ORDER BY n DESC
    """).fetchall()
    for r in rows:
        print(f"  {r[0]}: {r[1]}")

    print("\nTIER_1 prospects (CH/FR/NL):")
    rows = db2.execute("""
        SELECT o.name, o.country_code, op.opportunity_score
        FROM organisations o JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code IN ('CH','FR','NL') AND op.score_tier = 'TIER_1'
        ORDER BY op.opportunity_score DESC
    """).fetchall()
    for r in rows:
        print(f"  [{r[1]}] {r[0]} — {r[2]}")
    db2.close()


if __name__ == '__main__':
    main()
