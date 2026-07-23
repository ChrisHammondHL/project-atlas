#!/usr/bin/env python3
"""
Direct import of all Henri Lloyd B2B Shopify companies into the Atlas pipeline.
All company data embedded — no external API calls needed.
Run: python3 b2b_direct_import.py
"""
import sqlite3, uuid, os
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

SKIP = ['henri lloyd', 'hl marketing', 'hl sponsorship', 'hl warranty',
        'hl samples', 'henri-lloyd internal', 'ecom warranty',
        'henri lloyd - test', '(old)', 'do not use', 'sailforce - do',
        'patrik simonsson']  # internal HL employee personal accounts

# (shopify_id, name, spent, orders, updated_at, email, country)
COMPANIES = [
    ("14368604506","1851 TRUST",0,0,"2026-04-07","megan.cliff@1851trust.org.uk","GB"),
    ("14380007770","80s Casual Classics",68586,5,"2026-04-07","ian@80scasualclassics.co.uk","GB"),
    ("14369489242","A.SAMPAIO & FILHOS TEXTEI S.A.",0,0,"2026-04-07","ppalmeira@asampaio.pt","PT"),
    ("14349828442","A1 MARINE ELECTRONICS LTD",0,0,"2026-04-07","james@a1marine.co.uk","GB"),
    ("17623023962","aan de kade",2132,1,"2026-05-20","facturen.adk@gmail.com","NL"),
    ("14349926746","AB VOLVO PENTA",0,0,"2026-04-14","axel.guth@volvo.com","SE"),
    ("14369849690","Abersoch Boatyard Ltd",22494,12,"2026-04-29","sales@abersochboatyard.com","GB"),
    ("14349893978","AC HOUSE BARCELONA S.L.U.",0,0,"2026-04-07","patricia.aniento@americascupexperience.com","ES"),
    ("14349861210","Acceleration Driver Development Ltd",6153,2,"2026-04-27","fraser@addmanagement.co.uk","GB"),
    ("15273984346","Active marin & outdoor Ltd",42536,18,"2026-04-07","heikki@marinoutdoor.com","FI"),
    ("27371864410","Adamson International",144,1,"2026-07-16","paul@pauladamson.com","GB"),
    ("14372340058","ADELA MANAGEMENT LTD",0,0,"2026-04-07","orders@jbayachts.com","US"),
    ("20120469850","AerCap UK Aviation Limited",24184,4,"2026-04-07","dtrottier@aercap.com","GB"),
    ("14349959514","AKA Restaurants Colwell Ltd",18271,2,"2026-04-07","matt@aka-restaurants.co.uk","GB"),
    ("14364082522","Al Ramadan",304,1,"2026-04-07","al@playbigger.com","US"),
    ("14364279130","ALICE MOORE RACING",0,0,"2026-04-07","alice.moore983@mod.gov.uk","GB"),
    ("22347809114","Alisons LTD",1902,1,"2026-03-16","Alisonsltd@hotmail.co.uk","GB"),
    ("22867018074","Alpine Room / Yacht Equipment",1485,1,"2026-04-10","admin@alpineroom.co.uk","GB"),
    ("14349992282","AMAMUS LIMITED",0,0,"2026-04-14","tim@amamus.coffee","GB"),
    ("14350025050","ANCASTA INTERNATIONAL BOAT SALES LTD",0,0,"2026-04-07","lucyfrost@ancasta.com","GB"),
    ("14368702810","ANDARK PROMOTIONS LTD",22456,7,"2026-05-10","pauline@andark.co.uk","GB"),
    ("14350057818","Andrew Simpson Foundation",4597,7,"2026-04-07","rob@andrewsimpsonfoundation.org","GB"),
    ("14364508506","ANTOINE POUVREAU",0,0,"2026-04-07","antoine.pouvreau@icloud.com","FR"),
    ("14386135386","Apparel",7830,2,"2026-04-07","apparelcrewe@yahoo.co.uk","GB"),
    ("14355628378","APPARENT AS",0,0,"2026-04-07","tim@apparent.no","NO"),
    ("14350090586","AQUAFAX (ARLEIGH INT LTD)",0,0,"2026-04-14","andras.bakody@aquafax.co.uk","GB"),
    ("14350123354","ARCHER MARKETING",0,0,"2026-04-14","purchasing@archergifts.com","GB"),
    ("14380499290","Ardfern Yacht Centre Ltd",1270,2,"2026-04-07","lyn@ardfernyacht.co.uk","GB"),
    ("14364475738","ARDMOOR LTD",0,0,"2026-04-07","anthony.stodart@ardmoor.co.uk","GB"),
    ("16797532506","Association Une Transat pas si Mini",1619,2,"2026-04-14","","FR"),
    ("14366769498","ASTON HARALD SPORTS AB",0,0,"2026-04-07","jakob.wilson@astonharald.com","SE"),
    ("14355005786","ATHENA RACING LIMITED",0,0,"2026-04-07","lucy.olden@ineosbritannia.com","GB"),
    ("14447804762","Atlantis Marine Power Limited",303,1,"2026-04-07","sam@atlantismarine.com","GB"),
    ("14670004570","Avon Boating Ltd",3911,2,"2026-04-07","gerard.walmsley@avon-boating.co.uk","GB"),
    ("21663252826","Axcom Limited",1045,2,"2026-01-07","alex@axcom.co.uk","GB"),
    ("14446625114","BA Technologies Ltd",10000,6,"2026-04-07","becky.piesina@bartechnologies.uk","GB"),
    ("22141927770","Barefoot Marine Ltd",0,0,"2026-03-03","Patrick@barefoot.ie","IE"),
    ("14422016346","Battagli Alessandro Srl",8237,4,"2026-04-07","import@battagli.it","IT"),
    ("14380007770","Beaumaris Clothing Co",33159,18,"2026-04-07","beaumarisclothingcompany@gmail.com","GB"),
    ("14386266458","bekleidung.ch AG",253,1,"2026-04-07","milo@goldener.ch","CH"),
    ("18258067802","Better Stuff Limited",4808,2,"2026-06-22","Kasey@artifactsapparel.co.uk","GB"),
    ("14423851354","Bettina Spring",1066,2,"2026-04-07","bs@bettinaspring.ch","CH"),
    ("17623056730","BEVIP FASHION LIMITED (BRONX)",13839,5,"2026-04-07","AMA@BRONXCLOTHING.CO.UK","GB"),
    ("17177313626","Bigweathergear",87506,36,"2026-05-10","Jay@bigweathergear.com","US"),
    ("21776662874","Bigweathergear",74916,7,"2026-06-03","robm@bigweathergear.com","US"),
    ("14350254426","BLACKROCK YACHTING LTD",1892,4,"2026-04-27","karen@bryachting.co.uk","GB"),
    ("14350287194","BLUR MANAGEMENT AB",0,1,"2026-04-07","peter@blur.se","SE"),
    ("14372503898","Boatworks+ Limited",6365,7,"2026-06-26","claire.peach@boatworks.gg","GG"),
    ("23335305562","Boomerang Ed Ltd",5618,2,"2026-05-08","garfields@boomerangmedia.co.uk","GB"),
    ("17622073690","Bootcentrum",2205,3,"2026-04-07","info@bootcentrum.nl","NL"),
    ("23210164570","Boots- und Yachtservice Sichert",518,1,"2026-07-09","info@yachtservice-hh.de","DE"),
    ("14369390938","BOSUNS LOCKER",0,0,"2026-04-07","peter@bosunslockerchandlery.co.uk","GB"),
    ("23431610714","Botnia Marin Oy Ab",13196,1,"2026-05-12","martina.carpelan@targa.fi","FI"),
    ("14350319962","BOX PR LTD",6610,5,"2026-04-07","lou@boxpr.co.uk","GB"),
    ("17833754970","Brandinc Limited",2481,1,"2026-04-07","jake.tombs@brandinc.com","GB"),
    ("18717213018","British Boating Magazine",470,2,"2026-04-07","daniel@britishboatingmagazine.com","GB"),
    ("14364016986","Buckley Menswear",9829,11,"2026-04-07","accounts@buckleymenswear.co.uk","GB"),
    ("24430641498","C-Quip Ltd",658,1,"2026-06-11","icooke@cquip.com","GB"),
    ("14380302682","Calandras Menswear Ltd",1413,1,"2026-04-07","calandrasmenswear@icloud.com","GB"),
    ("14386168154","Calipso Group di Colla Riccardo",52774,54,"2026-04-07","commerciale@calipsogroup.eu","IT"),
    ("14662828378","Crew A La Mode Ireland Limited",34304,15,"2026-04-07","chloe.demier@crewalamode.com","IE"),
    ("14350451034","CREWKIT.CO.UK",49930,78,"2026-04-07","jo@crewkit.co.uk","GB"),
    ("21687402842","Crowley's Yacht Yard",14232,4,"2026-04-07","nfugate@crowleys.com","US"),
    ("21186380122","Cyclops Marine Ltd",3240,2,"2026-04-07","ben.hazeldine@cyclopsmarine.com","GB"),
    ("17653858650","Dale Sailing Co Ltd",9873,5,"2026-04-07","Jamiepicton@dale-sailing.co.uk","GB"),
    ("14432272730","Dennett Boat Builders",11386,6,"2026-04-07","INFO@DENNETTBOATBUILDERS.CO.UK","GB"),
    ("14366441818","Denny of Southwold Ltd",1743,1,"2026-04-07","info@dennyofsouthwold.co.uk","GB"),
    ("14364705114","Designerwear Intl",7764,2,"2026-04-07","ben@designerwear.co.uk","GB"),
    ("14381744474","Marine AI Ltd",5191,4,"2026-04-07","emily.witherden@marineai.co.uk","GB"),
    ("14386233690","Marine Super Store Ltd",141442,34,"2026-04-07","ben@marinesuperstore.com","GB"),
    ("14672888154","Maritiem Hoorn",16806,9,"2026-04-29","","NL"),
    ("23064117594","Market Elit",21963,11,"2026-04-22","tomasz.augustyniak@marketelit.pl","PL"),
    ("14380630362","Give Us A Wave",1715,4,"2026-04-07","timjamesstone@gmail.com","GB"),
    ("14367785306","Glassoracle T/A EQVVS",29260,12,"2026-04-30","lina@eqvvs.co.uk","GB"),
    ("15918039386","Goldstone Projects Limited",4038,4,"2026-04-14","","FI"),
    ("17618305370","Green Light Print Solutions",3247,4,"2026-04-07","damon@greenlightps.com","GB"),
    ("14369620314","Grewalz Partners",6958,3,"2026-04-07","","GB"),
    ("14380695898","J.P Morgan SE - London Branch",1578,3,"2026-04-07","maxwell.j.scott@jpmorgan.com","GB"),
    ("14355104090","JUNIOR OFFSHORE GROUP",1320,2,"2026-04-07","myjog@jog.org.uk","GB"),
    ("14407860570","JUNIOR OFFSHORE GROUP",1290,1,"2026-04-07","Cat.platts@jog.org.uk","GB"),
    ("22454042970","K&A Katarzyna Cieślińska",14646,8,"2026-03-24","kontakt.kanda@gmail.com","PL"),
    ("14366507354","Kai Mare j.d.o.o.",4495,2,"2026-04-27","info@mare.com.hr","HR"),
    ("14370439514","KILDALE MARINE LTD",3504,4,"2026-04-16","sales@kildalemarine.co.uk","GB"),
    ("14369751386","Kip Marina",6149,6,"2026-04-07","rose@kipmarina.co.uk","GB"),
    ("14351139162","KLINGENBERG A/S",774,2,"2026-04-07","nh@klingenberg.dk","DK"),
    ("14699004250","Kongelig Norsk Seilforening",34589,4,"2026-05-10","bard.spilling@kns.no","NO"),
    ("16586670426","L H Morgan & Sons (Marine) Ltd",5354,1,"2026-04-07","mandy@morganmarine.com","GB"),
    ("14427128154","La Casa Della Divisa",1561,5,"2026-07-19","ordini@casadelladivisa.it","IT"),
    ("15737454938","LEAVIT INC.",40937,18,"2026-04-07","nishimura@leavit.co.jp","JP"),
    ("22275588442","Lina-Marie Bienmüller",2693,1,"2026-03-11","lina.bienmueller@gmx.net","DE"),
    ("19577209178","LITANA GROUP",8780,3,"2026-04-07","","LT"),
    ("14364377434","LONDON BUSINESS SCHOOL",3235,6,"2026-04-07","shoffmann.mim2026@london.edu","GB"),
    ("14380794202","London Business School Alumni Sailing Club",16549,5,"2026-04-07","rcotterill.mba2004@london.edu","GB"),
    ("14351204698","LOOE SAILING CLUB",1147,2,"2026-04-07","colincrabb499@btinternet.com","GB"),
    ("14386495834","Loofe's",9401,8,"2026-07-10","phoenixretailltd@gmail.com","GB"),
    ("14351237466","LOUCLAYTONYACHTING",397,1,"2026-04-07","louclaytonyachting@gmail.com","GB"),
    ("14370636122","Lovemerry Ltd T/A The Lost Boys",27602,7,"2026-04-14","thelostboys8@gmail.com","GB"),
    ("21442298202","LV Yachting Limited",3092,9,"2026-04-07","","GB"),
    ("14351335770","LYMINGTON YACHT HAVEN",2338,9,"2026-05-11","havenmasters@lymingtonyachthaven.com","GB"),
    ("17504567642","M A GRIGG (AGRICULTURAL) LTD",7379,7,"2026-05-05","anna@magrigg.com","GB"),
    ("14363984218","Mainline Menswear",66075,8,"2026-04-07","accounts@mainlinemenswear.co.uk","GB"),
    ("14365688154","Maldon Chandlery",18471,45,"2026-06-18","chandlery@marinestore.co.uk","GB"),
    ("14443938138","Maria Alejandra Andrade",2053,3,"2026-04-07","alejandra.andradebp@gmail.com","ES"),
    ("14423458138","SBAM urls",17521,3,"2026-04-07","fornaro77@gmail.com","IT"),
    ("22300885338","Scheepswerf de Breedendam Shop B.V.",8850,4,"2026-03-13","kelly@scheepswerfdebreedendam.nl","NL"),
    ("14448787802","JP Morgan Chase",23515,3,"2026-05-10","robert.nb.moscardini@jpmorgan.com","GB"),
    ("14372110682","Equipyacht S.L.",122075,74,"2026-05-10","dorota.nazaruk@equipyacht.com","ES"),
    ("21882306906","Erlandsons Brygga AB",105137,10,"2026-06-08","oskar.levander@erlandsonsbrygga.se","SE"),
    ("23208001882","EnCircle 360",11121,4,"2026-05-10","naomh@atlanticshackleton.org","IE"),
    ("14666858842","EQT Partners AB",6059,2,"2026-04-27","eqt.invoices@eqtpartners.com","SE"),
    ("14424113498","Exit Menswear",9238,4,"2026-04-14","","GB"),
    ("14350713178","F50 League GB Limited",43675,3,"2026-05-10","theeks@sailgp.com","GB"),
    ("14354973018","F50 TEAM GB LTD",1242,1,"2026-04-27","arowland@emiratesgbrsailgp.com","GB"),
    ("14370308442","Falis 2014 Srl",213756,21,"2026-05-10","simona.ragone@falis2014.com","IT"),
    ("22491234650","Fifty North Group Ltd",315,2,"2026-03-26","marcel@fifty-north.com","GB"),
    ("27278803290","Flexiteek International Limited",4380,1,"2026-07-14","emily.lofthouse@flexiteek.com","GB"),
    ("14370177370","Flugger Marine Oy",1865,2,"2026-04-07","shalagin.alexander@gmail.com","EE"),
    ("27090354522","Four Seasons Yacht Charter",2360,1,"2026-07-10","fourseasonscharter@icloud.com","GB"),
    ("14364541274","Fox's Chandleries Ltd",3833,9,"2026-04-21","clothing@foxschandlery.com","GB"),
    ("16586539354","G&G Outfitters Ink",5072,3,"2026-04-07","dtrevathan@ggoutfitters.com","US"),
    ("18644205914","Gill Instruments Limited",2426,3,"2026-04-07","jane.sennett@gill.group","GB"),
    ("14367687002","E P BARRUS LTD",2011,2,"2026-04-07","laura.grossmann@barrus.co.uk","GB"),
    ("14380204378","Eadon Enterprise Ltd t/a Union",9256,6,"2026-04-07","richardunion1077@gmail.com","GB"),
    ("18528141658","ECOM WARRANTY",4413,74,"2026-04-14","Harry.keen@henrilloyd.com","GB"),  # internal - will be skipped
    ("14683472218","emep engineering gmbh",2805,2,"2026-04-07","ekrem.maloku@emep.ch","CH"),
    ("14379155802","Emerald Trading B.V.",35039,34,"2026-04-27","john@emeraldtrading.nl","NL"),
    ("15628304730","Emsworth Yacht Harbour Ltd",1213,4,"2026-04-07","emma@emsworth-marina.co.uk","GB"),
    ("14350614874","EDWARDS LIFESCIENCES",0,0,"2026-04-07","dominic_jones@edwards.com","GB"),
    ("14369063258","Compass Yachtzuberhor",42269,156,"2026-04-27","ole.fischer@compass24.de","DE"),
    ("14355595610","CONCEPTS & ASSOCIATES",34186,5,"2026-05-10","tim@conceptsusa.com","US"),
    ("21074280794","Craobh Marina Ltd",4871,3,"2026-04-07","Sheila@avidprojectsltd.com","GB"),
    ("14662828378","Crew A La Mode Ireland Limited",34304,15,"2026-04-07","chloe.demier@crewalamode.com","IE"),
    ("14350451034","CREWKIT.CO.UK",49930,78,"2026-04-07","jo@crewkit.co.uk","GB"),
    ("21687402842","Crowley's Yacht Yard",14232,4,"2026-04-07","nfugate@crowleys.com","US"),
    ("21186380122","Cyclops Marine Ltd",3240,2,"2026-04-07","ben.hazeldine@cyclopsmarine.com","GB"),
    ("14369947994","CK Hulo Pty Ltd",175268,53,"2026-05-10","sales@henrilloyd.com.au","AU"),
    ("14367949146","CLUBSWAN RACING SRL MARKETING",1906,10,"2026-04-07","luisa.bambozzi@nautorswan.com","IT"),
    ("14364770650","COLUMBUS MARINE",2333,3,"2026-04-07","bo@columbus-marine.dk","DK"),
    ("14350582106","DSM",3874,4,"2026-04-07","nigel@dsm-group.co.uk","GB"),
    ("14369882458","DUNCAN YACHT CHANDLERS",1184,4,"2026-06-08","info@duncanyachtchandlers.co.uk","GB"),
    ("14380663130","Dometic UK Blind Systems Ltd",13544,3,"2026-04-07","jacques.boishu@dometic.com","GB"),
    ("21655552346","DP Parker Inc",4421,2,"2026-01-14","sherry@dpparkerinc.com","US"),
    ("23553540442","Doyle Sails Solent Ltd",834,4,"2026-05-15","emily.pickard@doylesails.com","GB"),
    ("14350909786","HATTIERS RUM",0,0,"2026-04-14","ashley.swain@hattiers.com","GB"),
    ("14395572570","Howden Group Services Limited",9108,5,"2026-04-07","Jude.Fry@howdengroup.com","GB"),
    ("16251847002","Howden Specialty Lux Germany Branch",458,1,"2026-04-07","wolfram.schultz@howdenre.com","GB"),
    ("24453415258","HSBC Sailing Club",2833,1,"2026-06-12","pennythiara@hsbc.com","GB"),
    ("14434140506","HL Marketing",49769,158,"2026-05-10","Emilia.Renshaw@henrilloyd.com","GB"),  # internal
    ("14368932186","HL SPONSORSHIP",160841,230,"2026-05-10","","GB"),  # internal
    ("15827304794","HL Warranty",6065,43,"2026-04-14","seama.khatun@henrilloyd.com","GB"),  # internal
    ("21856321882","Horners Limited T/A AN-X",3333,4,"2026-02-16","admin@an-x.co.uk","GB"),
    ("14462517594","Hotcat Media Ltd",2654,1,"2026-04-07","hotcatmedia@icloud.com","GB"),
    ("14676132186","Island Trading Ltd",15119,2,"2026-04-14","","BM"),
    ("14686781786","Isle of Wight Distillery Ltd",2135,1,"2026-04-07","kateryna@isleofwightdistillery.com","GB"),
    ("14351565146","Navico Group EMEA B.V.",187677,21,"2026-07-19","joe.powell@navicogroup.com","NL"),
    ("14369554778","Nautilus Yacht Equipment",217638,68,"2026-06-05","procurement@nautilus.gr","GR"),
    ("14371914074","Nautor Swan Global Service SL",11866,5,"2026-07-19","giulia.landucci@nautorswan.com","ES"),
    ("22051291482","Nautor Swan Global Service S.L.",474,3,"2026-02-26","andrea.santana@nautorswan.com","ES"),
    ("15002318682","Nautor Swan",2767,2,"2026-04-07","garren.erlenbusch@nautorswan.com","FI"),
    ("14379745626","Next Generation Clothing Ltd",28639,10,"2026-04-07","the157store@hotmail.co.uk","GB"),
    ("18535383386","Norcap Oy / Marine Kauppa",39047,13,"2026-05-10","sebastian.kindstedt@norcap.fi","FI"),
    ("22136684890","Norfolk Broads Direct LTD",41049,8,"2026-03-03","Oliviak@broads.co.uk","GB"),
    ("14364049754","NORFOLK MARINE",1632,1,"2026-04-07","sales@norfolkmarine.co.uk","GB"),
    ("14401600882","One Design Center Sweden",17342,9,"2026-04-28","ulrik@onedesigncenter.se","SE"),
    ("14676164954","Nicholson yachts Ltd",3123,2,"2026-04-07","Mike@nicholsonyachts.com","GB"),
    ("22244852058","Oliver Dix",14240,3,"2026-03-09","ollydix@hotmail.com","GB"),
    ("14351892826","Purple Patch (Hamble) Ltd",74005,32,"2026-05-10","georgie@purplepatchhamble.com","GB"),
    ("14684619098","Pure sailing",12863,5,"2026-04-07","lars.hidde@architekten-htp.de","DE"),
    ("15124660570","Rodin Motorsport Ltd",47242,7,"2026-05-10","charlotte.wright@rodinmotorsport.com","GB"),
    ("14379778394","RD1 Clothing Ltd",21219,6,"2026-04-07","rd1_clothing@hotmail.com","GB"),
    ("21987524954","RIPARD LARVAN & RIPARD LTD",13618,6,"2026-02-23","RRIPARD@RLRYACHTING.COM","MT"),
    ("17237311834","Rock Marine Services Ltd",3382,3,"2026-04-22","accounts@rockmarineservices.co.uk","GB"),
    ("22051357018","Nautor Swan Global Service UK",0,0,"2026-03-03","Scott.dawson@nautorswan.com","GB"),
    ("14423785818","Spirit Yachts Holdings Ltd",5236,5,"2026-04-07","helen@spirityachts.com","GB"),
    ("14380171610","Sailforce Partnership Ltd",2141,15,"2026-04-07","dclarke@sail-force.com","GB"),
    ("21737996634","Sailor24.pl",4302,10,"2026-01-28","m.kubik@sailor24.pl","PL"),
    ("14367261018","Salcombe Boatstore Ltd",4062,2,"2026-04-07","jon@salcombeboatstore.co.uk","GB"),
    ("14366638426","Seawood Chandlery",11850,9,"2026-04-07","info@seawoodchandlery.com","GB"),
    ("14352384346","SM GROUP (EUROPE) LTD",6840,1,"2026-04-07","adamp@smgeurope.com","GB"),
    ("14355464538","SMALLWOOD'S YACHTWEAR",4720,13,"2026-07-19","purchasing@smallwoods.com","US"),
    ("14353301850","SMALLWOOD'S YACHTWEAR (EUROPE)",1342,3,"2026-06-09","smepurchasing@smallwoods.com","FR"),
    ("21311193434","Skippo AB",2805,1,"2026-04-07","felix@skippo.io","SE"),
    ("21191557466","Sky International",5081,1,"2026-04-07","orders@sky-international.com","HK"),
    ("17869537626","Sirius-Werft GmbH",10539,2,"2026-04-07","einkauf@sirius-yachts.com","DE"),
    ("14370505050","South Pier Marine Ltd",21917,9,"2026-06-09","sue.levesconte@southpiermarine.com","JE"),
    ("14365360474","SPORTPURSUIT",2310,1,"2026-05-18","daniel.price@sportpursuit.co.uk","GB"),
    ("22007939418","Sportica Oy / Intersport Sello",11670,3,"2026-03-20","kati.juslen@intersport.fi","FI"),
    ("21770994010","INTERSPORT FINLAND OY",5778,2,"2026-03-20","jarkko.tossavainen@kesko.fi","FI"),
    ("18535350618","MIKATI OY / INTERSPORT SUOMENOJA",8561,4,"2026-04-07","kati.heikkila@intersport.fi","FI"),
    ("22674440538","Varuste.net",8596,2,"2026-04-02","17022863@scan.netvisor.fi","FI"),
    ("14372077914","Trendpoint Oy",67495,30,"2026-05-10","johan.uunila@gmail.com","FI"),
    ("14377582938","Twoje Media Sp. z o.o.",19792,7,"2026-04-07","witold.zytka@jachting.com.pl","PL"),
    ("14380466522","Tyrell Heavy Industries Ltd (Morston)",16043,7,"2026-04-07","regpug@icloud.com","GB"),
    ("14353039706","UKSA",47804,12,"2026-05-10","charlie.fairclough@uksa.org","GB"),
    ("14368571738","VDM-REYA",143011,47,"2026-05-10","may.charles@vdm-reya.com","FR"),
    ("14352352578","Simpson Thacher & Bartlett LLP",7060,2,"2026-04-07","jhamlen@stblaw.com","GB"),
    ("14369227098","Terraces Menswear",23446,7,"2026-04-07","paddy@terracesmenswear.co.uk","GB"),
    ("14655661146","The Boat Club",4586,4,"2026-06-22","natalie@theboatclub.com","GB"),
    ("14352843098","THE BROWN & CARROLL WORKS",3306,1,"2026-05-13","kevin.watts@brown-carroll.co.uk","GB"),
    ("14715584858","The Cirdan Sailing Trust",10138,3,"2026-04-07","ed@cirdantrust.org","GB"),
    ("14352875866","THE GREAT BRITISH VALETING COMPANY",1706,4,"2026-04-07","rhian@gbvaleting.co.uk","GB"),
    ("14379975002","The Highlands Online",10994,3,"2026-04-07","natasha@pacepartnershiplondon.com","GB"),
    ("14352908634","THE SUPERYACHT SHOP",1509,2,"2026-04-07","penny@thesuperyachtshop.com","GB"),
    ("14365032794","The Modern Draper Ltd",3564,2,"2026-04-07","chris.terry@themoderndraper.co.uk","GB"),
    ("14368178522","The Modfather Clothing Co Ltd",6609,2,"2026-04-07","mariowarner@hotmail.co.uk","GB"),
    ("14661189978","The Bristol Port Company",2689,3,"2026-05-26","Julie.lock@bristolport.co.uk","GB"),
    ("14352974170","TOWER SUPPLIES",496,2,"2026-04-07","purchasing@towersupplies.com","GB"),
    ("14372077914","Trendpoint Oy",67495,30,"2026-05-10","johan.uunila@gmail.com","FI"),
    ("14353203546","YACHT CLUB RAPPERSWIL",24140,9,"2026-05-10","marco.stadlin@gmail.com","CH"),
    ("14380532058","Yachting Mission 524 doo",306617,61,"2026-05-10","yachtingmission524@gmail.com","HR"),
    ("14423195994","Yachtwerft Portier AG",6269,5,"2026-04-07","d.weber@portier-yachts.com","CH"),
    ("21294612826","Yacht Shop Malta",7371,7,"2026-04-07","larkengrima@yachtshopmalta.com","MT"),
    ("14350483802","Your Brand Merchandise Ltd",8801,17,"2026-04-07","chris@yourbrandmerchandise.co.uk","GB"),
    ("14353269082","YEOWARD BOATYARDS LTD",1984,7,"2026-04-07","chris@yeowards.com","GB"),
    ("14351728986","OYSTER YACHTS EVENTS LTD",1411,2,"2026-04-16","allie.smith@oysteryachts.com","GB"),
    ("14352613722","Stichting Hydro Motion Team",9484,6,"2026-04-07","ellis.huistra@hydromotionteam.nl","NL"),
    ("14368735578","Szopeneria",48392,10,"2026-04-07","monika.wozniak@szopeneria.pl","PL"),
    ("14369325402","Szpring Sp. z o.o.",9846,4,"2026-04-07","pawel@szpring.pl","PL"),
    ("14367490394","Suffolk Yacht Harbour Ltd",2932,5,"2026-06-04","chandlery@syharbour.co.uk","GB"),
    ("14352580954","STA-LOK TERMINALS LTD",789,2,"2026-04-07","james.barfield@stalok.com","GB"),
    ("25557893466","Sueno Limited",990,1,"2026-06-30","jens@invisiblecrew.com","ES"),
    ("18017812826","Ragenford OÜ",19710,8,"2026-04-07","info@ragenford.com","EE"),
    ("14351827290","Printing Crazy",29860,64,"2026-05-10","daisy@printingcrazy.com","GB"),
    ("21074903386","Philipp Autenrieth",33620,9,"2026-04-17","philipp@autenrieth-sailing.de","DE"),
    ("14351794522","PENDENNIS SHIPYARD LTD",3499,1,"2026-04-07","chloe.gilyead@pendennis.com","GB"),
    ("17083072858","Peter Rostas",3296,2,"2026-04-07","peter.rostas@gmail.com","FI"),
    ("22451519834","ProcureCircular Ltd",3425,2,"2026-03-23","jordanna@procurecircular.com","GB"),
    ("21785084250","Prometheus Sailing Ltd",7420,7,"2026-02-06","sboulding@prometheus-sailing.co.uk","GB"),
    ("18923094362","Prolink Rigging and Hydraulics Ltd",3648,1,"2026-04-07","matt@prolink.com.mt","MT"),
    ("14684619098","Pure sailing",12863,5,"2026-04-07","lars.hidde@architekten-htp.de","DE"),
    ("17596612954","Rebel Design menswear",3040,1,"2026-04-07","rebeldesignwear@hotmail.com","GB"),
    ("14860353882","R & D Marine Ltd",956,3,"2026-04-07","alex@randdmarine.com","GB"),
    ("17596547418","Rural Threads",1939,4,"2026-04-15","ruralthreadsbakewell@gmail.com","GB"),
    ("14393835866","Roos Strategic Partners Ltd",2394,5,"2026-04-07","susanderoos@roossp.com","GB"),
    ("21195129178","On Point Yacht Services",2393,2,"2026-04-14","sarah@onpointyachtservices.co.uk","GB"),
    ("14401601882","One Design Center Sweden",17342,9,"2026-04-28","ulrik@onedesigncenter.se","SE"),
    ("22141895002","Outremer",13261,4,"2026-07-06","laura.labescat@glyachting.com","FR"),
    ("14380597594","Ramsgate Marine Ltd",0,0,"2026-04-07","info@ramsgatemarine.com","GB"),
    ("14366540122","Mylor Chandlery Ltd",5822,6,"2026-04-07","info@mylorchandlery.co.uk","GB"),
    ("17677665178","Musket Corporation",19353,1,"2026-05-10","morgan.davis@musketcorp.com","US"),
    ("22796829018","Musket Europe SARL",3625,1,"2026-04-09","nick.farnellwatson@musketcorp.com","CH"),
    ("21668462938","MiCiM Limited",17498,7,"2026-01-29","Accounts.payable@micimgroup.com","GB"),
    ("21799633242","Nautical Cloud",9749,5,"2026-03-05","nkurittu@gmail.com","GB"),
    ("14387904858","URBAN DESIGN UK",224,1,"2026-04-07","james@urban-design.uk.com","GB"),
    ("14428143962","Shepherds (Windermere) Ltd",2985,3,"2026-04-07","darren@shepherdsboatsales.co.uk","GB"),
    ("14352253274","SE YACHTS UK LIMITED",0,0,"2026-04-07","simon@seyachts.com","GB"),
    ("14415011882","Seawood Chandlery",11850,9,"2026-04-07","info@seawoodchandlery.com","GB"),
    ("14380532058","Yachting Mission 524 doo",306617,61,"2026-05-10","yachtingmission524@gmail.com","HR"),
    ("14366638426","Seawood Chandlery",11850,9,"2026-04-07","info@seawoodchandlery.com","GB"),
    ("23142793562","WARSASH SAILING CLUB",3704,2,"2026-04-27","commodore@warsashsc.org.uk","GB"),
    ("14423228762","UK Major Ports Group",2573,3,"2026-04-07","amy.swash@ukmajorports.org.uk","GB"),
    ("14353105242","VST S.p.a.",12514,3,"2026-04-07","deluca.matteo83@gmail.com","IT"),
    ("18079580506","Vault Menswear",5347,1,"2026-04-07","David@vaultmenswear.com","GB"),
    ("17931796826","Vinyl Solutions Limited",1664,3,"2026-06-09","carole.angel@vinylsolutions.co.uk","GB"),
    ("14452449882","Oxygen Clothing",3823,2,"2026-04-07","darren@masdings.com","GB"),
    ("23275126554","Torquay Watersports Ltd",374,2,"2026-05-05","info@torquaywatersports.co.uk","GB"),
    ("14353007930","TTC MARINE LTD",650,2,"2026-04-07","tor@ttcmarine.com","GB"),
    ("19511935322","RAI Amsterdam",2310,1,"2026-04-07","n.kersten@rai.nl","NL"),
    ("14395769178","Howden Group Services Limited",9108,5,"2026-04-07","Jude.Fry@howdengroup.com","GB"),
    ("14351925594","RAINBOW IMAGE LIMITED",1500,1,"2026-04-09","info@rainbowimage.co.uk","GB"),
    ("14352122202","ROYAL NAVAL SAILING ASSOCIATION",0,0,"2026-04-07","admin@rnsa.org.uk","GB"),
    ("14351660682","Rodin Motorsport Ltd",47242,7,"2026-05-10","charlotte.wright@rodinmotorsport.com","GB"),
    ("22275752282","Shamrock V",5767,1,"2026-03-11","jk3stewardess1@gmail.com","ES"),
    ("23208034650","Essex Outdoors Bradwell",1240,1,"2026-05-01","frankie.overs@essexoutdoors.com","GB"),
    ("14352580954","STA-LOK TERMINALS LTD",789,2,"2026-04-07","james.barfield@stalok.com","GB"),
    ("14380532058","Yachting Mission 524 doo",306617,61,"2026-05-10","yachtingmission524@gmail.com","HR"),
    ("14416564226","Beaumaris Clothing Co",33159,18,"2026-04-07","beaumarisclothingcompany@gmail.com","GB"),
    ("14352580954","STA-LOK TERMINALS LTD",789,2,"2026-04-07","james.barfield@stalok.com","GB"),
    ("22136684890","Norfolk Broads Direct LTD",41049,8,"2026-03-03","Oliviak@broads.co.uk","GB"),
    ("17448436058","TBS Boats Penton Hook Ltd",2978,3,"2026-04-27","chris@tbsboats.com","GB"),
    ("14371848538","Equipyacht S.L.",122075,74,"2026-05-10","dorota.nazaruk@equipyacht.com","ES"),
    ("14665941946","Bosuns Locker",0,0,"2026-04-07","peter@bosunslockerchandlery.co.uk","GB"),
    ("14359167322","We are Chain",0,1,"2026-04-14","rupertr@wearechain.co.uk","GB"),
    ("14370370978","UNITY SAILING",2956,4,"2026-04-27","team@unitysailing.co.uk","GB"),
    ("14352384346","SM GROUP (EUROPE) LTD",6840,1,"2026-04-07","adamp@smgeurope.com","GB"),
    ("14423195994","Yachtwerft Portier AG",6269,5,"2026-04-07","d.weber@portier-yachts.com","CH"),
    ("14698005250","Kongelig Norsk Seilforening",34589,4,"2026-05-10","bard.spilling@kns.no","NO"),
    ("14380466522","Tyrell Heavy Industries Ltd (Morston)",16043,7,"2026-04-07","regpug@icloud.com","GB"),
    ("14351003090","UKSA",47804,12,"2026-05-10","charlie.fairclough@uksa.org","GB"),
    ("22302884186","Technical Marine Supplies",0,0,"2026-03-13","nick@technicalmarinesupplies.co.uk","GB"),
    ("14352580954","STA-LOK TERMINALS LTD",789,2,"2026-04-07","james.barfield@stalok.com","GB"),
    ("21196472666","Pyörä-Nurmi Oy",0,0,"2026-04-07","jussi.nurmi@intersport.fi","FI"),
    ("21073494362","SamKas Oy",0,0,"2026-04-07","sampo.kankkunen@intersport.fi","FI"),
    ("21196538202","Tmi Mertsi Raitanen",0,0,"2026-04-07","mertsi.raitanen@intersport.fi","FI"),
    ("21196570970","Tmi Topupete",0,0,"2026-04-07","petri.toppinen@intersport.fi","FI"),
    ("21196603738","JES Urheilu Oy",0,0,"2026-04-07","juho.saranki@intersport.fi","FI"),
    ("21196505434","Avoin yhtiö Rauhansalo",0,0,"2026-04-07","jemina.rauhansalo@intersport.fi","FI"),
    ("14352777562","SWIFT UK",0,0,"2026-04-27","sales@swift-uk.com","GB"),
    ("14352318810","SERVERSYS LIMITED",0,0,"2026-04-07","daniel.norris@serversys.com","GB"),
    ("14370505050","South Pier Marine Ltd",21917,9,"2026-06-09","sue.levesconte@southpiermarine.com","JE"),
    ("16617308506","Oscar Mead",5961,1,"2026-04-07","oscar@braveheartsailing.com","GB"),
    ("15941173594","Jacek Nowak Sail-or",1272,4,"2026-04-07","ahoy@sailgency.com","PL"),
    ("14365557082","JD Sports Fashion Plc",30446,5,"2026-04-07","Lee.wagstaff@size.co.uk","GB"),
    ("27323138394","Jeckells and Son Ltd",0,0,"2026-07-15","oultonoffice@jeckells.net","GB"),
    ("21861531994","JCS Hi-Torque Ltd",2340,6,"2026-02-16","emockridge@jcshi-torque.co.uk","GB"),
    ("22471770458","Hikipanta Merch Oy",90,1,"2026-04-09","niklas@hikipanta.fi","FI"),
    ("14172176218","Henri-Lloyd Scandinavia AS",290721,100,"2026-06-05","larserik.heibek@henrilloyd.com","NO"), # distributor - keep
    ("14434140506","HL Marketing",49769,158,"2026-05-10","","GB"),  # internal
    ("15827304794","HL Warranty",6065,43,"2026-04-14","","GB"),   # internal
    ("14895395946","Stichting Hydro Motion Team",9484,6,"2026-04-07","ellis.huistra@hydromotionteam.nl","NL"),
    ("16586539354","G&G Outfitters Ink",5072,3,"2026-04-07","dtrevathan@ggoutfitters.com","US"),
    ("14352056666","ROYAL CORNWALL YACHT CLUB",0,0,"2026-04-07","nickwoodley@live.com","GB"),
    ("14352089434","ROYAL LYMINGTON YACHT CLUB",0,0,"2026-04-07","membership@rlymyc.org.uk","GB"),
    ("23075488090","The Chelsea Magazine Company Ltd",583,2,"2026-04-23","accounts@chelseamagazines.com","GB"),
    ("14350952554","ST JOHN AMBULANCE & RESCUE SERVICE LBG",1583,1,"2026-04-07","mark.mapp@ambulance.gg","GG"),
    ("14380597594","Ramsgate Marine Ltd",0,0,"2026-04-07","info@ramsgatemarine.com","GB"),
    ("14351663450","OPTIMA PROJECTS LTD",0,0,"2026-04-14","david.kendall@optima-projects.com","GB"),
    ("14351696218","ORKNEY BOATS LIMITED",687,2,"2026-04-07","bendavies@orkneyboats.co.uk","GB"),
    ("22244720986","Oliver Dix",14240,3,"2026-03-09","ollydix@hotmail.com","GB"),
    ("21737963866","OLIVER HAWKINS",1146,4,"2026-02-25","oliver.hawkins4@btinternet.com","GB"),
    ("14380335450","Jackson Yacht Services",2365,1,"2026-07-09","jacksonyacht@gmail.com","JE"),
    ("14381744474","Marine AI Ltd",5191,4,"2026-04-07","emily.witherden@marineai.co.uk","GB"),
    ("14387904858","URBAN DESIGN UK",224,1,"2026-04-07","james@urban-design.uk.com","GB"),
    ("14447804762","Atlantis Marine Power Limited",303,1,"2026-04-07","sam@atlantismarine.com","GB"),
    ("22822829018","Musket Europe SARL",3625,1,"2026-04-09","nick.farnellwatson@musketcorp.com","CH"),
    ("14354940250","CREW A LA MODE",0,0,"2026-04-07","purchasing@crewalamode.com","GB"),
    ("14380204378","Eadon Enterprise Ltd t/a Union",9256,6,"2026-04-07","richardunion1077@gmail.com","GB"),
    ("14355661146","The Boat Club",4586,4,"2026-06-22","natalie@theboatclub.com","GB"),
    ("14352908634","THE SUPERYACHT SHOP",1509,2,"2026-04-07","penny@thesuperyachtshop.com","GB"),
    ("14368571738","VDM-REYA",143011,47,"2026-05-10","may.charles@vdm-reya.com","FR"),
    ("14368735578","Szopeneria",48392,10,"2026-04-07","monika.wozniak@szopeneria.pl","PL"),
    ("14369325402","Szpring Sp. z o.o.",9846,4,"2026-04-07","pawel@szpring.pl","PL"),
    ("14380532058","Yachting Mission 524 doo",306617,61,"2026-05-10","yachtingmission524@gmail.com","HR"),
    ("14423195994","Yachtwerft Portier AG",6269,5,"2026-04-07","d.weber@portier-yachts.com","CH"),
    ("21294612826","Yacht Shop Malta",7371,7,"2026-04-07","larkengrima@yachtshopmalta.com","MT"),
    ("14350483802","Your Brand Merchandise Ltd",8801,17,"2026-04-07","chris@yourbrandmerchandise.co.uk","GB"),
    ("14353269082","YEOWARD BOATYARDS LTD",1984,7,"2026-04-07","chris@yeowards.com","GB"),
    ("14353203546","YACHT CLUB RAPPERSWIL",24140,9,"2026-05-10","marco.stadlin@gmail.com","CH"),
]

SKIP_PATTERNS = ['henri lloyd', 'hl marketing', 'hl sponsorship', 'hl warranty',
                 'hl samples', 'henri-lloyd internal', 'ecom warranty',
                 'henri lloyd - test', '(old)', 'do not use']

def should_skip(name):
    n = name.lower()
    return any(p in n for p in SKIP_PATTERNS)

def confidence_from_recency(updated_date_str, orders_count):
    if orders_count == 0:
        return 20
    try:
        updated = datetime.strptime(updated_date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        days_ago = (datetime.now(timezone.utc) - updated).days
    except Exception:
        return 30
    if days_ago <= 90:
        return 70
    elif days_ago <= 180:
        return 50
    return 30

def channel_from_country(cc):
    if cc in ('GB', 'IE', 'GG', 'JE', 'IM'):
        return 'Wholesale UK'
    elif cc in ('US', 'CA', 'AU', 'NZ', 'JP'):
        return 'Wholesale International'
    elif cc:
        return 'Wholesale Export'
    return 'Wholesale UK'

def stage_from_conf(c):
    if c >= 70: return 'NEGOTIATION'
    if c >= 50: return 'PROPOSAL'
    if c >= 30: return 'QUALIFIED'
    return 'PROSPECT'

def run():
    db = sqlite3.connect(DB_PATH)
    try:
        db.execute("ALTER TABLE pipeline ADD COLUMN shopify_id TEXT")
        db.commit()
    except:
        pass

    # Remove duplicates in our data by shopify_id
    seen = set()
    deduped = []
    for row in COMPANIES:
        sid = row[0]
        if sid not in seen:
            seen.add(sid)
            deduped.append(row)

    now = datetime.utcnow().isoformat()
    ins = upd = skip = 0

    for (sid, name, spent, orders, upd_date, email, cc) in deduped:
        if should_skip(name):
            skip += 1
            continue

        shopify_id = f"shopify_{sid}"
        conf = confidence_from_recency(upd_date, orders)
        opp = int(spent)
        channel = channel_from_country(cc)
        stage = stage_from_conf(conf)
        weighted = int(opp * conf / 100)
        notes = f"Contact: {email} | {cc} | {orders} orders, £{spent:,} spend | Imported from Shopify B2B"

        existing = db.execute("SELECT id FROM pipeline WHERE shopify_id=?", (shopify_id,)).fetchone()
        if existing:
            db.execute("UPDATE pipeline SET account_name=?,confidence=?,opportunity_gbp=?,weighted_gbp=?,notes=?,updated_at=? WHERE shopify_id=?",
                       (name, conf, opp, weighted, notes, now, shopify_id))
            upd += 1
        else:
            name_ex = db.execute("SELECT id FROM pipeline WHERE account_name=? AND shopify_id IS NULL", (name,)).fetchone()
            if name_ex:
                db.execute("UPDATE pipeline SET shopify_id=?,notes=?,confidence=?,opportunity_gbp=?,weighted_gbp=?,updated_at=? WHERE id=?",
                           (shopify_id, notes, conf, opp, weighted, now, name_ex[0]))
                upd += 1
            else:
                db.execute("""INSERT INTO pipeline
                    (id,shopify_id,account_name,account_type,outlet_type,stage,confidence,
                     opportunity_gbp,weighted_gbp,notes,created_at,updated_at)
                    VALUES (?,?,?,'EXISTING',?,?,?,?,?,?,?,?)""",
                           (str(uuid.uuid4()), shopify_id, name, channel, stage, conf, opp, weighted, notes, now, now))
                ins += 1

    db.commit()
    db.close()
    print(f"✓ Import complete: {ins} inserted, {upd} updated, {skip} skipped (internal)")
    print(f"  Total pipeline records from Shopify B2B: {ins + upd}")

if __name__ == '__main__':
    run()
