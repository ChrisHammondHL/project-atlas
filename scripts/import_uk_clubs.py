"""
Import all RYA-affiliated UK sailing clubs into Atlas as PROSPECT organisations.
Data sourced from RYA Where's My Nearest directory (869 unique entries, July 2026).
"""

import sqlite3
import os
import re
import uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# Raw CSV from RYA sweep: id|name|lat|lng
RYA_RAW = """162673|Allerthorpe Lakeland Park|53.9067|-0.8083
162675|Cargreen Yacht Club|50.4453|-4.2096
162678|Elie Watersports Ltd|56.1899|-2.8185
162685|Brixham Yacht Club|50.3988|-3.5139
162691|Aberdeenshire Sailing Trust|57.1502|-2.5168
162699|Banff Sailing Club|57.6693|-2.5247
162701|Chichester Yacht Club|50.804|-0.8271
162702|Arun Youth Aqua Centre|50.8034|-0.5239
162703|Aberdeen University Sailing Club|56.6432|-2.9105
162711|Association of Yacht Clubs of Southend On Sea|51.5339|0.7982
162712|Caledonian Discovery|56.8413|-5.1395
162713|Cardiff Bay Yacht Club|51.4519|-3.18
162714|Aqua Sun Charters|54.8514|-6.1608
162719|Coleraine Yacht Club|55.2067|-6.6598
162720|Docklands Sailing & Watersports Centre|51.4943|-0.0247
162721|Derwent Water Marina Ltd|54.5985|-3.1579
162722|Dover Sea School|51.3317|1.4123
162725|Active Powerboat Training|53.9282|-2.9964
162726|Barry Yacht Club|51.3926|-3.2619
162730|East Coast Offshore Yachting|51.9964|1.2702
162732|North East Scotland College|57.4982|-1.7957
162735|Bognor Regis Yacht Club|50.7803|-0.6839
162738|Bawdsey Haven Yacht Club|51.9901|1.3949
162745|Baden Powell Water Activities|52.6128|1.4361
162747|Essex Outdoors - Bradwell|51.7335|0.8862
162748|3t Training Services|57.1099|-2.0759
162749|Aberdeen & Stonehaven Yacht Club|56.9588|-2.2055
162751|CYE Sailing Centre|50.8178|-0.8753
162758|Chas Newens Marine Co Ltd|51.4712|-0.2225
162762|Able 2 Sail|55.9091|-4.8715
162767|Benfleet Yacht Club|51.5397|0.5704
162769|7 Lakes Country Park|53.592|-0.821
162770|Andrew Simpson Centre - Birmingham|52.4322|-1.9939
162772|Aberdour Boat Club|56.051|-3.2988
162782|Canolfan Conway Centre|53.2059|-4.2161
162788|Filey Sailing Club|54.2117|-0.2832
162790|Alexandra Yacht Club|51.5332|0.7114
162795|East Antrim Boat Club|54.8457|-5.8031
162803|Brightlingsea Sailing Club|51.8054|1.0247
162804|Arun Yacht Club|50.806|-0.5452
162808|Barrow Sailing Club|54.1098|-3.2418
162813|17th Colchester Sea Scouts|51.7806|0.9012
162815|Barnt Green Sailing Club|52.3755|-1.9753
162818|Fairlop Outdoor Activity Centre|51.5946|0.0977
162823|Clyde Cruising Club|55.9303|-4.2804
162827|Downs Sailing Club|51.2124|1.4033
162831|First Class Sailing|50.9103|-1.3805
162833|Arnside Sailing Club|54.2016|-2.8355
162837|Earlswood Lakes Sailing Club|52.3627|-1.8352
162848|Antrim Boat Club|54.716|-6.2406
162853|Bartley Sailing Club|52.4323|-1.9939
162855|Bosham Sailing Club|50.8281|-0.8611
162858|East Barnby OEC|54.5047|-0.7228
162861|Ambition Sailing|50.91|-1.3801
162862|Erith Yacht Club|51.4793|0.1995
162864|Bassenthwaite Sailing Club|54.6704|-3.2426
162874|2nd Meridian Training|52.3817|-1.608
162876|Blairvadach Outdoor Centre|56.0275|-4.7922
162881|Danson Park Watersports Centre|51.4541|0.1213
162883|Alton Water Sports Centre|51.976|1.1403
162897|Bristol Corinthian Yacht Club|51.2845|-2.7988
162899|Coverack Windsurfing Centre|50.0217|-5.0964
162900|Colne Yacht Club|51.8056|1.0303
162901|Nautical Training - Grimsby|53.5756|-0.0607
162904|29th Glasgow Scout Group|55.8182|-4.2903
162911|Elite Sailing|51.4044|0.5319
162912|Action Watersports|50.9351|0.9091
162914|Bexhill Sailing Club|50.8377|0.477
162917|Dalgety Bay Sailing Club Ltd|56.0335|-3.3464
162919|Carrickfergus Sailing Club|54.7118|-5.8105
162923|Cobnor Activities Centre Trust|50.8176|-0.8752
162931|Cirdan Sailing Trust|51.7328|0.8868
162938|Falmouth Marine School|50.1529|-5.0742
162950|Oil Spill Response|50.9112|-1.38
162952|North Lincolnshire & Humberside Sailing Club|53.697|-0.4173
162955|Neyland Yacht Club|51.7049|-4.948
162956|Belfast Lough Sailability|54.7114|-5.8133
162964|Edinburgh Watersports CIC|55.9927|-3.4083
162967|Britannia Yacht Club (RNSA)|50.352|-3.5776
162968|Haven Banks OEC|50.7157|-3.5354
162969|Newhaven & Seaford Sailing Club|50.8071|0.0353
162970|Cardiff Sailing Centre|51.4547|-3.1626
162971|Pin Mill Cruising|51.9921|1.2117
162975|Brighton Sailing Club|50.8208|-0.1488
162976|Beccles Amateur Sailing Club|52.4697|1.5666
162980|Brancaster Staithe Sailing Club|52.9668|0.6673
162984|Pentland Firth Yacht Club|58.6113|-3.5509
162985|Berwick-Upon-Tweed Sailing Club|55.7605|-1.9951
162986|Mylor Yacht Club|50.177|-5.0533
162987|Blakeney Sailing Club|52.9559|1.018
162989|Brightlingsea Coastal Sailing|51.8059|1.0247
162994|Outward Bound - Ullswater|54.5703|-2.8606
162995|British Kitesports Association|50.7253|-1.9492
162998|Plas Menai National Outdoor Centre|53.1709|-4.2416
163001|Blundellsands Sailing Club|53.5182|-3.0623
163003|Hastings & St Leonards Sailing Club|50.8509|0.5554
163004|Mylor Sailing School|50.178|-5.0543
163010|Bradwell Cruising Club|51.7318|0.8854
163017|Bay Sea School|54.0766|-2.858
163018|Helensburgh Sailing Club|56.0099|-4.762
163019|Norfolk Broads School of Sailing|52.66|1.5516
163024|Burntisland Sailing Club|56.0562|-3.2363
163034|Aquapursuits|54.9752|-1.5944
163035|James Hamilton Heritage Park|55.777|-4.1874
163041|Broadstairs Sailing Club|51.3594|1.444
163042|Ballyronan Boat Club|54.709|-6.5307
163047|Low Wood Bay Watersports Centre|54.409|-2.9486
163049|BUTEC|57.2806|-5.7114
163056|Buzz Active|50.7787|0.3089
163057|Lochaber Yacht Club|56.8107|-5.1238
163062|Anglesey School of Yachting|53.1446|-4.2741
163064|Pembrokeshire Yacht Club|51.7092|-5.0641
163065|Merioneth Yacht Club|52.7185|-4.0534
163066|Brighton Boating|50.8107|-0.1017
163069|Cardiff Gate Training & Development Centre|51.5887|-2.9751
163070|Barry Community Water Activity Centre|51.3983|-3.2717
163072|Glencoe Outdoor Centre|56.6826|-5.101
163073|Blackpool & Fleetwood Yacht Club|53.8641|-2.9782
163082|Ardent Training|56.6205|-6.0694
163087|Outward Bound - Scotland|56.8562|-5.1883
163088|Bristol Channel Yacht Club|51.5713|-3.9883
163095|Britsail|55.9092|-4.8714
163099|Adventure Sunderland|54.9199|-1.3674
163102|Grenville House OEC|50.3996|-3.5041
163103|Monikie Country Park|56.5333|-2.795
163107|Hoylake Sailing School Limited|53.3939|-3.1759
163117|Invergordon Boating Club|57.6917|-4.2153
163120|Children's Sailing Trust Helford River|50.0984|-5.1559
163123|Herne Bay Sailing Club|51.3728|1.1393
163125|Hythe & Saltwood Sailing Club|51.0663|1.0866
163127|Ocean Youth Trust - Scotland|55.9444|-4.7474
163128|Gordonstoun School|57.7032|-3.3704
163130|Paignton Sailing Club|50.4316|-3.5559
163131|Orkney Sailing Club|58.9845|-2.9597
163132|Beadnell Sailing Club|55.5507|-1.6244
163136|Bradwell Quay Yacht Club|51.7341|0.8868
163137|Brighton Marina Yacht Club|50.8114|-0.1046
163138|Bangor Marina Berth Holders Association|54.6635|-5.6688
163146|Loch Morlich Watersports Centre|57.1822|-3.7275
163151|Parkstone Yacht Club|50.7113|-1.9586
163162|Pembrokeshire Cruising Ltd|51.7103|-5.0383
163165|Plymouth & Devon Schools Sailing Association|50.3643|-4.1345
163168|AVOS Watersports Den Ltd|53.6537|-2.8946
163170|Glenridding Sailing Centre|54.545|-2.9455
163172|Brixham Junior Sailing Club|50.3994|-3.5146
163174|Broadside Sailing|52.5565|1.4347
163176|Humberside Offshore Training Association|53.7768|-0.3469
163178|Medway Yacht Club|51.414|0.5369
163186|Pevensey Bay Sailing Club|50.8019|0.3403
163189|Burnham on Crouch Sailing Club|51.6258|0.8126
163190|Oban Sailing Club|56.4104|-5.4865
163191|Liverpool Watersports Centre|53.3927|-2.9853
163192|Burnham-On-Sea Motorboat & Sailing Club|51.2275|-3.001
163195|North Devon Yacht Club|51.0489|-4.1793
163197|Lincoln & District Sailing Association|53.1879|-0.6144
163203|Medway Watersports Trust|51.3949|0.5624
163205|Mumbles Yacht Club|51.5713|-3.9874
163210|East Anglian Sea School|51.9963|1.2709
163212|East Anglian Offshore Racing Association|51.63|0.8033
163216|Dockland Scout Project|51.5003|-0.0104
163219|Dell Quay Sailing Club|50.8192|-0.816
163221|Cambridge University Yacht Club|52.0513|1.1587
163222|Coquet Shorebase Trust Ltd|55.3375|-1.5903
163223|Coniston Sailing Club|54.358|-3.0712
163225|East Anglian Sailing Trust|51.9963|1.2686
163231|Neptune Sailing (Suffolk)|52.0062|1.1966
163234|Coquet Yacht Club|55.3371|-1.5886
163238|Dabchicks Sailing Club|51.7809|0.8998
163243|Orkney College|58.9628|-3.2988
163246|Greenwich Yacht Club|51.4947|0.0176
163250|Dittisham Sailing Club|50.3865|-3.596
163253|Humber Yawl Club|53.7266|-0.5829
163254|Longcraig Scout Centre|55.9927|-3.4083
163259|Clwb Hwylio Pwllheli Sailing Club|52.888|-4.4043
163260|David King Nautical School|55.1181|-6.3708
163261|Helford River Sailing Club|50.0927|-5.1327
163267|Corinthian Otters|51.6231|0.8213
163273|Crosby Sailing Club|53.4701|-3.0292
163274|Debanessa Sailing School|53.1876|-4.2053
163275|Dale Yacht Club|51.7072|-5.1692
163278|Coniston Boating Centre|54.3664|-3.0758
163280|Dysart Sailing Club|56.1233|-3.1237
163285|Carnoustie Sailing Club|56.4988|-2.7136
163286|Dorset Marine Training|50.7095|-1.9932
163287|Grimsby & Cleethorpes Yacht Club|53.5756|-0.0797
163289|East Dorset Sailing Club|50.7014|-1.9408
163291|Dee Sailing Club|53.3474|-3.1584
163300|Cumbernauld Sailing Club|55.9387|-3.9148
163301|Camping & Caravanning Club Boating Group|52.3867|-1.5768
163303|City Sailing|51.496|-0.025
163304|Fisherrow Yacht Club|55.945|-3.0642
163306|Coll Sailing Club|56.6278|-6.5306
163309|Chichester Boat Club|50.8065|-0.8691
163313|Chichester Sea School|50.8048|-0.8272
163314|Challenge Wales|51.4405|-3.175
163315|Craignish Boat Club|56.1816|-5.5368
163316|Cromarty Boat Club|57.6827|-4.0376
163324|Civil Service Sailing Association|51.9577|1.2732
163329|Clyde Corinthian Yacht Club|55.857|-4.3803
163332|Isle of Sheppey Sailing Club|51.4403|0.7784
163336|Clyde Yacht Clubs Association|56.0036|-4.734
163337|Felixstowe Ferry Sailing Club|51.9889|1.391
163338|Durham University Sailing Club|54.7731|-1.5725
163339|Cushendun Boat Club|55.1253|-6.0414
163342|Cushendall Sailing & Boating Club|55.0728|-6.0552
163344|Dunfermline First Aid Training|55.0385|-7.0415
163348|Cove Sailing Club|55.9916|-4.8538
163350|East Coast Motorboat Training|52.4698|1.7072
163351|Deaf Sailing UK (DSUK)|51.4903|0.2383
163356|East Belfast Yacht Club|54.609|-5.8794
163357|Power On Training|54.9914|-1.5073
163359|Guardian Marine Training Services Ltd|51.4041|0.5325
163360|Clevedon Sailing Club|51.4417|-2.8612
163364|East Lothian Yacht Club|56.0603|-2.7194
163366|Clacton On Sea Sailing Club|51.8064|1.2098
163367|London Corinthian Sailing Club|51.4906|-0.2388
163372|Dartmouth Yacht Club|50.3493|-3.5775
163378|Deben Yacht Club|52.0872|1.3165
163379|Cardiff Yachting Company|51.4446|-3.1744
163382|Conningbrook Lakes Sailing|51.1561|0.9006
163383|Crystal Sailing School|56.2103|-5.555
163386|Crosby Marina Club|53.469|-3.0228
163387|Portrush Yacht Club|55.2067|-6.6598
163388|Cardiff Yacht Club|51.46|-3.173
163390|Catterick Garrison Sailing Club|54.3702|-1.6235
163392|Compass Sea School Ltd|57.4928|-4.2298
163398|Comber Cruising Club|54.5455|-5.7399
163400|Dart Sailability Group|50.3935|-3.576
163403|Ellerton Park Scouts Water Centre|54.3733|-1.6074
163407|Combwich Boat Club|51.1745|-3.0577
163411|Cardiff University Sailing Club|51.4589|-3.1735
163417|Chichester Marine Training|50.8027|-0.8234
163420|Castlegate Marine Club|54.5661|-1.3054
163422|Dundee SCC Boat Station|56.463|-2.951
163424|Chatham Maritime Watersports Centre|51.4038|0.5386
163426|Felpham Sailing Club|50.7867|-0.6523
163429|Cinque Ports Sailing|51.1189|1.311
163430|Christchurch Sailing Club|50.7306|-1.7739
163431|East Anglian Cruising Club|52.6988|1.4161
163432|Creeksea Sailing Club|51.6286|0.7888
163435|Crouch Area Yachting Federation|51.5988|0.7789
163437|Campbeltown Sailing Club|55.4273|-5.5939
163442|Chichester Harbour Federation|50.845|-0.9205
163444|Catzero Limited|53.7392|-0.335
163448|CMC Pensarn Harbour|52.83|-4.113
163449|Cramond Boat Club|55.9782|-3.3028
163450|Offshore Sea School|52.9074|-4.3736
163452|Chanonry Sailing Club SCIO|57.5787|-4.1338
163454|Clyde Marine Training|55.9071|-4.4135
163457|Cardwell Bay Sailing Club|55.9567|-4.8079
163458|Burnham Week Ltd|51.6236|0.822
163465|Falmouth School of Sailing|50.1537|-5.0954
163466|Hundred of Hoo Sailing Club|51.4121|0.5669
163468|Grove Ferry Boat Club|51.3235|1.2082
163474|Haven Ports Yacht Club|51.9951|1.2735
163479|Lochcarron Sailing Club|57.3971|-5.4982
163480|Lagoon Watersports|50.8267|-0.1986
163481|Glasson Sailing Club|54.0003|-2.8511
163486|Get Lost Power Boat Training|50.712|-1.9866
163489|Hornsea Rescue|53.9042|-0.1597
163490|Forth Yacht Clubs Association|55.9819|-3.2234
163491|Flushing Sailing Club|50.1618|-5.069
163499|Elie & Earlsferry Sailing Club|56.1881|-2.8169
163500|Hebburn SCC Training Centre|54.9791|-1.5292
163501|Forfar Sailing Club|56.6442|-2.9131
163504|Hornsea Sailing Club|53.9076|-0.1772
163508|Penzance Sailing Club|50.12|-5.5309
163510|Glasgow Maritime Academy|55.8504|-4.2298
163513|Great Yarmouth Yacht Club|52.6071|1.7243
163515|Falmouth Powerboat School|50.1536|-5.0956
163516|Hoylake Sailing Club|53.3958|-3.1817
163517|Holywood Yacht Club|54.6398|-5.8452
163524|Edinburgh University|55.9471|-3.1833
163530|Focus Marine|51.4822|-0.2519
163537|Essex Yacht Club Ltd|51.5388|0.659
163538|OneOcean Sea School|51.4446|-3.1744
163539|Folkestone Yacht & Motorboat Club|51.0844|1.1779
163540|Eastern Horizon Training|52.5835|1.6919
163543|Perfect Day Watersports|51.5402|0.6495
163545|North Wales Power & Sail|53.1872|-4.2074
163547|Harwich Town Sailing Club|51.9461|1.29
163548|Itchenor Sailing Club|50.8061|-0.8652
163549|Harwich & Dovercourt Sailing Club|51.9451|1.2823
163553|Folkestone Seasports|51.0807|1.1884
163556|Gunfleet Sailing Club|51.7963|1.1798
163560|Heart of England Offshore Cruising Association|52.3887|-1.646
163566|Newburgh Sailing Club|56.3527|-3.2379
163567|Kipper Sailing|55.8135|-4.2574
163569|Elemental UK Swanpool|50.1411|-5.0766
163570|Harbour Sea School|50.7133|-1.9558
163575|Horizons (Plymouth)|50.3687|-4.166
163579|Hamilton Sailing|52.0517|1.1612
163580|Glasson Dock Sea School|53.9987|-2.8474
163581|Margate Yacht Club|51.3907|1.3817
163584|Ocean Sports Tuition Ltd|50.912|-1.3806
163585|Reach 4 The Wind|50.8967|-1.389
163591|Grampian Splash Association|57.1633|-2.3617
163595|Eastwind Marine|52.7063|0.8161
163597|Hoo Ness Yacht Club|51.4119|0.5594
163598|Norfolk Schools Sailing Association|52.6624|1.644
163605|Fox's Marina Yacht Club|52.0328|1.1527
163609|Glasgow City Boats|55.8583|-4.2689
163613|Olton Mere Sailing Club|52.4358|-1.8043
163617|Oystercoast Watersports|51.3635|1.0288
163621|Forth Power Marine Training|55.9929|-3.4073
163622|London Powerboat School|51.5089|0.0075
163623|Marina-Craft Training Services|51.3231|0.9423
163626|Fairlop Waters Sailing Club|51.5925|0.0986
163628|North West Regional College|55.0532|-6.9531
163637|Findochty Water Sports Club|57.6977|-2.9069
163639|Eastbourne Sovereign Sailing Club|50.7767|0.3043
163640|Glencoe Boat Club|56.6803|-5.1142
163641|Holm Sailing Club|58.8947|-2.9104
163643|Gairloch Boat Club|57.7119|-5.6866
163651|Fishguard Bay Yacht Club|51.9974|-4.9705
163657|Hampton Pier Yacht Club|51.3722|1.0999
163658|Humber Mouth Yacht Club|53.5253|0.0165
163661|MTS Training|57.8806|-4.0268
163665|Green Wyvern Yachting Club|52.5594|1.5695
163667|Forth Corinthian Yacht Club|55.9844|-3.2229
163670|Holbrook Boat Owners Association|51.9692|1.1649
163672|Gibraltar Point Sailing Club|53.0964|0.322
163675|Oulton Broad Watersports Centre|52.472|1.7067
163677|Hebridean Sea School|56.449|-5.4312
163678|OB Sailing|54.3549|-2.9295
163681|Hykeham Sailing Club|53.188|-0.6139
163690|Hunstanton Sailing Club & Watersports Centre|52.9415|0.4868
163696|Essex Windsurfing Club|51.5371|0.6756
163697|Foyle Sailability|55.0084|-7.3326
163698|Great Yarmouth & Gorleston Sailing Club|52.5717|1.7352
163699|Humber Cruising Association|53.5783|-0.0658
163701|Powersail Training Ltd|50.3512|-3.5772
163705|PWC Training|50.1902|-5.4257
163707|Chieftain Training - Southampton|50.9217|-1.3757
163715|iPowerboat Ltd|56.68|-5.13
163727|Liverpool Yacht Club|53.3908|-2.985
163728|Marinemasters|53.1832|-0.6266
163734|Milford Harbour Users Association|51.7433|-4.9041
163738|Llanbedr & Pensarn Yacht Club|52.8386|-4.1229
163742|Lynmouth Sailing Club|51.2306|-3.8312
163748|Lossiemouth Cruising Club|57.724|-3.2809
163749|Nautical Circle|53.7396|-0.3391
163756|Martello Lakes Sailing|51.066|1.0626
163761|Preston Marina Training Centre|53.7608|-2.7435
163763|Mid Warwickshire Yacht Club|52.2892|-1.5179
163766|Loch Morlich Sailing Club|57.1656|-3.7207
163767|Hykeham Sailability|53.1883|-0.6133
163774|London School of Navigation|51.4561|-0.1906
163775|Lower Halstow Yacht Club|51.3758|0.6754
163780|Ilfracombe Yacht Club|51.2105|-4.1138
163788|Medway Cruising Club|51.3934|0.569
163791|Kintyre Seasports|55.4277|-5.5924
163795|North East Fishermens Training Association Ltd|57.6905|-2.0032
163799|Menai Strait One Design Club|53.2639|-4.0894
163804|Lifeline Training|50.7319|-1.7775
163805|Lancaster University Sailing Club|54.0101|-2.7858
163806|Liverpool University Sailing Club|53.3642|-3.18
163810|Killington Sailing Association|54.3111|-2.6278
163815|Lancing Sailing Club|50.8215|-0.3132
163816|iPowerboat Greenock|55.9446|-4.7266
163823|Mudhook Yacht Club|56.0147|-4.7756
163826|Lilliput Sailing Club|50.7116|-1.9498
163828|Nairn Sailing Club|57.5893|-3.8634
163831|Marchwood Yacht Club|50.9008|-1.4432
163832|New Wave Training|50.7101|-1.9927
163835|Pembrokeshire Powerboating & Sailing Academy Ltd|51.7084|-4.9438
163839|Northumbria Sailing|54.9983|-1.5738
163840|Lewes Rowing Club (Sail & Power)|50.8728|0.0213
163841|Llanion Cove - Pembrokeshire Activity Centre|51.6991|-4.922
163848|Menai Straits Heritage Sailing|53.2554|-4.1032
163849|Nav-School.com|51.7103|-5.0383
163853|Inchinnan Cruising Club|55.8802|-4.4095
163854|Lossiemouth Sailing Club|57.7216|-3.2968
163858|Monkstone Cruising & Sailing Club|51.6316|-3.834
163859|Imperial College Sailing Club|51.4994|-0.179
163862|Loch Broom Sailing Club|57.8966|-5.1546
163863|Monkey's Fist Sailing Ltd|53.5483|-3.0728
163865|Matthews Marine Training Ltd|53.7393|-0.3394
163872|Nene Outdoors|52.5661|-0.3153
163876|Madoc Yacht Club|52.9235|-4.1307
163877|Llanfairfechan Sailing Club|53.2583|-3.9803
163891|Minnis Bay Windsurfing Club|51.3778|1.279
163892|Marine Education|50.712|-1.9863
163895|Lawrenny Yacht Club|51.7185|-4.8791
163897|Largo Bay Sailing Club|56.2125|-2.9367
163899|Leamington Spa Sailing Club|52.289|-1.5181
163900|Leigh Motor Boat Club|51.5389|0.6294
163905|Mounts Bay Sailing Club|50.125|-5.4768
163909|Minnis Bay Sailing Club|51.3776|1.2817
163910|Lough Foyle Yacht Club|55.0483|-7.2596
163911|Nav2Solutions|52.5155|-1.6684
163921|London Sailing Club|51.5076|-0.1285
163925|Lowestoft Cruising Club|52.4755|1.7175
163927|Loughor Boating Club|51.6661|-4.0706
163933|Montrose Sailing Club|56.7011|-2.4817
163934|Leigh On Sea Sailing Club|51.5398|0.652
163940|Joint Regatta Sailing Committee|50.3479|-3.5733
163941|OYT North Training|54.9958|-1.4506
163942|On Water Training Hartlepool Marina Ltd|54.691|-1.2008
163943|Kingsferry Boat Club|51.3897|0.7491
163944|Island Yacht Club|51.5199|0.6252
163953|Kent Schools Sailing Association|51.414|0.5369
163954|Maryport Yachting Association|54.7144|-3.5003
163959|Ghyll Head Outdoor Education Centre|54.3272|-2.9329
163960|Glasgow University Sailing Club|55.8722|-4.287
163964|Ribble Cruising Club|53.7349|-2.96
163968|Rosehearty Community Boat Club|57.6994|-2.1167
163971|Royal Highland Yacht Club|56.2892|-5.6065
163980|RNSA West Country|50.3902|-4.1812
163982|Portobello Sailing & Kayaking Club|55.9545|-3.1101
163983|Royal West of Scotland Amateur Boat Club|55.9616|-4.7906
163990|Norfolk & Suffolk Boating Association|52.6219|1.268
163992|Royal Scottish Motor Yacht Club|55.8937|-4.8897
163994|Royal Anglesey Yacht Club|53.2638|-4.0892
163996|Royal Hospital School|51.9729|1.1514
163998|Queens University Belfast Sailing Club|54.5843|-5.9368
163999|Peterborough Yacht Club|52.5594|-0.2886
164002|River Towy Yacht Club|51.7675|-4.3709
164003|Relyon NUTEC|57.4919|-1.7871
164004|PGM Training - Antrim|54.7214|-6.2376
164006|Royal Welsh Yacht Club|53.1407|-4.2782
164007|Royal Gourock Yacht Club|55.9542|-4.8366
164008|Royal Tay Yacht Club|56.4693|-2.891
164011|North East & Yorkshire Youth Sailing Association|54.0804|-0.1932
164012|Royal Naval Volunteer Reserve Yacht Club|51.5083|-0.1495
164014|Royal Motor Yacht Club|50.6878|-1.9463
164015|Royal Ocean Racing Club Ltd|51.506|-0.1412
164018|Poole Yacht Club|50.7104|-1.9987
164022|Pagham Lagoon Sailing|50.7656|-0.7479
164023|Queenborough Yacht Club|51.417|0.7418
164024|Porthmadog Sailing Club|52.9185|-4.1313
164028|Royal Burnham Yacht Club|51.6244|0.8201
164029|North East Boating Federation|54.9287|-1.5988
164032|Redclyffe Yacht Club|50.6803|-2.1001
164038|River Aln Boat Club|55.3865|-1.6145
164043|The Marine School|53.2256|-4.1614
164045|Poole Yachting Association|50.7075|-1.9475
164047|Royal Temple Yacht Club|51.3283|1.3974
164048|Penmaenmawr Sailing Club|53.268|-3.9327
164057|Pembroke Haven Yacht Club Ltd|51.6979|-4.9418
164059|Overy Staithe Sailing Club|52.9648|0.7441
164060|Poole Yacht Racing Association|50.7103|-1.9986
164062|Royal Thames Yacht Club|51.5023|-0.1588
164063|Royal Engineers Boat Operations|51.3924|0.5333
164065|Redditch Sailing Club|52.3056|-1.9136
164066|Penarth Water Ski Club|51.4365|-3.1671
164069|Pin Mill Sailing Club|51.997|1.2106
164072|Newhaven Yacht Club|50.794|0.0518
164078|Oxford & Cambridge Sailing Society|51.5082|-0.1496
164083|Queensferry Boat Club|55.9905|-3.3964
164087|Northern Rivers Sailing Club Ltd|52.6516|1.5567
164088|Royal Cinque Ports Yacht Club|51.1228|1.3151
164093|Royal Cornwall Yacht Club Ltd|50.1595|-5.0738
164095|River Welland Boat Users Association|52.8124|-0.1254
164098|Porlock Weir Sailing & Boatowners Club|51.2186|-3.6275
164102|North West Venturers Yacht Club Ltd|53.2552|-4.1045
164103|Royal Corinthian Yacht Club|51.6237|0.8228
164104|Nefyn Sailing Club|52.9403|-4.5175
164111|Nuffield Sailing Centre|53.2175|-4.2001
164117|Newcastle University Sailing Club|54.9781|-1.6156
164118|Restronguet Sailing Club|50.1767|-5.0495
164119|Royal Mersey Yacht Club Ltd|53.3741|-3.0035
164120|RLSS Poole|50.6884|-1.9376
164122|Royal Forth Yacht Club|55.9844|-3.2229
164128|Royal Northumberland Yacht Club|55.1175|-1.4976
164129|Roadford Lake Sailing Club|50.6955|-4.2393
164132|Royal Northern & Clyde Yacht Club|56.0183|-4.7851
164134|Peterhead Sailing Club|57.495|-1.7917
164137|Roach Sailing Association|51.5946|0.8102
164138|Peterborough Sailability|52.5578|-0.3036
164139|Oceans of Hope UK|50.8246|-0.1585
164140|Robin Hoods Bay Boat Club|54.4302|-0.5321
164142|Ocean Youth Trust - North|54.9959|-1.45
164144|Pembrokeshire Yachting Federation|51.7117|-5.0374
164146|Ouse Amateur Sailing Club|52.7258|0.3768
164152|Roa Island Boating Club Ltd|54.0752|-3.1761
164153|Plymouth Sea Safety|50.3624|-4.1651
164154|Royal Norfolk & Suffolk Yacht Club|52.4719|1.7503
164155|Ranelagh Sailing Club|51.4695|-0.2205
164160|Royal Findhorn Yacht Club|57.6607|-3.6139
164161|Noble Boat Training|53.6948|-0.8862
164162|Penarth Yacht Club|51.434|-3.1695
164176|Royal North of Ireland Yacht Club|54.6551|-5.8161
164177|Royal Dart Yacht Club|50.348|-3.5733
164179|Penguin Cruising Club|56.4136|-5.4719
164182|Orwell Yacht Club|52.0347|1.1506
164188|Newport Uskmouth Sailing Club|51.5525|-2.9678
164189|Port of Falmouth Sailing Association|50.1521|-5.1005
164192|Newbiggin-by-the-sea Sailing Club|55.185|-1.5107
164194|Phoenix Sea School|50.8079|-0.5597
164195|Rollesby Broad Sailing Club|52.6772|1.6419
164198|Newport Pembs Regatta Committee|52.0168|-4.8358
164199|Pagham Yacht Club|50.768|-0.7376
164203|Royal Plymouth Corinthian Yacht Club|50.3679|-4.137
164213|Rudders Marine Training|51.7118|-4.9185
164214|Shotley Sailing Club|51.9547|1.2689
164218|Sheppey Sea Cadets|51.4194|0.8189
164220|South Gare Marine Club - Sail Section|54.6394|-1.1403
164226|Scaling Dam Sailing & Watersports Club|54.5029|-0.8578
164229|SCC Peterhead|57.5049|-1.7764
164230|Shotley Point Yacht Club|51.9578|1.2755
164231|Somerset Boat Centre|51.0581|-2.9886
164237|Sandwich Sailing & Motor Boat Club|51.2804|1.3537
164238|East Coast Maritime Academy Ltd|52.4719|1.7503
164239|SCC Maryport|54.7169|-3.5011
164241|Sailing North East|54.691|-1.1985
164242|Sea Training International Ltd|53.1821|-4.2061
164258|Seaport Marina (Training)|57.482|-4.2445
164259|Sea Cadets National Support Centre|51.4948|-0.1172
164263|Southampton Water Activities Centre|50.8983|-1.3874
164270|Saundersfoot Sailing Club|51.7102|-4.6992
164271|Scout Adventures Lochgoilhead|56.171|-4.9012
164273|Salterns Sea School|50.7079|-1.949
164280|Skippers Online|55.8135|-4.2574
164283|Serpent Yacht Club|55.9092|-4.8716
164284|Southampton Water Sailing Association|50.8966|-1.3911
164288|Seafarer Training UK|50.91|-1.3806
164289|Shell Island Sail & Power Club|52.8253|-4.1334
164292|Seafood Cornwall Training|50.1054|-5.5494
164295|Sail School NI|54.6618|-5.6732
164297|Seahaven Maritime Academy - Newhaven|50.7858|0.0522
164299|Shustoke Sailing Club|52.517|-1.6654
164306|Safer Waters|54.6642|-5.6686
164307|Sea For Yourself|51.494|-0.2326
164309|Scarborough Yacht Club|54.2819|-0.3898
164311|Runswick Bay Beach & Sailing Club|54.5281|-0.7446
164312|Southampton Sailing Club|50.8897|-1.383
164314|South Caernarvonshire Yacht Club Ltd|52.8242|-4.498
164315|Sea Cadets Royal Docks|51.5106|-0.0003
164317|Solva Sailing Club|51.8721|-5.195
164318|Snettisham Beach Sailing Club|52.8682|0.4454
164319|Southport Sailing Club|53.6572|-3.0067
164326|Shoreham Sailing Club|50.8299|-0.2534
164328|Sailability Scotland SCIO|55.9339|-3.3089
164329|Shearwater Sailing School|52.0021|1.1973
164330|Skye Sailing Club|57.4149|-6.1826
164331|Shell Bay Sailing Centre|50.6779|-1.9513
164332|Scottish Fire & Rescue Service|55.7923|-4.0571
164336|South Shields Sea Cadets|55.0037|-1.4389
164348|1st Watchet Sea Scouts|51.1751|-3.3232
164349|SCC Milford Haven|51.7448|-5.1767
164350|South Devon College Marine Academy|50.3667|-3.5806
164351|South Windermere Sailing Club|54.2761|-2.9521
164352|South Bank Sailing Club|51.4737|-0.2252
164354|Royal Yorkshire Yacht Club|54.081|-0.1952
164359|Solent University Sailing Club|50.9078|-1.4012
164363|Seagrass Marine Ltd|56.4125|-5.4708
164365|Shoeburyness Waterman's Association|51.5332|0.8041
164372|South Shields Sailing Club|55.0063|-1.4282
164374|SeaClan|54.5504|-3.5901
164382|Sea Cadets Port Talbot|51.5961|-3.7916
164384|SCC Inverness|57.4945|-4.243
164397|Solent Boat Training|50.9116|-1.3788
164398|Seacoast Training School|53.2564|-4.1032
164401|Safewater Training Ltd|53.4388|-3.0373
164405|Saltash Sailing Club|50.4063|-4.2071
164411|Saltwater Experience|50.7369|-1.7899
164416|Sea Training Sussex|50.7958|0.3265
164419|Sea Scamp Syndicate|50.9103|-1.38
164420|Durleigh Sailing Centre|51.1196|-3.0391
164424|Sandwich Bay Sailing & Water Ski Club|51.2632|1.3893
164425|Seaforce|55.8619|-4.2962
164438|Sailing Tuition Services|56.6271|-2.6548
164448|Royal Western Yacht Club|56.0139|-4.8023
164450|Sandbanks Surfing|50.6886|-1.9409
164452|Seahorse Marine School|50.8085|-0.5503
164458|Royal Harwich Yacht Club|52.0057|1.1976
164464|The Sandbanks Yacht Co.|50.6874|-1.9454
164467|Stubbers Adventure Centre|51.5402|0.2668
164468|Traeth Coch Sailing Club|53.3055|-4.2091
164478|Stoke Sailing Club|52.0163|1.1699
164479|Tranmere Sailing Club|53.374|-3.003
164483|Tenby Sailing Club Ltd|51.6726|-4.6965
164486|University of Southampton|50.9352|-1.3749
164489|University of Exeter Sailing Club|50.7347|-3.5304
164490|United Kingdom Catamaran Racing Association|51.3563|1.0173
164494|The Ahoy Centre|51.4845|-0.0225
164495|University of Wales Bangor|53.2276|-4.1296
164499|University of Strathclyde Sailing Club|55.8612|-4.248
164502|Sussex Yacht Club|50.8318|-0.2734
164505|Thames Estuary Yacht Club|51.5338|0.6988
164509|Tayside Powerboats|56.4742|-3.0162
164511|Stithians Lake|50.1882|-5.2104
164512|Ullswater Yacht Club|54.5949|-2.8409
164515|University of Birmingham Sailing Club|52.4486|-1.9323
164518|Take a Turn Yachting|50.1778|-5.0536
164519|Sovereign Harbour Yacht Club|50.7954|0.3265
164521|Tallington Watersports|52.6707|-0.3784
164529|University of St Andrews Sailing Club|56.1797|-3.2955
164531|Swanage Sailing Club|50.6077|-1.9511
164532|Tattershall Lakes Jetski Centre|53.1013|-0.1933
164533|University of Plymouth Yacht/Sailing Club|50.3743|-4.1389
164536|Start Point Sailing|50.3664|-4.1676
164543|University of East Anglia|52.6218|1.2399
164551|University of Sussex Sailing Club|50.8643|-0.0888
164554|The Rose of Parbold Association|53.5895|-2.768
164556|St Denys Boat Club|50.9251|-1.3799
164557|Turn To Starboard|50.1645|-5.0816
164563|University of Dundee Sailing Club|56.4574|-2.9833
164567|Southwold Sailing Club|52.3209|1.6621
164568|Tata Steel Sailing Club Margam|51.5511|-3.7367
164580|UHI North West & Hebrides - Ullapool|57.8944|-5.1631
164581|Starlight Coaching|50.7704|-0.7478
164583|UHI North West & Hebrides - Mallaig|57.0061|-5.8302
164589|Tees & Hartlepool Yacht Club|54.6885|-1.1975
164593|Thornton Steward Sailing Club|54.2854|-1.7246
164595|The Intersensory Club|51.3982|-3.2767
164596|Tay Corinthian Boating Club|56.4502|-2.8798
164598|University of Warwick Sailing Club|52.3795|-1.5622
164599|The Windsurf Club|57.3213|-1.9957
164600|Stoke Gabriel Boating Association|50.401|-3.6232
164601|Tankerton Bay Sailing Club|51.3654|1.0548
164603|Stromness Sailing Club|58.9533|-3.2975
164604|University of Wales Swansea|51.6092|-3.9813
164605|St Andrews Sailing Club|56.3358|-2.7831
164607|SPRmarine|55.8549|-4.0104
164611|The Watersports Academy|50.6942|-1.9315
164615|University of Birmingham|54.3465|-3.0797
164620|Tawe Boating Club|51.6106|-3.9226
164621|The Gwennili Trust|50.8956|-1.3924
164622|Timuna Sea Ltd|51.5076|-0.0264
164625|University Community Sailing Club|51.8062|1.0238
164626|Tay Yacht Clubs Association|56.4683|-2.8956
164630|Sovereign Harbour Bertholders Association|50.7943|0.326
164636|ASA Thorney Island Sailing Club|50.8158|-0.9082
164639|St Ives Sailing Club|50.2153|-5.4797
164640|Swansea Watersports|51.6182|-3.9371
164642|Strathclyde Loch Sailing Club|55.7855|-4.0209
164649|Tayvallich Sailing Club|56.025|-5.625
164650|Sunderland Yacht Club|54.9183|-1.363
164651|Sussex Sailability|50.8319|-0.2729
164653|Topsham Sailing Club|50.6831|-3.4674
164657|Swansea Yacht & Sub-Aqua Club|51.6178|-3.9338
164671|Tynemouth Sailing Club|55.0165|-1.4182
164675|Towy Boat Club|51.7885|-4.3717
164681|Tamar River Sailing Club|50.4045|-4.2019
164692|The Lake District Calvert Trust|54.6359|-3.1867
164695|Tees Motor Boat Club|54.5576|-1.3062
164696|Torbay Sea School|50.3977|-3.5079
164697|Thorpe Bay Yacht Club|51.5272|0.7655
164700|Thurston Outdoor Activity Centre|54.3594|-3.0571
164701|The Three Harbours Association|57.6939|-2.8216
164704|Swansea University Windsurfing Club|51.6077|-3.9786
164709|Sully Sailing Club|51.4038|-3.2123
164710|Segas Sailing Club|51.3942|0.5623
164715|Bryan Drake|50.7288|-1.9399
164719|Welton Sailing Club|53.713|-0.5442
164721|Welsh National Sailing Academy - Plas Heli|52.888|-4.4046
164723|Yare Sailing Club|52.5881|1.642
164724|Westminster Boating Base|51.4854|-0.1356
164727|Windsport International|50.1767|-5.0518
164729|West Sussex Schools & Youth Sailing Association|50.8379|-0.7822
164730|Wimbleball Sailing Club|51.0648|-3.4753
164735|Waveney Sailability Ltd|52.4736|1.7068
164736|Wimbledon Park Sailing Club|51.4374|-0.2056
164737|Wardleys Marine Yacht Club|53.8781|-2.9654
164739|Vanguard Sailing Club of Workington|54.6482|-3.5675
164742|Clive Goodhead|50.1237|-5.4732
164751|Windswept CIC|51.7072|-5.1691
164753|Windermere Cruising Association|54.3575|-2.9336
164755|Watchet Boat Owners Association|51.1822|-3.3325
164757|Chris Davis|50.1619|-5.1522
164769|Upper Tamar Lake Sailing Club|50.8799|-4.4349
164776|Whitehaven Sailing & Boating Association|54.5505|-3.5902
164780|Weir Quay Sailing Club|50.4627|-4.2086
164784|Waterfront Sailing Academy|50.8071|-0.0987
164785|Worthing Sailing Club|50.8062|-0.4066
164787|Vancouver Yachts Association|50.7803|0.0833
164788|Andrew Wishart|51.451|-0.2388
164792|You & Sea Ltd|56.0137|-4.7715
164793|54 North Maritime|54.4873|-0.6153
164797|Wilsonian Sailing Club|51.4125|0.5458
164798|West Midlands Fire Service|52.52|-1.67
164810|West Kirby Sailing Club|53.3643|-3.1801
164817|Windermere School|54.394|-2.9133
164824|Walton & Frinton Yacht Club Ltd|51.8539|1.2685
164825|Wells Dayboat Association|52.9569|0.8557
164826|Westbere Frostbite Sailing Association|51.304|1.142
164829|Wells Sailing Club|52.957|0.8602
164832|Andy Young|54.5154|-1.3826
164846|Whitby Yacht Club|54.4902|-0.6148
164847|Charles Hall-Thompson|51.4493|-0.1201
164849|Wirral Watersports Centre|53.3722|-3.1889
164852|Whitstable Yacht Club|51.3621|1.0254
164860|Charlie Stowe|52.8511|0.6192
164861|Madog Boat Yard|52.9189|-4.1313
164863|YMCA National Centre - Lakeside|54.2991|-2.9634
164864|Waveney & Oulton Broad Yacht Club|52.4736|1.7053
164871|Wimbleball Activity Centre|51.0669|-3.4785
164872|Windermere Quays Powerboat School|54.3616|-2.9274
164873|Western Isles Yacht Club|56.6228|-6.0722
164875|West Mersea Town Regatta|51.7785|0.9164
164884|West Mersea Yacht Club Ltd|51.7789|0.8995
164885|Wimbledon Park Watersports Centre|51.4369|-0.2074
164887|Wallasey Yacht Club|53.4373|-3.0426
164891|Woodbridge Cruising Club|52.0871|1.3166
164892|Welton Waters Activities Centre|53.7148|-0.5488
164894|Water Park|54.3029|-3.0885
164896|Victoria Dock Berth Holders Association|53.1445|-4.275
164897|Watermouth Yacht Club|51.2141|-4.0699
164898|West Lancashire Yacht Club|53.6555|-3.0095
164908|Waverides - Belfast|54.7113|-5.8124
164913|Westbere Sailing Opportunities|51.3043|1.151
164914|Wavelength Training|54.7113|-5.8109
164915|Christopher Knox|50.9111|-1.3981
164916|Waterside Lodge Scouts Activity Centre|53.6551|-3.0107
164919|Wormit Boating Club & Watersports Hub SCIO|56.4297|-2.9637
164925|Varne Boat Club Ltd|50.9744|0.9655
164929|Walton On The Naze Sea Cadets|51.843|1.2388
164931|Bob Wainwright|51.2807|-2.8624
164939|Wakering Yacht Club|51.5771|0.7249
164940|Upnor Sailing Club|51.4118|0.5303
164941|Weston Bay Yacht Club Ltd|51.3205|-2.9916
164942|Welland Yacht Club incorporating Witham Sailing Club|52.7723|-0.1627
164945|Windermere Lake Wardens|54.3544|-2.9308
164946|Torpoint Mosquito Sailing Club|50.3724|-4.1948
164953|Alresford Creek Boat Owners Co-operative|51.8368|0.9936
164956|Classic Channel Regatta|50.3532|-3.5728
164958|Eddystone Charity Pursuit|50.3668|-4.1312
164959|Enterprise Sailing Trust|52.4862|-1.8909
164961|Falmouth Classics Association|50.161|-5.0397
164964|Fleetwood Harbour Yacht Club|53.9131|-3.0171
164965|Vigilance of Brixham CIO|50.3962|-3.5129
164967|Helensburgh Challenger Group|56.0099|-4.762
164968|Highlands & Islands University Sailing Club|57.4765|-4.1921
164969|Humber Rescue|53.7142|-0.4481
164970|KSSC|51.9956|1.2664
164971|LNC Activities & Training CIC|52.4358|-1.8043
164974|Nancy Blackett Trust|52.0067|1.1942
164983|South West Youth Sailing Academy|50.4329|-3.5133
164987|UK North Blind Sailing Association|53.3742|-3.0024
164988|University of Falmouth Sailing Club|50.1685|-5.1255
164992|Derwenthaugh Sea Cadet Boat Station|54.9639|-1.6845
164993|Essex Marine Training Ltd|51.8053|1.0236
165138|Atlantic Pacific International Rescue|51.5079|0.044
165158|John Eaton|52.8787|0.4985
165162|Ruan O'Tiarnaigh|54.6547|-5.6742
165184|Cardiff International White Water Centre|51.4484|-3.1845
165810|Dreamseekers Sea School|50.1513|-5.0613
165811|Tritonia Scientific Ltd|56.4504|-5.44
165814|Kent Fire & Rescue Service|51.4369|0.7639
165816|Morecambe Sailing Club|54.0765|-2.8578
165823|SCC Hoylake|53.3732|-3.1724
165824|SCC Sir John Fisher Sailing Centre|54.1244|-3.2042
165826|SCC Northern Ireland Boat School|54.7054|-5.8022
165829|Skern Lodge Outdoor Centre|51.053|-4.2042
165830|Roadford Lake|50.6955|-4.2393
165831|St Peters Marina|54.9658|-1.5672
165834|Warwickshire Fire & Rescue Service|52.2917|-1.5406
165837|Army Sailing Association Northern Ireland|54.711|-5.8171
165838|Carrickfergus Marina Berth Holders Association|54.7114|-5.8133
165846|Menai Strait Joint Regatta Committee|53.2622|-4.0908
165850|Hydro Abersoch|52.822|-4.5094
165852|Blind At Sea|50.177|-5.0536
165866|6th Torbay Britannia Sea Scouts|50.4315|-3.5583
165867|City Training Group|51.4835|0.0596
165870|Loughor Lifeboat Training Centre|51.6639|-4.0786
165875|Sea Cadets - Crosby Boat Station|53.4704|-3.0292
165878|Sedbergh School|54.3113|-2.6274
165881|Lizard Hubs Sea Cadet Unit|50.829|-0.2086
165882|Lough Neagh Rescue|54.7168|-6.2407
165887|Thames Active|51.4917|0.0183
165888|Fishguard Sea Cadets|51.9952|-4.9696
165895|Loe Beach Watersports Centre|50.2169|-5.1111
165901|Aurora Sea School|51.6252|0.8219
165902|SR Training NI|54.7082|-6.2266
165911|Atlantic Pacific|51.5079|0.044
165919|Easyriders|50.695|-1.9295
165921|Ilfracombe Sea School|51.2108|-4.1126
165922|Renfrew Town Sea Scout Group|55.8784|-4.3888
165931|Cornish Sailing Academy|50.1527|-5.0661
165932|Robin Hoods Bay Grunwick Boat Club|54.4325|-0.5326
165933|Academy Sailing|51.6293|0.8037
165937|Faire Sailing|52.9646|0.7442
165941|Northern Wingfoil Centre|53.3724|-3.1886
165942|Hydro Pwllheli|52.8856|-4.4078
165946|Powerboat Alpha 1|51.4031|0.532
165948|Mark Warner - Aeolian Village|51.4934|-0.2239
165953|Tees River Rescue|54.5611|-1.3101
165954|Hatt Adventures|50.8109|-0.0932
165958|Brighton Watersports Sailing Centre|50.8073|0.0358
165962|CM Marine|53.5058|-2.7982
165965|Harbourside Sea School|53.3911|-2.9877
165971|Findhorn Watersports|57.6606|-3.6137
165972|Jet Ski World|51.3921|1.4055
165975|Ramsgate Sailing School|51.3288|1.4151
165990|The Norfolk Charitable Trust|52.9554|1.0156
165992|Rousay Sailing Club|59.1308|-2.9861
165994|Skye Powerboat|57.6309|-6.2203
166000|Luiza Powerboat Training|51.0808|1.1864
166010|Flow Watersports|50.6958|-1.9311
166016|Chieftain Training - London|51.4844|-0.0221
166022|Sheppey Boat Training|51.4169|0.7411
166030|Marine Action|51.4037|0.5322
166034|Marine Pro Academy|51.2038|-3.4681
166045|Chieftain Training - Southampton (SWAC)|50.8983|-1.3874
166049|Raspberry Watersports|53.1872|-4.2054
168413|To The Horizon Limited|51.4047|0.5319
172701|Ferry Nab Bowness-on-Windermere|54.3553|-2.9284
172702|Itchenor|50.8069|-0.8658
172707|Southampton Sailing Club Public Slipway|50.8895|-1.383
172709|Craobh Haven|56.2118|-5.5547
173565|Dart Marine Academy|50.3497|-3.5778
174283|Blakeney Point|52.958|1.017
174287|Wroxham to Ranworth|52.6977|1.4138
174291|The Swale|51.4168|0.7403
174299|Coniston Water|54.3638|-3.0662
174302|Ullswater|54.5953|-2.8409
174303|Brownsea Island|50.7112|-1.9718
174309|Cardiff Bay|51.4621|-3.1797
174313|Menai Straits|53.2622|-4.0906
183382|Weir Quay|50.4606|-4.2073
183384|Plymouth - Saltash Passage|50.4068|-4.2013
183386|Plymouth - Mutton Cove|50.3655|-4.1772
183387|Plymouth - Richmond Walk|50.3651|-4.1694
183394|Plymouth - Commercial Wharf|50.3644|-4.1343
183396|Plymouth - Jubilee Green|50.4068|-4.2012
183397|Plymouth - Saltash Town Quay|50.4077|-4.2059
183399|Scapa Flow - St Mary's Village|58.896|-2.9114
183400|Scapa Flow - Stromness SC|58.9534|-3.2976
183401|Scapa Flow - St Margarets Hope|58.826|-2.9608
185072|Pwllheli Powerboat Training Centre|52.8855|-4.4028
187007|Abersoch Watersports|52.8243|-4.5063"""


def classify_location(lat, lng, name):
    """Determine UK region and country from coordinates."""
    lat = float(lat)
    lng = float(lng)
    name_lower = name.lower()

    # Northern Ireland (approximate bounding box)
    if lng < -5.4 and lat > 53.9 and lat < 55.4:
        return 'GB', 'Northern Ireland', 'Belfast'

    # Scotland
    if lat > 55.8 and (lat > 57.0 or lng < -3.0):
        return 'GB', 'Scotland', 'Scotland'
    if lat > 56.5:
        return 'GB', 'Scotland', 'Scotland'
    if lat > 55.5 and lng < -1.5:
        return 'GB', 'Scotland', 'Scotland'

    # Wales
    if lng < -2.9 and lat < 53.5 and lat > 51.3:
        return 'GB', 'Wales', 'Wales'

    # England regions
    if lat > 54.5:
        return 'GB', 'England', 'North England'
    if lat > 53.5:
        return 'GB', 'England', 'North England'
    if lat > 52.5:
        return 'GB', 'England', 'Midlands'
    if lat > 51.8:
        return 'GB', 'England', 'East England'
    if lng < -2.5:
        return 'GB', 'England', 'South West'
    if lng < -0.5:
        return 'GB', 'England', 'South England'
    return 'GB', 'England', 'South East'


def score_club(name, lat, lng):
    """Score club 0-100 based on prestige signals."""
    name_lower = name.lower()
    lat_f = float(lat)
    lng_f = float(lng)

    # Prestige signals
    premium = 3
    if any(x in name_lower for x in ['royal', 'corinthian', 'imperial', 'oxford', 'cambridge', 'university']):
        premium = 9
    elif any(x in name_lower for x in ['yacht club', 'cruising club', 'sailing club']):
        premium = 7
    elif 'sea school' in name_lower or 'sailing school' in name_lower or 'marine school' in name_lower:
        premium = 6

    # Geographic prestige
    geo = 5
    # South coast / Solent — highest density premium sailors
    if lat_f > 50.5 and lat_f < 51.0 and lng_f > -2.0 and lng_f < 0.5:
        geo = 8
    # Clyde / Scotland West
    elif lat_f > 55.5 and lng_f < -4.0:
        geo = 7
    # East Anglia / Suffolk / Essex
    elif lat_f > 51.5 and lat_f < 52.8 and lng_f > 0.5:
        geo = 6

    commercial = 5
    marine = 8
    strategic = 5
    ease = 6

    raw = (commercial * 0.20 + premium * 0.20 + marine * 0.20 + 5 * 0.10 + strategic * 0.20 + ease * 0.10)
    score = round(raw * 10)
    score = max(10, min(100, score))

    if score >= 70:
        tier = 'A'
    elif score >= 50:
        tier = 'B'
    elif score >= 30:
        tier = 'C'
    else:
        tier = 'D'

    return score, tier


def main():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    inserted = skipped = 0
    clubs = []

    for line in RYA_RAW.strip().split('\n'):
        parts = line.split('|')
        if len(parts) != 4:
            continue
        rya_id, name, lat, lng = parts
        clubs.append((rya_id, name.strip(), lat.strip(), lng.strip()))

    print(f"Processing {len(clubs)} RYA clubs...")

    for rya_id, name, lat, lng in clubs:
        # Skip individuals (first + last name only, no org keyword)
        name_words = name.split()
        org_keywords = ['club', 'centre', 'association', 'trust', 'school', 'academy', 'yacht',
                        'sailing', 'marine', 'maritime', 'sea', 'boat', 'watersport', 'training',
                        'college', 'university', 'society', 'group', 'ltd', 'cic', 'cio', 'scio',
                        'scouts', 'cadets', 'rescue', 'bay', 'harbour', 'port', 'water', 'outdoor',
                        'adventure', 'regatta', 'federation', 'council', 'foundation', 'service']
        is_org = any(kw in name.lower() for kw in org_keywords)
        if not is_org and len(name_words) <= 3:
            continue  # skip apparent individual instructors

        # Check duplicate by name
        existing = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name) = LOWER(?)", (name,)
        ).fetchone()
        if existing:
            skipped += 1
            continue

        cc, country, region = classify_location(lat, lng, name)
        opp_score, tier = score_club(name, lat, lng)

        # Determine outlet type
        nl = name.lower()
        if any(x in nl for x in ['sea school', 'sailing school', 'marine school', 'maritime academy', 'powerboat school', 'training']):
            outlet_type = 'Sailing School'
        elif any(x in nl for x in ['yacht club', 'sailing club', 'cruising club', 'boat club', 'motorboat', 'motor yacht']):
            outlet_type = 'Yacht Club'
        elif any(x in nl for x in ['chandler', 'marine store', 'ship store']):
            outlet_type = 'Marine Chandlery'
        elif any(x in nl for x in ['marina', 'harbour', 'port', 'haven']):
            outlet_type = 'Marina'
        elif any(x in nl for x in ['university', 'college', 'school', 'scout', 'cadet', 'youth', 'outward bound', 'outdoor', 'adventure', 'activity centre', 'watersport']):
            outlet_type = 'Sailing School'
        else:
            outlet_type = 'Sailing Club'

        org_id = 'atlas_ORG_' + uuid.uuid4().hex[:6].upper()
        loc_id = 'atlas_LOC_' + uuid.uuid4().hex[:6].upper()
        opp_id = 'atlas_OPP_' + uuid.uuid4().hex[:6].upper()
        com_id = 'atlas_COM_' + uuid.uuid4().hex[:6].upper()

        db.execute(
            """INSERT INTO organisations (id, name, outlet_type, country_code, status, data_quality, source_primary, source_notes)
               VALUES (?, ?, ?, ?, 'ACTIVE', 'RAW', 'RYA Directory 2026', ?)""",
            (org_id, name, outlet_type, cc, f'RYA id {rya_id} — PROSPECT')
        )

        db.execute(
            """INSERT INTO locations (id, org_id, town, county, country, latitude, longitude, country_code)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (loc_id, org_id, name, region, country, float(lat), float(lng), cc)
        )

        db.execute(
            """INSERT INTO opportunities (id, org_id, opportunity_score, score_tier,
               score_marine_relevance, score_ease_acquisition, priority_notes)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (opp_id, org_id, opp_score,
             'TIER_1' if tier == 'A' else 'TIER_2' if tier == 'B' else 'TIER_3' if tier == 'C' else 'TIER_4',
             8, 6, 'RYA-affiliated sailing organisation — UK prospect')
        )

        db.execute(
            """INSERT INTO commercial (id, org_id, positioning)
               VALUES (?, ?, 'PREMIUM')""",
            (com_id, org_id)
        )

        inserted += 1

    db.commit()
    db.close()

    print(f"\nDone: {inserted} inserted, {skipped} skipped (already exist)")

    # Summary
    db2 = sqlite3.connect(DB_PATH)
    rows = db2.execute(
        """SELECT o.score_tier, COUNT(*) as n FROM opportunities o
           JOIN organisations org ON o.org_id = org.id
           WHERE org.country_code = 'GB'
           GROUP BY o.score_tier ORDER BY o.score_tier"""
    ).fetchall()
    print("\nUK org tier breakdown:")
    for r in rows:
        print(f"  {r[0]}: {r[1]}")

    total_gb = db2.execute(
        "SELECT COUNT(*) FROM organisations WHERE country_code='GB'"
    ).fetchone()[0]
    print(f"\nTotal GB organisations in Atlas: {total_gb}")
    db2.close()


if __name__ == '__main__':
    main()
