#!/usr/bin/env python3
"""
import_international_prospects.py

Imports prospect organisations for Norway, Sweden, Denmark, Italy
into the Atlas DB with opportunity intel scores.

Run: python3 scripts/import_international_prospects.py
"""

import sqlite3, uuid, os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

def now():
    return datetime.utcnow().isoformat()

# Scoring helper — returns (opportunity_score, score_tier, sub-scores)
def score(commercial_size, premium_pos, marine_rel, lifestyle_rel, strategic_imp, ease):
    # commercial_size: 1-10 (market size/volume potential)
    # premium_pos: 1-10 (brand alignment / premium positioning)
    # marine_rel: 1-10 (marine/sailing relevance)
    # lifestyle_rel: 1-10 (lifestyle product fit)
    # strategic_imp: 1-10 (brand visibility / strategic halo)
    # ease: 1-10 (ease of acquisition)
    raw = (commercial_size * 0.20 + premium_pos * 0.20 + marine_rel * 0.20 +
           lifestyle_rel * 0.10 + strategic_imp * 0.20 + ease * 0.10)
    score = round(raw * 10)  # 0-100
    if score >= 80: tier = 'A'
    elif score >= 60: tier = 'B'
    elif score >= 40: tier = 'C'
    else: tier = 'D'
    return score, tier, commercial_size, premium_pos, marine_rel, lifestyle_rel, strategic_imp, ease

# (name, town, country_code, outlet_type, website,
#  opp_types, recommended_approach, priority_notes,
#  score_commercial_size, score_premium_pos, score_marine_rel,
#  score_lifestyle_rel, score_strategic_imp, score_ease)
PROSPECTS = [

    # =========================================================
    # NORWAY
    # =========================================================

    ("Maritim AS", "Oslo", "NO", "Marine Chandlery", "maritim.no",
     "Technical Sailing,Lifestyle,Accessories",
     "Approach national buyer for full-range wholesale listing. Lead with technical offshore range. Reference KNS relationship as Norwegian market proof.",
     "Norway's largest marine chandlery chain — Oslo HQ plus Bergen, Stavanger, Kristiansand, Ålesund branches. Stocks Musto and Gill. Single wholesale agreement covers national footprint.",
     9, 7, 10, 6, 7, 7),

    ("Tilbords", "Oslo", "NO", "Outdoor Retailer", "tilbords.no",
     "Technical Sailing,Lifestyle,Accessories",
     "Position Henri Lloyd alongside Musto/Helly Hansen professional tier. Lead with lifestyle jackets and mid-layers. Premium brand pitch to buyer.",
     "Premium Norwegian outdoor/sailing retailer, upper market. Stocks Helly Hansen professional range. Customer base quality-conscious and brand-loyal.",
     6, 9, 8, 8, 7, 7),

    ("Westshore Yachting", "Bergen", "NO", "Marine Chandlery", "westshoreyachting.no",
     "Technical Sailing,Offshore",
     "Lead with offshore and foul-weather range. Bergen sailors operate in demanding North Sea conditions — technical credentials are the story.",
     "Premium west-coast sailing outfitter. Bergen sailors regularly cross to Shetland and Scotland — technical performance gear is a genuine necessity.",
     5, 8, 9, 5, 5, 7),

    ("Outnorth Norway", "Oslo", "NO", "Outdoor Retailer", "outnorth.no",
     "Technical Sailing,Lifestyle,Accessories",
     "Submit brand for curation review. Emphasise British heritage, technical credentials, premium positioning alongside Arc'teryx/Patagonia tier.",
     "Premium Scandinavian outdoor e-commerce. Full-price, curated brand portfolio. Immediate pan-Scandinavian digital shelf presence.",
     7, 9, 7, 8, 7, 6),

    ("Anton Sport", "Oslo", "NO", "Outdoor Retailer", "anton.no",
     "Lifestyle,Technical Sailing,Accessories",
     "Approach category buyer for sailing/outdoor apparel. Position above mass-market — right tier for HL lifestyle range without brand dilution.",
     "Norway's premium specialist sport retailer, 40+ stores nationwide. Positioned above XXL mass market.",
     8, 7, 7, 7, 6, 6),

    ("Hankø Yacht Club", "Fredrikstad", "NO", "Yacht Club", "hankoyc.no",
     "Technical Sailing,Offshore,Teamwear",
     "Propose club kit programme or official event partner status for Hankø Week. Racing credibility story — Admiral's Cup, Whitbread heritage.",
     "Norway's most prestigious racing venue. Hosts Hankø Week — Scandinavia's premier offshore regatta. International IRC fleet. High brand halo value.",
     5, 10, 10, 5, 10, 6),

    ("Bærum Seilforening", "Bærum", "NO", "Yacht Club", "baerumseilforening.no",
     "Technical Sailing,Teamwear,Lifestyle",
     "Approach club commodore for kit sponsorship or recommended-brand status. Norway's wealthiest municipality — price sensitivity low.",
     "One of Norway's largest clubs by membership. Bærum is Norway's wealthiest municipality. Strong youth and adult racing programmes.",
     5, 9, 9, 6, 7, 7),

    ("Stavanger Seilklubb", "Stavanger", "NO", "Yacht Club", "stavangerseilklubb.no",
     "Technical Sailing,Teamwear,Lifestyle",
     "Club kit programme or recommended-brand approach. Oil-industry professional members are internationally minded and premium-brand receptive.",
     "Stavanger oil-city club. International members from energy sector. High disposable income, internationally minded.",
     5, 9, 9, 6, 7, 7),

    ("Bergen Seilforening", "Bergen", "NO", "Yacht Club", "bergenseilforening.no",
     "Technical Sailing,Offshore,Teamwear",
     "Kit programme or brand recommendation via club newsletter. Offshore sailing culture means technical credentials land well.",
     "Major west-coast club. Bergen offshore crews regularly sail demanding passages to Scotland and North Sea. Technical gear is essential, not aspirational.",
     5, 8, 10, 5, 7, 7),

    ("Christiania Seilforening", "Oslo", "NO", "Yacht Club", "christianiaseilforening.no",
     "Technical Sailing,Teamwear",
     "Approach via regatta sponsorship or kit programme. Founded 1882 — heritage brand narrative resonates.",
     "One of Norway's oldest and most prestigious clubs. Strong Oslo Fjord racing programme, offshore and one-design fleets.",
     4, 9, 9, 5, 8, 7),

    ("Norges Seilforbund / Seilerskolen", "Oslo", "NO", "Sailing School", "seiling.no",
     "Technical Sailing,Teamwear",
     "Approach national federation for kit supply to coaching and training programmes. National squad exposure = disproportionate brand visibility.",
     "Norwegian Sailing Federation training arm. Trains national squad and club coaches. Kit supply gives brand exposure to next generation of Norwegian sailors.",
     4, 8, 9, 4, 9, 5),

    ("Nøtterøy og Tjøme Seilforening", "Tjøme", "NO", "Yacht Club", "ntsf.no",
     "Technical Sailing,Lifestyle,Teamwear",
     "Kit programme pitch. Tjøme is the premium summer sailing hub — lifestyle range as well as technical.",
     "Premium Oslo Fjord summer destination. High concentration of serious sailing families, affluent demographic.",
     4, 9, 9, 7, 6, 7),

    ("Sailing Norway / Norway Yacht Charter", "Bergen", "NO", "Charter", "sailingnorway.no",
     "Lifestyle,Technical Sailing,Accessories",
     "Propose onboard branded kit and charter guest recommendation. Fjord charter clients are high-income international visitors.",
     "Premium fjord charter for international high-income clientele. Branded kit visible to aspirational sailing tourists.",
     4, 9, 8, 8, 6, 7),

    ("Tromsø Seilforening", "Tromsø", "NO", "Yacht Club", "tromsoseilforening.no",
     "Technical Sailing,Offshore",
     "Lead with Arctic sailing credentials of HL offshore range. Underserved by premium brands — whitespace opportunity.",
     "Arctic Norway's most active sailing club. Year-round sailing in extreme conditions. HL offshore/foul weather range is directly relevant.",
     3, 8, 10, 4, 7, 8),

    # =========================================================
    # SWEDEN
    # =========================================================

    ("Naturkompaniet", "Stockholm", "SE", "Outdoor Retailer", "naturkompaniet.se",
     "Technical Sailing,Lifestyle,Accessories",
     "Submit brand for category review alongside Arc'teryx/Patagonia/Helly Hansen tier. Lead with lifestyle jackets and technical mid-layers. 55 stores = highest volume opportunity in Scandinavia.",
     "Sweden's leading premium outdoor specialist, 55 stores nationwide. Already carries Arc'teryx, Patagonia, Helly Hansen. Infrastructure and buyer relationships in place for Henri Lloyd.",
     10, 9, 7, 8, 8, 5),

    ("KSSS (Kungliga Svenska Segel Sällskapet)", "Nacka", "SE", "Yacht Club", "ksss.se",
     "Technical Sailing,Offshore,Teamwear",
     "Club partnership or kit programme. Gotland Runt association = enormous brand visibility. Lead with offshore racing heritage — Admiral's Cup, Whitbread.",
     "Royal Swedish YC, founded 1830. Hosts Gotland Runt — one of Europe's largest offshore races, 1,700+ boats. Most prestigious sailing organisation in Sweden.",
     5, 10, 10, 6, 10, 5),

    ("GKSS (Göteborgs Kungliga Segelsällskap)", "Gothenburg", "SE", "Yacht Club", "gkss.se",
     "Technical Sailing,Offshore,Teamwear",
     "Event sponsorship or club kit programme for Marstrand Race Week. Gateway to Swedish west-coast racing community.",
     "Royal Gothenburg YC. Organises Marstrand Race Week — Sweden's biggest keelboat regatta, international fleets. Key to west-coast sailing market.",
     6, 10, 10, 6, 10, 5),

    ("Svenska Kryssarklubben (SKK)", "Stockholm", "SE", "Yacht Club", "skk.se",
     "Technical Sailing,Lifestyle,Accessories,Offshore",
     "Member shop listing or Kryssaren magazine brand feature. Scale of membership means even modest conversion rate generates significant volume.",
     "National Swedish cruising association, tens of thousands of members. Operates member shop, publishes Kryssaren magazine. Brand endorsement reaches vast quality-conscious cruising audience.",
     8, 8, 9, 7, 9, 6),

    ("Segelshopen", "Stockholm", "SE", "Marine Chandlery", "segelshopen.se",
     "Technical Sailing,Lifestyle,Accessories",
     "Wholesale listing pitch — direct competitor displacement of Gill/Musto position. Lead with offshore and coastal range.",
     "Sweden's best-known specialist sailing retailer. Stocks Helly Hansen, Musto, Gill. Natural home for Henri Lloyd range. Strong online presence with nationwide reach.",
     6, 8, 10, 6, 7, 6),

    ("Outnorth Sweden", "Stockholm", "SE", "Outdoor Retailer", "outnorth.se",
     "Technical Sailing,Lifestyle,Accessories",
     "Brand curation submission. Premium e-commerce reach without physical wholesale requirement.",
     "Premium pan-Nordic outdoor e-commerce. Full-price, curated. High-income audience buying on quality not price.",
     7, 9, 7, 8, 7, 6),

    ("Båtspecialisten", "Stockholm", "SE", "Marine Chandlery", "batspecialisten.se",
     "Technical Sailing,Accessories",
     "Approach national buyer for wholesale listing across all four locations. Multi-site reach in one agreement.",
     "Major Swedish chandlery chain — Stockholm, Gothenburg, Malmö, Uppsala. Multi-site footprint, already stocks sailing apparel.",
     7, 7, 9, 5, 6, 6),

    ("Sandhamns Marina / Seglarhotellet", "Sandhamn", "SE", "Marina", "sandhamn.com",
     "Technical Sailing,Lifestyle,Accessories",
     "Retail concession or recommended-brand arrangement. Sandhamn visibility reaches every serious Swedish sailor.",
     "Sweden's most iconic sailing destination. Gotland Runt finish line. Seglarhotellet retail reaches high-spending sailors and racing tourists.",
     5, 9, 9, 8, 9, 6),

    ("Stockholms Segelsällskap", "Stockholm", "SE", "Yacht Club", "stockholmssegelsallskap.se",
     "Technical Sailing,Teamwear",
     "Kit programme or club recommended brand. Younger ambitious racing demographic — aspirational brand positioning.",
     "Active offshore and one-design racing club. Strong J/24, IRC, offshore programme. Younger ambitious racing sailors who invest in quality gear.",
     4, 8, 9, 5, 7, 7),

    ("Lidingö Segelsällskap (LSS)", "Lidingö", "SE", "Yacht Club", "lss.se",
     "Technical Sailing,Teamwear",
     "Club kit programme. One of Stockholm's wealthiest municipalities — price sensitivity low.",
     "One of Stockholm's largest racing clubs. J/24, Folkbåt, offshore. High member engagement for club kit deals.",
     4, 8, 9, 5, 7, 7),

    ("Sandhamns Segelsällskap", "Sandhamn", "SE", "Yacht Club", "sandhamn.com",
     "Technical Sailing,Teamwear,Offshore",
     "Club partnership at Gotland Runt finish venue. Marquee brand visibility opportunity.",
     "Sandhamn YC — Gotland Runt finish line. Premium spending clientele. Every serious Swedish offshore sailor passes through.",
     4, 9, 10, 5, 9, 6),

    ("IK Eos", "Gothenburg", "SE", "Yacht Club", "ikeos.se",
     "Technical Sailing,Teamwear,Offshore",
     "Kit programme. Complements GKSS approach — covers Gothenburg racing community from two angles.",
     "Founded 1903. Strong offshore tradition on west coast. Experienced serious sailors. Complements not overlaps with GKSS.",
     4, 8, 9, 5, 7, 7),

    ("Fiskebäcks Marina", "Gothenburg", "SE", "Marina", "fiskebacksmarina.se",
     "Technical Sailing,Accessories",
     "Marina retail arrangement or chandlery concession. Gothenburg's major cruising/racing marina.",
     "Gothenburg's major marina hub, base for west coast cruising and racing. Large boat population, captive audience.",
     5, 7, 8, 5, 5, 7),

    # =========================================================
    # DENMARK
    # =========================================================

    ("Hellers Yachtudstyr", "Copenhagen", "DK", "Marine Chandlery", "hellers.dk",
     "Technical Sailing,Lifestyle,Accessories",
     "First priority call in Denmark. Wholesale listing pitch — lead with offshore and coastal range.",
     "One of Denmark's most established sailing gear retailers. Copenhagen base, strong technical sailing reputation.",
     6, 8, 10, 6, 7, 7),

    ("Aarhus Sea Shop", "Aarhus", "DK", "Marine Chandlery", "aarhusseashop.dk",
     "Technical Sailing,Lifestyle,Accessories",
     "Confirm current range stocked — may already carry HL. Ensure full current collection not legacy stock. Negotiate terms and increase range depth.",
     "Aarhus sailing capital retailer. May already stock Henri Lloyd — verify current terms and expand range.",
     5, 7, 9, 6, 6, 8),

    ("Nautisk Udstyr Group", "Various (8 stores nationwide)", "DK", "Marine Chandlery", "TBC",
     "Technical Sailing,Accessories",
     "Approach as group deal — single buyer covers 8 regional stores. High value single-relationship national reach.",
     "Group of 8 regional chandlery stores across Denmark. Single buyer relationship gives national coverage. High leverage single deal.",
     8, 7, 9, 5, 6, 6),

    ("ShipShape", "Copenhagen", "DK", "Marine Chandlery", "TBC",
     "Technical Sailing,Accessories",
     "Wholesale listing. Copenhagen specialist chandlery.",
     "Established Copenhagen chandlery, specialist sailing market.",
     4, 7, 9, 5, 5, 7),

    ("Sport 24", "Nationwide", "DK", "Outdoor Retailer", "sport24.dk",
     "Lifestyle,Technical Sailing,Accessories",
     "Approach category buyer for sailing/outdoor range. Only retailer offering genuine national scale in one Danish agreement. 60+ stores.",
     "Denmark's major premium sport retailer, 60+ stores nationwide. Only prospect offering national scale in one relationship.",
     9, 7, 6, 7, 6, 5),

    ("KDY (Kongelig Dansk Yachtklub)", "Skovshoved, Copenhagen", "DK", "Yacht Club", "kdy.dk",
     "Technical Sailing,Offshore,Teamwear",
     "Club kit programme or official recommended-brand status. Royal warrant association. Denmark's most prestigious sailing contact.",
     "Royal Danish YC. Denmark's most prestigious sailing organisation. Club kit programme or recommended-brand arrangement carries enormous reputational weight.",
     4, 10, 10, 5, 10, 5),

    ("Hellerup Sejlklub", "Hellerup, Copenhagen", "DK", "Yacht Club", "TBC",
     "Technical Sailing,Teamwear",
     "Kit programme or recommended brand. Second most prestigious Copenhagen club — pair with KDY approach.",
     "Second highest-prestige Copenhagen sailing club. Affluent membership, strong racing programme.",
     4, 9, 9, 5, 8, 6),

    ("Aarhus Sejlklub", "Aarhus", "DK", "Yacht Club", "TBC",
     "Technical Sailing,Teamwear",
     "Club kit programme. Aarhus is Denmark's sailing capital — hosted 2018 World Championships. Strong racing culture.",
     "Major Aarhus club in Denmark's sailing capital. 2018 Sailing World Championships host city.",
     4, 8, 9, 5, 8, 7),

    ("Aarhus International Sailing Center", "Aarhus", "DK", "Sailing School", "TBC",
     "Technical Sailing,Teamwear",
     "Kit supply or training partnership. Danish Olympic base — World Sailing Approved. Brand exposure disproportionate to revenue.",
     "Danish Olympic sailing base. World Sailing Approved. Kit supply or partnership = global visibility beyond direct revenue.",
     4, 9, 10, 4, 10, 5),

    ("Roskilde Sejlklub", "Roskilde", "DK", "Yacht Club", "TBC",
     "Technical Sailing,Teamwear",
     "Club kit programme. Roskilde Fjord is major Danish inland sailing hub.",
     "Active club on Roskilde Fjord — major Danish inland sailing hub with large fleet.",
     3, 7, 8, 5, 6, 7),

    ("Rungsted Havn", "Rungsted, North Zealand", "DK", "Marina", "rungstedhavn.dk",
     "Technical Sailing,Lifestyle,Accessories",
     "Marina retail concession or chandlery partnership. Premium north Zealand catchment — some of Denmark's highest household incomes.",
     "Premium north coast marina, affluent Rungsted catchment. High-spending boat owners in one of Denmark's wealthiest coastal areas.",
     5, 8, 8, 7, 6, 6),

    ("Marselisborghavn", "Aarhus", "DK", "Marina", "marselisborghavn.dk",
     "Technical Sailing,Accessories",
     "Marina retail arrangement. Aarhus main marina — high traffic during regatta season.",
     "Aarhus's main marina adjacent to Olympic sailing centre. High footfall during Aarhus regatta season.",
     4, 7, 8, 5, 7, 7),

    ("Marselisborg Sejlklub", "Aarhus", "DK", "Yacht Club", "TBC",
     "Technical Sailing,Teamwear",
     "Club programme. Aarhus Sejlklub cluster — approach Aarhus clubs as a group on the same visit.",
     "Aarhus club close to Olympic sailing centre. Strong racing programme.",
     3, 8, 9, 5, 7, 7),

    ("Skandinavisk Udstyr / Scandinavian Outdoor Denmark", "Copenhagen", "DK", "Outdoor Retailer", "TBC",
     "Lifestyle,Technical Sailing,Accessories",
     "Wholesale listing. Premium outdoor retail positioning — right customer demographic for HL lifestyle range.",
     "Premium Danish outdoor retailer. Quality-conscious customers overlap well with Henri Lloyd lifestyle.",
     5, 8, 6, 7, 6, 6),

    ("Københavns Sejlerskole", "Copenhagen", "DK", "Sailing School", "TBC",
     "Technical Sailing,Teamwear",
     "Instructor kit supply or student recommendation programme. Copenhagen school — volume throughput.",
     "Copenhagen's primary sailing school. Students and instructors are captive retail audience for technical gear.",
     3, 7, 8, 4, 6, 7),

    # =========================================================
    # ITALY
    # =========================================================

    ("YCCS (Yacht Club Costa Smeralda)", "Porto Cervo, Sardinia", "IT", "Yacht Club", "yccs.it",
     "Technical Sailing,Lifestyle,Accessories,Offshore",
     "FIRST PRIORITY IN ITALY. Pursue club partnership, official kit supplier status, or boutique concession in Porto Cervo marina. Bring samples — visual presentation essential in this context.",
     "Single most important Italian account. Aga Khan founded. Ultra-premium. Hosts Maxi Yacht Rolex Cup, Loro Piana Superyacht Regatta. Membership is global ultra-HNWI. Brand association here is transformative.",
     6, 10, 10, 9, 10, 4),

    ("Smeralda Holding / Porto Cervo Marina", "Porto Cervo, Sardinia", "IT", "Marina", "portocervo.com",
     "Lifestyle,Accessories,Technical Sailing",
     "Retail concession or wholesale supply to marina boutique. Separate commercial route from YCCS — both worth pursuing on same visit.",
     "Costa Smeralda marina retail operation. Ultra-premium. International superyacht clientele July-September. HL lifestyle range sits alongside Vilebrequin/Orlebar Brown tier here.",
     6, 10, 8, 10, 9, 5),

    ("Centro Velico Caprera", "La Maddalena, Sardinia", "IT", "Sailing School", "centrovelico.it",
     "Technical Sailing,Teamwear,Accessories",
     "Kit supply deal — Italy's largest school means thousands of students per season. Instructor kit + student recommendation = volume and brand exposure.",
     "Italy's largest sailing school. Thousands of students annually. Kit supply is pure volume play. Located near Porto Cervo — combine with YCCS visit.",
     7, 8, 9, 5, 8, 6),

    ("SVBG / Barcolana", "Trieste", "IT", "Yacht Club", "svbg.it",
     "Technical Sailing,Offshore,Teamwear,Accessories",
     "Official event partner or race village retail concession for October Barcolana. Biggest reach moment in Italian sailing — 2,000+ boats, 100,000+ visitors.",
     "Organiser of Barcolana — world's largest regatta by entries. October annual event. Race village retail concession reaches all of Italian sailing in one weekend.",
     8, 8, 10, 6, 10, 5),

    ("Yacht Club Italiano", "Genoa", "IT", "Yacht Club", "yci.it",
     "Technical Sailing,Offshore,Teamwear",
     "Club partnership or kit programme. Italy's oldest YC, Genoa is Italy's sailing capital — America's Cup history. Heritage brand narrative lands well here.",
     "Italy's oldest and most prestigious yacht club. Genoa is the home of Italian sailing. America's Cup history. Strong offshore racing programme.",
     5, 10, 10, 6, 9, 5),

    ("Fraglia Vela Riva", "Riva del Garda, Lake Garda", "IT", "Yacht Club", "fragliavelariva.it",
     "Technical Sailing,Teamwear,Lifestyle",
     "Club kit programme. Lake Garda is a distinct high-value sub-market — treat as separate cluster from coastal Italy.",
     "Major Lake Garda club. Hosts major international regattas. Lake Garda has huge sailing community from across affluent northern Italy.",
     5, 8, 9, 7, 8, 6),

    ("Circolo Velico Malcesine", "Malcesine, Lake Garda", "IT", "Yacht Club", "TBC",
     "Technical Sailing,Teamwear,Lifestyle",
     "Club kit programme. Pair with Fraglia Vela Riva on same Lake Garda visit.",
     "Major Lake Garda club. Combined with Fraglia covers the full Lake Garda sailing community — huge affluent northern Italian market.",
     4, 8, 9, 7, 7, 6),

    ("Cantieri del Pardo", "Forlì", "IT", "Boatyard", "cantieridelpardo.com",
     "Technical Sailing,Lifestyle,Offshore",
     "Owner club partnership or co-marketing deal with Grand Soleil owner community. Grand Soleil owners are textbook HL customers. Low-cost, high-return engagement.",
     "Builders of Grand Soleil — one of Italy's most respected offshore production yacht brands. Owner demographic perfectly matches Henri Lloyd customer profile.",
     5, 9, 9, 7, 8, 6),

    ("Lega Navale Italiana", "Rome (national)", "IT", "Sailing School", "leganavale.it",
     "Technical Sailing,Teamwear,Accessories",
     "National membership shop listing or regional section kit partnerships. Scale of membership means even modest engagement generates significant reach.",
     "Italy's national sailing association, 200+ branches. Member shop and regional kit supply = enormous potential reach across all of Italy.",
     8, 7, 9, 5, 9, 4),

    ("Circolo della Vela Sicilia", "Palermo", "IT", "Yacht Club", "cvs.it",
     "Technical Sailing,Offshore,Teamwear",
     "Club kit programme. Gateway to Rolex Middle Sea Race participants — international offshore racing audience.",
     "Sicily's premier yacht club. Palermo is the starting point for Rolex Middle Sea Race — international offshore racing audience with premium spending.",
     4, 9, 10, 6, 8, 6),

    ("Sportler", "Bolzano + 50 stores, Northern Italy", "IT", "Outdoor Retailer", "sportler.com",
     "Technical Sailing,Lifestyle,Accessories",
     "Wholesale listing for sailing/outdoor category. 50 stores spanning northern Italy and Austria. Volume distribution channel — right for lifestyle range.",
     "Only multi-brand outdoor retailer on Italy list with genuine scale. 50 stores across Northern Italy and Austria. Distribution channel, not boutique.",
     8, 7, 6, 7, 6, 5),

    ("Yacht Club Adriatico", "Trieste", "IT", "Yacht Club", "ycadmatico.it",
     "Technical Sailing,Teamwear",
     "Club programme. Barcolana host city club — local presence reinforces Barcolana event sponsorship.",
     "Trieste's major yacht club in Barcolana host city. Pair with SVBG/Barcolana approach.",
     4, 8, 9, 5, 7, 7),

    ("Marina di Varazze", "Varazze, Liguria", "IT", "Marina", "marinadivarazze.it",
     "Technical Sailing,Lifestyle,Accessories",
     "Marina retail concession. Key Ligurian stopover for offshore sailors, serious sailing clientele.",
     "Major Ligurian marina. Serious sailing clientele, well-positioned on the offshore racing corridor.",
     4, 7, 8, 6, 6, 6),

    ("Marina Porto Antico", "Genoa", "IT", "Marina", "portoantico.it",
     "Technical Sailing,Lifestyle",
     "Retail presence in Genoa's main marina. Combine with YCI visit.",
     "Genoa's central marina. High footfall from sailors and nautical lifestyle visitors.",
     4, 7, 8, 6, 6, 7),

    ("Federazione Italiana Vela (FIV)", "Rome", "IT", "Sailing School", "federvela.it",
     "Technical Sailing,Teamwear",
     "National squad kit supply or official kit partner agreement. Federation endorsement = brand credibility across all Italian competitive sailing.",
     "Italian Sailing Federation. Supply national squad kit = enormous brand visibility. Federation endorsement carries weight across all Italian clubs.",
     5, 9, 9, 4, 10, 4),

    ("Circolo Nautico Posillipo", "Naples", "IT", "Yacht Club", "cnposillipo.it",
     "Technical Sailing,Teamwear,Lifestyle",
     "Club programme. Naples gateway to southern Italian sailing market. Most prestigious Neapolitan club.",
     "Most prestigious Naples yacht club. Gulf of Naples racing scene. Gateway to southern Italian sailing.",
     4, 9, 9, 6, 7, 6),

    ("Rinascente Sport", "Milan", "IT", "Premium Fashion", "rinascente.it",
     "Lifestyle,Accessories",
     "Approach sporting goods buyer for Milan flagship. HL lifestyle range alongside Kjus, Peak Performance, technical outdoor tier.",
     "Italy's premium department store. Milan flagship has curated sport/outdoor floor. Right demographic for HL lifestyle positioning.",
     6, 9, 4, 9, 7, 5),

    ("Boutiques Porto Cervo / Forte dei Marmi", "Porto Cervo/Forte dei Marmi", "IT", "Premium Fashion", "TBC",
     "Lifestyle,Accessories",
     "Concession or wholesale supply to 2-3 key boutiques. Same visit as YCCS/Smeralda. HL lifestyle alongside Vilebrequin, Orlebar Brown.",
     "Ultra-premium Italian summer resort retail. HL lifestyle jackets and accessories sit naturally here. High-margin, low-volume, strong brand positioning.",
     4, 10, 5, 10, 8, 6),

    ("Yacht Club Sanremo", "Sanremo", "IT", "Yacht Club", "TBC",
     "Technical Sailing,Offshore,Teamwear",
     "Club programme. Giraglia Rolex Cup start/finish — international offshore racing audience.",
     "Riviera club. Giraglia Rolex Cup route passes through. International offshore racing audience, affluent clientele.",
     3, 9, 9, 6, 7, 6),
]


def run():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    inserted = skipped = 0

    for row in PROSPECTS:
        (name, town, cc, outlet_type, website,
         opp_types, approach, priority_notes,
         sc, sp, sm, sl, si, se) = row

        # Score
        opp_score, tier, *_ = score(sc, sp, sm, sl, si, se)

        # Fit flags derived from opp_types
        fits = opp_types.split(',')
        fit_technical  = 1 if 'Technical Sailing' in fits or 'Offshore' in fits else 0
        fit_lifestyle  = 1 if 'Lifestyle' in fits else 0
        fit_teamwear   = 1 if 'Teamwear' in fits else 0
        fit_accessories= 1 if 'Accessories' in fits else 0
        fit_originals  = 0
        fit_archive    = 0
        fit_corporate  = 0
        fit_footwear   = 0

        # Check for duplicate
        existing = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name) = LOWER(?)", (name,)
        ).fetchone()

        if existing:
            skipped += 1
            # Still update opportunity intel if missing
            opp = db.execute("SELECT id FROM opportunities WHERE org_id=?", (existing['id'],)).fetchone()
            if not opp:
                db.execute("""
                    INSERT INTO opportunities
                      (org_id, opportunity_types, fit_technical, fit_lifestyle, fit_originals,
                       fit_archive, fit_corporate, fit_teamwear, fit_accessories, fit_footwear,
                       score_commercial_size, score_premium_pos, score_marine_relevance,
                       score_lifestyle_rel, score_strategic_imp, score_ease_acquisition,
                       opportunity_score, score_tier, recommended_approach, priority_notes,
                       calculated_at, created_at, updated_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """, (existing['id'], opp_types, fit_technical, fit_lifestyle,
                      fit_originals, fit_archive, fit_corporate, fit_teamwear,
                      fit_accessories, fit_footwear,
                      sc, sp, sm, sl, si, se,
                      opp_score, tier, approach, priority_notes,
                      now(), now(), now()))
            continue

        org_id = str(uuid.uuid4())

        db.execute("""
            INSERT INTO organisations
              (id, name, outlet_type, status, country_code, source_primary, source_notes,
               created_at, updated_at)
            VALUES (?,?,?,'PROSPECT',?,?,?,?,?)
        """, (org_id, name, outlet_type, cc,
              'international_research',
              f"International prospect · {town} · {cc}",
              now(), now()))

        # Location
        country_name = COUNTRY_NAMES.get(cc, cc)
        db.execute("""
            INSERT INTO locations
              (org_id, town, country, country_code, location_type, is_primary, created_at, source)
            VALUES (?,?,?,?,'Primary',1,?,'international_research')
        """, (org_id, town, country_name, cc, now()))

        # Opportunity intel
        db.execute("""
            INSERT INTO opportunities
              (org_id, opportunity_types, fit_technical, fit_lifestyle, fit_originals,
               fit_archive, fit_corporate, fit_teamwear, fit_accessories, fit_footwear,
               score_commercial_size, score_premium_pos, score_marine_relevance,
               score_lifestyle_rel, score_strategic_imp, score_ease_acquisition,
               opportunity_score, score_tier, recommended_approach, priority_notes,
               calculated_at, created_at, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (org_id, opp_types, fit_technical, fit_lifestyle,
              fit_originals, fit_archive, fit_corporate, fit_teamwear,
              fit_accessories, fit_footwear,
              sc, sp, sm, sl, si, se,
              opp_score, tier, approach, priority_notes,
              now(), now(), now()))

        # Commercial estimate
        size_map = {10: 5000000, 9: 3000000, 8: 2000000, 7: 1500000,
                    6: 1000000, 5: 700000, 4: 400000, 3: 200000}
        turnover = size_map.get(sc, 300000)
        db.execute("""
            INSERT INTO commercial (org_id, turnover_est_gbp, positioning, created_at, source)
            VALUES (?,?,?,?,?)
        """, (org_id, turnover, 'Premium', now(), 'international_research'))

        inserted += 1

    db.commit()
    db.close()
    print(f"Done: {inserted} new prospects inserted, {skipped} already existed (intel added if missing)")

    # Summary
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    print("\n=== INTERNATIONAL PROSPECTS BY COUNTRY ===")
    for cc in ['NO','SE','DK','IT']:
        rows = db.execute("""
            SELECT COUNT(*) as n,
                   AVG(op.opportunity_score) as avg_score,
                   SUM(CASE WHEN op.score_tier='A' THEN 1 ELSE 0 END) as tier_a,
                   SUM(CASE WHEN op.score_tier='B' THEN 1 ELSE 0 END) as tier_b
            FROM organisations o
            LEFT JOIN opportunities op ON op.org_id = o.id
            WHERE o.country_code = ? AND o.status = 'PROSPECT'
        """, (cc,)).fetchone()
        print(f"  {cc}: {rows['n']} prospects | avg score {rows['avg_score'] or 0:.0f} | Tier A: {rows['tier_a'] or 0} | Tier B: {rows['tier_b'] or 0}")
    db.close()


COUNTRY_NAMES = {
    'NO': 'Norway', 'SE': 'Sweden', 'DK': 'Denmark', 'IT': 'Italy',
    'GB': 'United Kingdom', 'FR': 'France', 'DE': 'Germany', 'NL': 'Netherlands',
    'ES': 'Spain', 'PT': 'Portugal', 'HR': 'Croatia', 'GR': 'Greece',
    'CH': 'Switzerland', 'BE': 'Belgium', 'IE': 'Republic of Ireland',
    'MT': 'Malta', 'PL': 'Poland', 'FI': 'Finland', 'EE': 'Estonia',
    'LT': 'Lithuania', 'GG': 'Guernsey', 'JE': 'Jersey', 'IM': 'Isle of Man',
    'US': 'United States', 'CA': 'Canada', 'AU': 'Australia',
}

if __name__ == '__main__':
    run()
