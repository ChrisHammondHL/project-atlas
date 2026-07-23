"""US sailing/marine prospects for Henri Lloyd Atlas — Market Research Jul 2026.
US is a ~£20m opportunity. Covers online, department stores, outdoor, marine chandlers,
yacht clubs, sailing schools, charter, events, marinas, and premium fashion channels.
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# Tuple: (name, outlet_type, cc, country, town, lat, lng,
#          opp_score, score_marine, score_premium, score_strategic, score_ease,
#          positioning, chain_count, notes)

PROSPECTS = [

    # ── ONLINE ───────────────────────────────────────────────────────────────────
    ('West Marine Online', 'ONLINE', 'US', 'United States', 'Fort Lauderdale', 26.1224, -80.1373,
     95, 10, 10, 10, 8, 'PREMIUM', 240,
     "Dominant US sailing and marine retailer with 240+ stores plus a major e-commerce platform. westmarine.com. "
     "Henri Lloyd partnership unlocks immediate national wholesale distribution across the entire US coastline. "
     "Highest-priority US account — decision-maker engagement should be first move on market entry."),

    ('Amazon US Sailing/Outdoor', 'ONLINE', 'US', 'United States', 'Seattle', 47.6062, -122.3321,
     90, 7, 7, 10, 9, 'MID', 0,
     "Amazon US sailing and outdoor category. Critical for brand visibility and direct-to-consumer reach at scale. "
     "Henri Lloyd presence on Amazon US is table-stakes for any US market entry — sets price anchors and "
     "captures search-driven demand from sailors who already know the brand."),

    ('Defender', 'ONLINE', 'US', 'United States', 'Waterford', 41.3579, -72.1382,
     88, 10, 9, 9, 8, 'PREMIUM', 0,
     "Premier US premium sailing chandlery online (defender.com). Curates top-tier sailing gear and clothing "
     "for serious offshore sailors. Customer base aligns precisely with Henri Lloyd's target demographic — "
     "offshore and bluewater cruisers who invest in quality kit. Strong candidate for curated wholesale listing."),

    ('Sailing Pro', 'ONLINE', 'US', 'United States', 'Annapolis', 38.9784, -76.4922,
     78, 9, 8, 7, 8, 'PREMIUM', 0,
     "Specialty US online sailing retailer (sailingpro.com). Focused product range appeals to club racers and "
     "performance cruisers. Moderate score but clean brand fit — Henri Lloyd technical layers and foul weather "
     "gear sit naturally alongside their existing assortment."),

    ('Layline', 'ONLINE', 'US', 'United States', 'Portsmouth', 36.8354, -76.2983,
     75, 10, 8, 7, 8, 'PREMIUM', 0,
     "Racing gear specialist (layline.com) serving the US one-design and offshore racing community. "
     "High marine relevance — customers are exactly the performance sailors Henri Lloyd's technical range "
     "targets. Good channel for limited-edition and performance-specific product launches."),

    # ── DEPARTMENT STORES ────────────────────────────────────────────────────────
    ('Nordstrom', 'DEPT_STORE', 'US', 'United States', 'Seattle', 47.6085, -122.3359,
     85, 4, 10, 9, 7, 'LUXURY', 350,
     "350-store luxury department store chain, the most important US premium fashion wholesale account. "
     "Henri Lloyd's nautical heritage and premium positioning map onto Nordstrom's lifestyle buyer ethos. "
     "A confirmed Nordstrom listing would validate Henri Lloyd's US luxury channel ambitions and drive "
     "immediate volume across coasts."),

    ("Bloomingdale's", 'DEPT_STORE', 'US', 'United States', 'New York', 40.7614, -73.9726,
     82, 4, 10, 9, 7, 'LUXURY', 55,
     "55-store upscale department store, strong in coastal affluent markets (NYC, Miami, San Francisco). "
     "Bloomingdale's buyer community is well-disposed to performance-heritage sailing brands. "
     "Excellent brand adjacency with existing sailing and nautical sportswear labels."),

    ('Saks Fifth Avenue', 'DEPT_STORE', 'US', 'United States', 'New York', 40.7580, -73.9765,
     80, 3, 10, 9, 6, 'LUXURY', 40,
     "40-store ultra-luxury department store; the prestige fashion address in the US. "
     "Henri Lloyd at Saks would represent top-tier brand positioning and premium price realisation. "
     "Requires refined capsule collection approach — technical sailing with luxury finish."),

    ('Neiman Marcus', 'DEPT_STORE', 'US', 'United States', 'Dallas', 32.7767, -96.7970,
     78, 3, 10, 8, 6, 'LUXURY', 36,
     "36-store luxury retailer with strong customer loyalty programme and affluent US shopper base. "
     "Less coastal-sailing-focused than Nordstrom but high spending power among customers. "
     "Henri Lloyd nautical lifestyle range (crew neck knits, deck shoes adjacency) suits their buyer remit."),

    ('Barneys New York', 'DEPT_STORE', 'US', 'United States', 'New York', 40.7628, -73.9722,
     72, 3, 10, 7, 5, 'LUXURY', 0,
     "Legacy luxury retailer; brand re-emerging via licensing after 2019 bankruptcy. "
     "Lower ease-of-acquisition score reflects trading uncertainty, but the Barneys cachet for "
     "European performance brands remains significant. Monitor revival trajectory."),

    # ── OUTDOOR ──────────────────────────────────────────────────────────────────
    ('REI Co-op', 'OUTDOOR', 'US', 'United States', 'Kent', 47.3809, -122.2348,
     88, 6, 8, 9, 8, 'PREMIUM', 180,
     "180+ store outdoor cooperative with 23 million active members; the definitive US outdoor retail brand. "
     "REI's water sports and sailing category is growing. Henri Lloyd offshore jackets and base layers "
     "position naturally alongside Arc'teryx and Patagonia. Cooperative model means long-term vendor "
     "relationships are sticky once established."),

    ('Bass Pro Shops', 'OUTDOOR', 'US', 'United States', 'Springfield', 37.2090, -93.2923,
     72, 6, 5, 7, 7, 'MID', 170,
     "170-store outdoor and marine retail giant with dominant mid-market US marine share. "
     "Lower premium positioning but enormous reach — 170 stores covering coastal and inland markets. "
     "Opportunity for Henri Lloyd's mid-range technical layers and marine-use accessories "
     "rather than premium foul weather range."),

    ('Patagonia US (wholesale partner)', 'OUTDOOR', 'US', 'United States', 'Ventura', 34.2805, -119.2945,
     70, 7, 8, 7, 5, 'PREMIUM', 0,
     "Patagonia's US wholesale network reaches independent outdoor and sailing specialist retailers "
     "through shared channel infrastructure. Partnership or complementary positioning opportunity "
     "given Patagonia's retreat from certain sailing categories. B-Corp and sustainability narrative "
     "aligns with Henri Lloyd's responsible materials direction."),

    # ── MARINE CHANDLERS ─────────────────────────────────────────────────────────
    ('Bacon Sails & Marine Supply', 'MARINE_CHANDLER', 'US', 'United States', 'Annapolis', 38.9784, -76.4922,
     88, 10, 9, 9, 8, 'PREMIUM', 0,
     "Annapolis institution; serves Chesapeake Bay racing and cruising community including the prestigious "
     "Naval Academy sailing programme. Henri Lloyd foul weather gear and base layers are a natural fit "
     "for their curated sailing clothing section. baconsails.com"),

    ('Fisheries Supply', 'MARINE_CHANDLER', 'US', 'United States', 'Seattle', 47.6144, -122.3482,
     85, 10, 8, 8, 8, 'PREMIUM', 0,
     "Pacific Northwest's premier marine chandlery serving commercial fishing, recreational sailing, "
     "and offshore powerboating. Seattle's proximity to Puget Sound racing and offshore sailing routes "
     "makes this a key West Coast account. fisheriessupply.com"),

    ('Landfall Navigation', 'MARINE_CHANDLER', 'US', 'United States', 'Westbrook', 41.2915, -72.4565,
     85, 10, 9, 8, 8, 'PREMIUM', 0,
     "Connecticut-based premium offshore sailing supplier; longtime Henri Lloyd stockist in some markets. "
     "Specialist in safety equipment and offshore passage gear — perfect alignment with Henri Lloyd's "
     "core offshore foul weather proposition. landfallnavigation.com"),

    ('Annapolis Performance Sailing', 'MARINE_CHANDLER', 'US', 'United States', 'Annapolis', 38.9784, -76.4922,
     85, 10, 9, 9, 8, 'PREMIUM', 0,
     "APS — premier US racing sailing retailer and chandlery with strong one-design racing community ties. "
     "Hosts events, operates technical rigging services, and stocks premium sailing clothing. "
     "Henri Lloyd technical racing layers and offshore gear are core APS product categories. "
     "Annapolis hub connects directly to Newport and East Coast offshore racing circuit. apsltd.com"),

    ('Fawcett Boat Supplies', 'MARINE_CHANDLER', 'US', 'United States', 'Annapolis', 38.9712, -76.5028,
     80, 10, 8, 8, 7, 'PREMIUM', 0,
     "Annapolis family-owned chandlery with loyal local cruising and racing customer base. "
     "Trusted independent retailer; Henri Lloyd clothing placement here reinforces brand credibility "
     "in the Chesapeake / mid-Atlantic market alongside APS. fawcettboat.com"),

    ('Hamilton Marine', 'MARINE_CHANDLER', 'US', 'United States', 'Searsport', 44.4584, -68.9144,
     78, 10, 7, 7, 8, 'PREMIUM', 0,
     "Maine's leading marine chandlery with multiple locations serving the New England cruising and lobster "
     "boat community. Strong offshore sailing heritage. Henri Lloyd's connection to rugged North Atlantic "
     "sailing resonates deeply in the Maine market. hamiltonmarine.com"),

    ('Port Supply', 'MARINE_CHANDLER', 'US', 'United States', 'Watsonville', 36.9102, -121.7569,
     75, 10, 7, 7, 7, 'PREMIUM', 0,
     "West Marine's trade and professional arm servicing commercial marine accounts on the US West Coast. "
     "Reaches boatyards, charter operators, and marine professionals. Strong volume potential for Henri "
     "Lloyd workwear-adjacent technical layers through the West Marine trade channel."),

    # ── YACHT CLUBS ──────────────────────────────────────────────────────────────
    ('New York Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Newport', 41.4901, -71.3128,
     92, 10, 10, 10, 7, 'LUXURY', 0,
     "America's most prestigious yacht club (founded 1844); historic home of the America's Cup for 132 years. "
     "Clubhouses in Newport RI and Manhattan. Henri Lloyd brand partnership or club shop presence here "
     "would be the single most valuable US yacht club endorsement available. nyyc.org"),

    ('San Francisco Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Belvedere', 37.8680, -122.4702,
     88, 10, 9, 9, 7, 'LUXURY', 0,
     "Hosts the Rolex Big Boat Series and world-class San Francisco Bay racing. Gateway to the wealthy "
     "Bay Area sailing community. Henri Lloyd technical gear aligns with the demanding conditions of "
     "San Francisco Bay — one of the world's most challenging race venues. sfyc.org"),

    ('Chicago Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Chicago', 41.8857, -87.6143,
     85, 9, 9, 9, 7, 'LUXURY', 0,
     "Organiser of the Chicago to Mackinac Race — one of the longest freshwater races in the world. "
     "The Midwest's premier sailing institution with an affluent, race-focused membership. "
     "Henri Lloyd offshore race gear is the natural uniform for Mac Race participants. cycinfo.com"),

    ('Cruising Club of America', 'YACHT_CLUB', 'US', 'United States', 'Boston', 42.3601, -71.0589,
     88, 10, 10, 9, 6, 'LUXURY', 0,
     "Organiser of the Newport Bermuda Race (every two years); elite offshore ocean racing membership. "
     "CCA members are exactly Henri Lloyd's target customer — serious offshore sailors with high spending "
     "power on technical gear. Club communication and event partnership routes are high-value. "
     "cruisingclub.org"),

    ('Eastern Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Marblehead', 42.5042, -70.8439,
     85, 10, 9, 9, 7, 'LUXURY', 0,
     "One of New England's oldest and most prestigious yacht clubs (founded 1870); Marblehead is the "
     "historic heart of US offshore sailing. Eastern YC membership overlaps heavily with CCA and NYYC. "
     "Club shop and event brand presence opportunity. easternryc.org"),

    ('St. Francis Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'San Francisco', 37.8057, -122.4478,
     85, 10, 9, 9, 7, 'LUXURY', 0,
     "Hosts the Rolex Big Boat Series (premier West Coast offshore regatta) and the Transpac Race start. "
     "Elite West Coast sailing institution — Henri Lloyd brand positioning matches the ambition of the "
     "St Francis racing programme. sfyc.org / stfyc.com"),

    ('Annapolis Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Annapolis', 38.9784, -76.4922,
     82, 10, 9, 8, 8, 'LUXURY', 0,
     "Hub of Chesapeake Bay racing; host venue for numerous major regattas. Annapolis is the sailing "
     "capital of the US East Coast and AYC sits at its centre. Strong club shop and event activation "
     "opportunity given Henri Lloyd's existing Annapolis chandlery footprint nearby. annapolisyachtclub.org"),

    ('Ida Lewis Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Newport', 41.4851, -71.3269,
     82, 10, 9, 8, 7, 'LUXURY', 0,
     "Newport RI institution (founded 1928) in the heart of US sailing's elite summer circuit. "
     "Named after the legendary lighthouse keeper; prestigious Newport regatta calendar. "
     "Henri Lloyd in Newport is near-essential — the brand's offshore credentials are a perfect fit. "
     "idalewisyc.org"),

    ('Corinthian Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Marblehead', 42.5006, -70.8478,
     80, 10, 8, 8, 7, 'PREMIUM', 0,
     "Active Marblehead-based amateur racing club with a strong one-design fleet programme. "
     "Complements Eastern YC in the Marblehead ecosystem. Member demographic skews younger and "
     "performance-focused — ideal for Henri Lloyd racing layers and technical base layers. corcor.org"),

    ('Larchmont Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Larchmont', 40.9298, -73.7528,
     80, 10, 8, 8, 7, 'LUXURY', 0,
     "Long Island Sound prestigious yacht club north of New York City; affluent Westchester commuter "
     "belt membership. LYC's proximity to New York finance money and active racing programme makes it "
     "a strong club shop and sponsorship target. larchmontycny.org"),

    ('Seattle Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Seattle', 47.6387, -122.3283,
     78, 10, 8, 8, 7, 'PREMIUM', 0,
     "Premier Pacific Northwest yacht club; gateway to Puget Sound offshore racing including the "
     "Swiftsure International Yacht Race. Strong connection to the technically demanding Pacific "
     "Northwest sailing environment — Henri Lloyd storm gear is highly appropriate. seattleyachtclub.org"),

    ('Southern Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'New Orleans', 29.9511, -90.0715,
     75, 9, 8, 7, 7, 'PREMIUM', 0,
     "Oldest yacht club in the US South (founded 1849); active cruising and racing on Lake Pontchartrain. "
     "Gulf of Mexico offshore racing access and an affluent New Orleans membership base. "
     "Represents an underserved Southern US channel for Henri Lloyd. syc.com"),

    ('Houston Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Shoreacres', 29.6241, -95.0241,
     75, 9, 7, 7, 7, 'PREMIUM', 0,
     "Active Gulf Coast racing club; participants in offshore Gulf races and Galveston Bay circuit. "
     "Houston's energy-sector wealthy membership represents high spend potential on premium kit. "
     "Henri Lloyd offshore gear is well-matched to Gulf Coast conditions. houstonyachtclub.com"),

    ('Balboa Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Corona del Mar', 33.5931, -117.8815,
     78, 10, 8, 8, 7, 'LUXURY', 0,
     "Newport Beach CA elite yacht club; part of the Southern California racing circuit alongside LAYC. "
     "Active offshore racing programme to Ensenada and the Pacific. Affluent Orange County membership "
     "base with appetite for premium European sailing brands. balboayachtclub.org"),

    ('Los Angeles Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'San Pedro', 33.7317, -118.2942,
     78, 10, 8, 8, 7, 'LUXURY', 0,
     "Founded 1875; one of the oldest US yacht clubs; organiser of the Transpac Race (LA to Hawaii). "
     "Henri Lloyd at the Transpac start gives brand exposure to the top tier of long-distance offshore "
     "racing. LAYC membership includes serious offshore sailors with premium gear budgets. layc.com"),

    ('Conanicut Yacht Club', 'YACHT_CLUB', 'US', 'United States', 'Jamestown', 41.4993, -71.3715,
     72, 9, 7, 7, 8, 'PREMIUM', 0,
     "Community-oriented club on Narragansett Bay; active dinghy and keelboat racing. "
     "Proximity to Newport makes this a secondary but accessible Newport-circuit account. "
     "Lower score reflects smaller scale but still within the valuable Rhode Island sailing ecosystem. "
     "conanicutyachtclub.org"),

    # ── SAILING SCHOOLS ──────────────────────────────────────────────────────────
    ('US Sailing Center Miami', 'SAILING_SCHOOL', 'US', 'United States', 'Miami', 25.7617, -80.1918,
     82, 9, 8, 8, 8, 'PREMIUM', 0,
     "National training facility for US Sailing in Miami's ideal year-round conditions. "
     "Trains Olympic hopefuls, performance youth sailors, and adult learners. "
     "Henri Lloyd kit supply or club shop partnership reaches aspirational sailors at the "
     "development stage — strong long-term brand building investment. ussailing.org"),

    ('Offshore Sailing School', 'SAILING_SCHOOL', 'US', 'United States', 'Fort Myers', 26.6406, -81.8723,
     80, 9, 8, 8, 8, 'PREMIUM', 0,
     "Florida-based offshore sailing school (Steve and Doris Colgate founded); teaches coastal and "
     "offshore cruising to thousands of Americans annually. Students invest in quality foul weather "
     "gear as part of course preparation — Henri Lloyd is a logical recommended brand. "
     "offshoresailing.com"),

    ('US Naval Academy Sailing', 'SAILING_SCHOOL', 'US', 'United States', 'Annapolis', 38.9820, -76.4862,
     78, 10, 8, 8, 6, 'PREMIUM', 0,
     "World-class sailing programme at the US Naval Academy; trains some of the best offshore sailors "
     "in America. Procurement relationships for kit supply carry prestige endorsement value. "
     "Henri Lloyd connection to naval and offshore sailing tradition is a strong narrative fit. "
     "usna.edu/Sailing"),

    ('Community Boating Inc', 'SAILING_SCHOOL', 'US', 'United States', 'Boston', 42.3604, -71.0724,
     72, 8, 6, 7, 8, 'MID', 0,
     "Boston's most accessible sailing programme on the Charles River Basin; 4,000+ members. "
     "Lower positioning but high volume exposure to Boston's sailing public. "
     "Henri Lloyd visibility through CBI reaches the next generation of US sailors in a key coastal city. "
     "community-boating.org"),

    # ── CHARTER ──────────────────────────────────────────────────────────────────
    ('The Moorings US', 'CHARTER', 'US', 'United States', 'Clearwater', 27.9659, -82.8001,
     85, 9, 9, 9, 7, 'PREMIUM', 0,
     "World's largest charter company; US bookings primarily to BVI/Caribbean fleets. "
     "Henri Lloyd foul weather gear and sailing apparel as charter fleet kit or recommended gear list "
     "reaches thousands of American charter clients annually. moorings.com"),

    ('Sunsail US', 'CHARTER', 'US', 'United States', 'Annapolis', 38.9748, -76.4905,
     82, 9, 8, 8, 7, 'PREMIUM', 0,
     "Major charter operator with US bookings to Caribbean and Mediterranean fleets. "
     "US customers booking through Sunsail are repeat offshore sailors investing in premium kit. "
     "Henri Lloyd kit recommendation or concession partnership through Sunsail's US booking network. "
     "sunsail.com/us"),

    ('BVI Yacht Charters', 'CHARTER', 'US', 'United States', 'Road Town', 18.4273, -64.6200,
     75, 9, 8, 7, 7, 'PREMIUM', 0,
     "BVI-based charter company heavily served by US East Coast customers booking offshore sailing "
     "holidays in the Caribbean. Henri Lloyd technical sailing kit is a high-value add-on sale "
     "for customers preparing for a Caribbean charter. bviyachtcharters.com"),

    ('NauticEd', 'CHARTER', 'US', 'United States', 'Austin', 30.2672, -97.7431,
     70, 7, 7, 7, 8, 'MID', 0,
     "Online sailing education and charter facilitation platform used by tens of thousands of US sailors. "
     "Henri Lloyd affiliate or recommended gear programme through NauticEd's digital channel "
     "reaches a broad, US-wide base of aspiring offshore sailors. nauticed.org"),

    # ── EVENTS ───────────────────────────────────────────────────────────────────
    ('Newport Bermuda Race', 'EVENT', 'US', 'United States', 'Newport', 41.4901, -71.3128,
     90, 10, 10, 10, 7, 'LUXURY', 0,
     "Biennial offshore ocean race Newport RI to Bermuda; one of the world's great ocean races. "
     "600nm blue-water race attracts 200+ boats and 2,000+ serious offshore sailors. "
     "Henri Lloyd title sponsorship or official foul weather gear partnership is the highest-value "
     "single event opportunity in the US offshore racing calendar. bermudarace.com"),

    ('Chicago to Mackinac Race', 'EVENT', 'US', 'United States', 'Chicago', 41.8857, -87.6143,
     88, 9, 9, 9, 8, 'PREMIUM', 0,
     "World's longest freshwater race (333 miles Lake Michigan to Mackinac Island); organised by "
     "Chicago Yacht Club and Mackinac Race Committee. 3,000+ sailors participate annually. "
     "Enormous Midwest reach — Henri Lloyd Mac Race gear line or event sponsorship. cycinfo.com"),

    ('Rolex Big Boat Series', 'EVENT', 'US', 'United States', 'San Francisco', 37.8057, -122.4478,
     88, 10, 9, 9, 7, 'LUXURY', 0,
     "Premier West Coast offshore regatta at St Francis YC in demanding San Francisco Bay conditions. "
     "Rolex association sets a luxury brand precedent — Henri Lloyd adjacent positioning is appropriate. "
     "West Coast elite racing community exposure; official gear or event presence opportunity. stfyc.com"),

    ('Transpac Race', 'EVENT', 'US', 'United States', 'Los Angeles', 34.0522, -118.2437,
     85, 10, 10, 9, 7, 'LUXURY', 0,
     "Los Angeles to Hawaii offshore race (2,225 miles Pacific); organised by Transpac Yacht Club / LAYC. "
     "One of the most challenging offshore races in the world; attracts international elite fleet. "
     "Henri Lloyd offshore race gear is the natural choice for Transpac competitors. "
     "Event partnership yields global offshore sailing brand visibility. transpacyc.com"),

    ('US Sailing Championship Series', 'EVENT', 'US', 'United States', 'Newport', 41.4901, -71.3128,
     85, 9, 9, 9, 8, 'PREMIUM', 0,
     "US Sailing's national championship racing series spanning keelboat, one-design, and offshore classes. "
     "National series sponsorship gives Henri Lloyd consistent year-round presence across the US racing "
     "calendar — multiple events, multiple venues, national media. ussailing.org"),

    ('NYYC Annual Regatta', 'EVENT', 'US', 'United States', 'Newport', 41.4901, -71.3128,
     82, 10, 10, 9, 6, 'LUXURY', 0,
     "The New York Yacht Club's flagship annual regatta in Newport RI waters; elite fleet of IRC, PHRF, "
     "and one-design classes. NYYC regatta presence is the East Coast equivalent of a Cowes Week "
     "brand activation — high-value, exclusive, consistent with Henri Lloyd's offshore heritage. "
     "nyyc.org"),

    ('Block Island Race Week', 'EVENT', 'US', 'United States', 'Block Island', 41.1712, -71.5773,
     82, 10, 9, 8, 8, 'PREMIUM', 0,
     "Popular East Coast offshore regatta based at Block Island RI; several hundred boats, fun "
     "social and competitive atmosphere. Broad reach across East Coast club racing community — "
     "Henri Lloyd event gear and branded hospitality opportunity. blockislandraceweek.com"),

    ('Vineyard Race', 'EVENT', 'US', 'United States', 'Stamford', 41.0534, -73.5387,
     78, 10, 8, 8, 8, 'PREMIUM', 0,
     "Long Island Sound overnight race to Martha's Vineyard and back; organised by Storm Trysail Club. "
     "Hundreds of East Coast offshore sailors; some of the fastest IRC boats in the US fleet. "
     "Sponsorship or gear partnership reaches serious offshore racing community. stormtrysail.org"),

    ('Key West Race Week', 'EVENT', 'US', 'United States', 'Key West', 24.5551, -81.7800,
     85, 9, 9, 9, 8, 'PREMIUM', 0,
     "Major annual offshore regatta in Key West FL (January); attracts 100+ boats including top IRC "
     "and performance cruiser classes from across the Americas. Warm-weather offshore event "
     "with strong media coverage and international participation. keywestraceweek.com"),

    ('Charleston Race Week', 'EVENT', 'US', 'United States', 'Charleston', 32.7765, -79.9311,
     80, 9, 8, 8, 8, 'PREMIUM', 0,
     "South Carolina offshore regatta attracting major IRC and one-design fleets from the Eastern "
     "Seaboard. Growing fast; strong social programme and media reach. Henri Lloyd brand "
     "activation in Charleston reaches the aspirational coastal South Carolina sailing market. "
     "charlestonraceweek.com"),

    # ── MARINAS ──────────────────────────────────────────────────────────────────
    ('Hinckley Yachts', 'MARINA', 'US', 'United States', 'Portsmouth', 43.0718, -70.7626,
     85, 10, 10, 9, 6, 'LUXURY', 6,
     "America's most prestigious yacht builder and marina operator with 6 locations on the East Coast. "
     "Hinckley customers are the apex US sailing consumer — boats start at $500k. "
     "Henri Lloyd premium foul weather gear as recommended Hinckley owner kit is a natural luxury "
     "brand alignment. hinckleyyachts.com"),

    ('Marina del Rey', 'MARINA', 'US', 'United States', 'Marina del Rey', 33.9802, -118.4517,
     80, 9, 8, 8, 7, 'PREMIUM', 0,
     "World's largest man-made small-craft harbour (5,000+ berths); Los Angeles's sailing hub. "
     "Enormous berth count and high-income LA boating community. Henri Lloyd visibility through "
     "marina retail or club partnerships at MDR reaches the entire Southern California sailing market. "
     "marinadelrey.com"),

    ('Sag Harbor Marina', 'MARINA', 'US', 'United States', 'Sag Harbor', 40.9990, -72.2939,
     82, 9, 9, 9, 7, 'LUXURY', 0,
     "Hamptons marina in Sag Harbor NY; extremely affluent clientele from New York finance and media. "
     "Seasonal berthing population is among the highest net-worth sailing communities in the US. "
     "Henri Lloyd premium gear placed at Sag Harbor reaches customers who pay £50k+ for summer berths. "
     "sagharbormarina.com"),

    ('Nantucket Boat Basin', 'MARINA', 'US', 'United States', 'Nantucket', 41.2835, -70.0995,
     82, 9, 9, 9, 7, 'LUXURY', 0,
     "Nantucket Island's premier marina; summer destination for New England's wealthiest sailing families. "
     "Berth waitlist measured in years. Henri Lloyd nautical heritage and premium positioning "
     "aligns with Nantucket's established New England sailing culture. nantucketboatbasin.com"),

    ('Newport Shipyard', 'MARINA', 'US', 'United States', 'Newport', 41.4935, -71.3119,
     80, 10, 9, 8, 7, 'LUXURY', 0,
     "Premier Newport RI superyacht and racing yacht facility; hosts boats preparing for offshore races "
     "and America's Cup campaigns. Superyacht clientele and offshore race teams both represent "
     "high-value Henri Lloyd customers. newportshipyard.com"),

    ('Shelter Island Yacht Basin', 'MARINA', 'US', 'United States', 'Shelter Island', 41.0648, -72.3287,
     78, 9, 8, 8, 7, 'LUXURY', 0,
     "Hamptons-area marina on Shelter Island NY; affluent East End summer sailing community. "
     "Less prominent than Sag Harbor but same ultra-high-net-worth demographic. "
     "Boutique marina shop or seasonal pop-up opportunity for Henri Lloyd in the Hamptons sailing market. "
     "shelterislandyachtbasin.com"),

    # ── PREMIUM FASHION ──────────────────────────────────────────────────────────
    ('J.Crew', 'PREMIUM_FASHION', 'US', 'United States', 'New York', 40.7128, -74.0060,
     75, 3, 7, 8, 7, 'PREMIUM', 450,
     "450-store American preppy/nautical fashion retailer with strong heritage brand narrative. "
     "J.Crew's nautical aesthetic and East Coast sailing culture affinity creates wholesale or "
     "co-branded collaboration opportunity for Henri Lloyd. Their buyer community understands "
     "the sailing lifestyle — potential for curated Henri Lloyd capsule range. jcrew.com"),

    ('Ralph Lauren US Wholesale', 'PREMIUM_FASHION', 'US', 'United States', 'New York', 40.7580, -73.9760,
     72, 3, 10, 8, 5, 'LUXURY', 0,
     "Ralph Lauren's wholesale distribution network reaches 1,000s of US premium fashion accounts. "
     "RL's Polo sailing heritage makes them a competitor but also a potential brand conversation partner. "
     "Henri Lloyd should monitor Ralph Lauren channel relationships for complementary positioning "
     "opportunities where RL focuses on fashion and HL on technical performance. ralphlauren.com"),

    ('Vineyard Vines', 'PREMIUM_FASHION', 'US', 'United States', 'Stamford', 41.0534, -73.5387,
     70, 4, 7, 7, 7, 'PREMIUM', 0,
     "American lifestyle brand built on nautical/Vineyard sailing heritage; 100+ retail stores. "
     "Vineyard Vines occupies the aspirational sailing lifestyle space — less technical than Henri Lloyd "
     "but overlapping customer demographic. Co-branded limited edition or wholesale product complement "
     "could reach Vineyard Vines's established US sailing lifestyle customer base. vineyardvines.com"),
]


def score_marine(outlet_type, opp_score):
    marine_types = {'ONLINE', 'MARINE_CHANDLER', 'YACHT_CLUB', 'SAILING_SCHOOL', 'CHARTER', 'EVENT', 'MARINA'}
    return 10 if outlet_type in marine_types else (6 if outlet_type == 'OUTDOOR' else 3)


def main():
    db = sqlite3.connect(DB_PATH)
    inserted = skipped = 0

    for row in PROSPECTS:
        (name, outlet_type, cc, country, town, lat, lng,
         opp_score, score_marine, score_premium, score_strategic, score_ease,
         positioning, chain_count, notes) = row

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
               VALUES (?, ?, ?, ?, 'ACTIVE', 'ENRICHED', 'Market Research Jul 2026', ?, ?)""",
            (org_id, name, outlet_type, cc, notes, chain_count if chain_count > 0 else None)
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
               VALUES (?, ?, ?, 'TIER_1', ?, ?, ?, ?, ?)""",
            (opp_id, org_id, opp_score,
             score_marine, score_premium, score_strategic, score_ease,
             notes[:200])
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
    print("US TIER_1 prospects by score:")
    for r in db2.execute("""
        SELECT o.name, o.outlet_type, op.opportunity_score
        FROM organisations o
        JOIN opportunities op ON op.org_id = o.id
        WHERE o.country_code = 'US' AND o.data_quality = 'ENRICHED'
        ORDER BY op.opportunity_score DESC, o.outlet_type
    """).fetchall():
        print(f"  {int(r[2]):3d}  {r[1]:<22s}  {r[0]}")

    total_us = db2.execute(
        "SELECT COUNT(*) FROM organisations WHERE country_code='US'"
    ).fetchone()[0]
    print(f"\nTotal US organisations in Atlas: {total_us}")
    db2.close()


if __name__ == '__main__':
    main()
