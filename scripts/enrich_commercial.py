#!/usr/bin/env python3
"""
Enrich commercial and digital tables for Henri Lloyd Atlas DB.
Only updates rows where values are currently NULL.
Covers all Tier 1 / Tier 2 organisations (opportunity_score >= 50).
"""

import sqlite3

DB_PATH = "/Users/christopherhammond/Downloads/project-atlas/db/atlas.db"

# ──────────────────────────────────────────────────────────────────────────────
# COMMERCIAL DATA
# Keys are org IDs.
# Values: (turnover_est_gbp, employees_est, turnover_confidence, positioning_confidence)
# ──────────────────────────────────────────────────────────────────────────────

COMMERCIAL_DATA = {
    # ── DEPARTMENT STORES ─────────────────────────────────────────────────────
    "atlas_ORG_D2817F21":  (2000000000, 5000, "HIGH",   "HIGH"),   # Harrods
    "atlas_ORG_38840BA2":  (750000000,  1800, "HIGH",   "HIGH"),   # Selfridges London Oxford Street (flagship ~50% of group)
    "atlas_ORG_6CE39DF4":  (250000000,  600,  "MEDIUM", "HIGH"),   # Selfridges Manchester
    "atlas_ORG_477B7B44":  (250000000,  600,  "MEDIUM", "HIGH"),   # Selfridges Birmingham
    "atlas_ORG_5A420EAB":  (150000000,  400,  "MEDIUM", "HIGH"),   # Selfridges Exchange Square Manchester
    "atlas_ORG_582E7328":  (200000000,  700,  "HIGH",   "HIGH"),   # Liberty London
    "atlas_ORG_599B0219":  (150000000,  500,  "HIGH",   "HIGH"),   # Harvey Nichols London (flagship)
    "atlas_ORG_35DE0F80":  (40000000,   180,  "MEDIUM", "HIGH"),   # Harvey Nichols Edinburgh
    "atlas_ORG_10C69F6F":  (40000000,   180,  "MEDIUM", "HIGH"),   # Harvey Nichols Manchester
    "atlas_ORG_964B6C07":  (35000000,   150,  "MEDIUM", "HIGH"),   # Harvey Nichols Leeds
    "atlas_ORG_CC89CDE8":  (35000000,   150,  "MEDIUM", "HIGH"),   # Harvey Nichols Birmingham
    "atlas_ORG_94650B13":  (150000000,  450,  "MEDIUM", "HIGH"),   # George Henry Lee (John Lewis Liverpool)
    "atlas_ORG_94B68234":  (500000000,  1500, "HIGH",   "HIGH"),   # John Lewis Oxford Street
    "atlas_ORG_CDBEEDC8":  (250000000,  750,  "HIGH",   "HIGH"),   # John Lewis Edinburgh
    "atlas_ORG_C192CD2F":  (80000000,   300,  "MEDIUM", "HIGH"),   # Fenwick Bond Street London
    "atlas_ORG_305A3749":  (120000000,  500,  "HIGH",   "HIGH"),   # Fenwick Newcastle (flagship)
    "atlas_ORG_13BD0CF4":  (50000000,   200,  "MEDIUM", "HIGH"),   # Fenwick York
    "atlas_ORG_5A7C1BE7":  (40000000,   180,  "MEDIUM", "HIGH"),   # Fenwick Brent Cross
    "atlas_ORG_651F285A":  (40000000,   180,  "MEDIUM", "HIGH"),   # Fenwick Windsor
    "atlas_ORG_ABE66C68":  (35000000,   150,  "MEDIUM", "HIGH"),   # Fenwick Colchester
    "atlas_ORG_25C18B4B":  (35000000,   150,  "MEDIUM", "HIGH"),   # Fenwick Tunbridge Wells
    "atlas_ORG_CF590FC9":  (25000000,   100,  "LOW",    "HIGH"),   # Harrods H Beauty (sub-brand)
    "atlas_ORG_6480A91F":  (50000000,   200,  "MEDIUM", "HIGH"),   # Jarrold Norwich

    # ── PREMIUM / LUXURY FASHION ──────────────────────────────────────────────
    "atlas_ORG_13DA35FE":  (120000000,  1200, "MEDIUM", "HIGH"),   # Seasalt Cornwall (65 stores)
    "atlas_ORG_5966327E":  (50000000,   150,  "MEDIUM", "HIGH"),   # Browns Fashion
    "atlas_ORG_9339E524":  (200000000,  300,  "MEDIUM", "HIGH"),   # Matches Fashion (online-led, now in admin / wound down – use last known)
    "atlas_ORG_9AE18EAA":  (100000000,  200,  "MEDIUM", "HIGH"),   # END. Clothing
    "atlas_ORG_67581CD2":  (80000000,   200,  "MEDIUM", "MEDIUM"), # Flannels London
    "atlas_ORG_1885B60E":  (40000000,   120,  "MEDIUM", "MEDIUM"), # Flannels Manchester
    "atlas_ORG_A5327E19":  (25000000,   80,   "LOW",    "MEDIUM"), # Flannels Leeds
    "atlas_ORG_468560F2":  (25000000,   80,   "LOW",    "MEDIUM"), # Flannels Birmingham
    "atlas_ORG_342D50D8":  (20000000,   70,   "LOW",    "MEDIUM"), # Flannels Newcastle
    "atlas_ORG_E6A00019":  (20000000,   70,   "LOW",    "MEDIUM"), # Flannels Glasgow
    "atlas_ORG_C1D51491":  (20000000,   70,   "LOW",    "MEDIUM"), # Flannels Bristol
    "atlas_ORG_9DA5B7C3":  (15000000,   50,   "LOW",    "MEDIUM"), # Flannels Sheffield
    "atlas_ORG_163FA6F0":  (30000000,   120,  "MEDIUM", "MEDIUM"), # Cruise Fashion (8 stores)
    "atlas_ORG_CA73910B":  (12000000,   50,   "LOW",    "MEDIUM"), # Cruise Glasgow
    "atlas_ORG_C6D43C33":  (12000000,   50,   "LOW",    "MEDIUM"), # Cruise Edinburgh
    "atlas_ORG_6D89AD9C":  (40000000,   100,  "MEDIUM", "MEDIUM"), # Mainline Menswear
    "atlas_ORG_722A4DEC":  (20000000,   60,   "MEDIUM", "MEDIUM"), # Coggles
    "atlas_ORG_E084C092":  (25000000,   120,  "MEDIUM", "MEDIUM"), # Scotts Menswear (12 stores)
    "atlas_ORG_C6F46D04":  (35000000,   150,  "MEDIUM", "MEDIUM"), # Tessuti (18 stores)
    "atlas_ORG_5071CC4C":  (100000000,  800,  "MEDIUM", "HIGH"),   # Crew Clothing Company (80 stores) – same as below but separate record
    "atlas_ORG_B663F41E":  (100000000,  800,  "MEDIUM", "HIGH"),   # Crew Clothing (duplicate/variant)
    "atlas_ORG_FDC7AFD8":  (200000000,  1500, "HIGH",   "HIGH"),   # Reiss (70 stores)
    "atlas_ORG_07BC5190":  (350000000,  1200, "HIGH",   "HIGH"),   # Boden (mail order + 2 stores)
    "atlas_ORG_8F856FE4":  (150000000,  1200, "HIGH",   "HIGH"),   # Joules (90 stores)
    "atlas_ORG_BA781902":  (150000000,  1200, "HIGH",   "HIGH"),   # Joules (variant record)
    "atlas_ORG_20103E86":  (80000000,   300,  "MEDIUM", "HIGH"),   # Castore (12 stores)
    "atlas_ORG_93D0D5F5":  (8000000,    30,   "LOW",    "HIGH"),   # Oi Polloi
    "atlas_ORG_A0BCB398":  (6000000,    25,   "LOW",    "HIGH"),   # Stuarts London
    "atlas_ORG_BFF3FA8C":  (15000000,   60,   "LOW",    "MEDIUM"), # Woodhouse Clothing (4 stores)
    "atlas_ORG_F3653590":  (5000000,    20,   "LOW",    "HIGH"),   # Goodhood
    "atlas_ORG_9F4C3D63":  (5000000,    20,   "LOW",    "MEDIUM"), # Psyche Menswear
    "atlas_ORG_3A0085C4":  (10000000,   40,   "LOW",    "MEDIUM"), # The Idle Man (online)
    "atlas_ORG_63BF7236":  (8000000,    30,   "LOW",    "MEDIUM"), # Atterley
    "atlas_ORG_B9A02C66":  (4000000,    15,   "LOW",    "HIGH"),   # HEWI London
    "atlas_ORG_33E646F7":  (25000000,   120,  "MEDIUM", "HIGH"),   # Finisterre (10 stores)
    "atlas_ORG_672E80B4":  (20000000,   100,  "MEDIUM", "HIGH"),   # Finisterre (5 stores / variant)
    "atlas_ORG_437B44BB":  (4000000,    15,   "LOW",    "HIGH"),   # Trunk Clothiers
    "atlas_ORG_91EBB8D3":  (5000000,    20,   "LOW",    "MEDIUM"), # Hervia
    "atlas_ORG_0D2B20AD":  (4000000,    15,   "LOW",    "HIGH"),   # The Dressing Room
    "atlas_ORG_10FD7116":  (3000000,    12,   "LOW",    "MEDIUM"), # Son of a Stag (2 stores)
    "atlas_ORG_7BB2AD40":  (3000000,    12,   "LOW",    "HIGH"),   # Present London
    "atlas_ORG_C468596F":  (4000000,    15,   "LOW",    "MEDIUM"), # Aphrodite 1994
    "atlas_ORG_ADAB0724":  (6000000,    25,   "LOW",    "HIGH"),   # Folk (2 stores)
    "atlas_ORG_18F3267B":  (2000000,    8,    "LOW",    "MEDIUM"), # Pegs
    "atlas_ORG_A59E30B0":  (3000000,    12,   "LOW",    "MEDIUM"), # The Bureau Belfast
    "atlas_ORG_32F677AF":  (2500000,    10,   "LOW",    "MEDIUM"), # Aspecto
    "atlas_ORG_E7163E3F":  (2000000,    8,    "LOW",    "MEDIUM"), # The Changing Room
    "atlas_ORG_49E0D9AD":  (20000000,   100,  "MEDIUM", "HIGH"),   # Sunspel (8 stores)
    "atlas_ORG_1C6A6A3C":  (3000000,    12,   "LOW",    "HIGH"),   # Hostem
    "atlas_ORG_2CBB6645":  (40000000,   350,  "MEDIUM", "HIGH"),   # Rohan (30 stores – fashion variant)
    "atlas_ORG_E554F7B7":  (5000000,    20,   "LOW",    "HIGH"),   # Walker Slater (3 stores)

    # ── OUTDOOR / SPORTS ──────────────────────────────────────────────────────
    "atlas_ORG_A419310D":  (80000000,   200,  "MEDIUM", "HIGH"),   # Arc'teryx UK (3 stores + concessions)
    "atlas_ORG_B4FA4514":  (200000000,  800,  "HIGH",   "HIGH"),   # Cotswold Outdoor (65 stores)
    "atlas_ORG_67453D0A":  (30000000,   200,  "MEDIUM", "HIGH"),   # Ellis Brigham (10 stores)
    "atlas_ORG_7C683A30":  (25000000,   150,  "MEDIUM", "HIGH"),   # Tiso (8 stores)
    "atlas_ORG_358C0AFB":  (200000000,  1200, "HIGH",   "HIGH"),   # Sweaty Betty (60 stores)
    "atlas_ORG_185B4E48":  (40000000,   150,  "MEDIUM", "HIGH"),   # Patagonia UK (3 stores)
    "atlas_ORG_D4AB1598":  (4000000,    15,   "LOW",    "HIGH"),   # Outside (1 store)
    "atlas_ORG_EB4A72C2":  (5000000,    20,   "LOW",    "HIGH"),   # Rock + Run (2 stores)
    "atlas_ORG_CDA95EFA":  (400000000,  3000, "HIGH",   "HIGH"),   # Go Outdoors (67 stores)
    "atlas_ORG_3494DAA0":  (50000000,   300,  "MEDIUM", "HIGH"),   # Snow+Rock (20 stores)
    "atlas_ORG_CB390C07":  (50000000,   450,  "MEDIUM", "HIGH"),   # Rohan (26 stores – outdoor variant)
    "atlas_ORG_2B577C84":  (30000000,   150,  "MEDIUM", "HIGH"),   # Berghaus (direct brand)
    "atlas_ORG_876BEEA9":  (15000000,   80,   "MEDIUM", "HIGH"),   # Alpkit (8 stores)
    "atlas_ORG_7E828AC5":  (200000000,  2000, "MEDIUM", "HIGH"),   # OCC (Snow+Rock/Cotswold parent group ~120 stores)
    "atlas_ORG_47831D1E":  (8000000,    30,   "LOW",    "MEDIUM"), # Simply Hike (online)
    "atlas_ORG_A925EF0E":  (100000000,  700,  "MEDIUM", "HIGH"),   # Millets (50 stores)
    "atlas_ORG_960FA192":  (300000000,  2500, "HIGH",   "HIGH"),   # Fat Face (200 stores)
    "atlas_ORG_703BFC8A":  (300000000,  3000, "HIGH",   "HIGH"),   # Mountain Warehouse (330 stores)
    "atlas_ORG_AC365844":  (80000000,   600,  "MEDIUM", "HIGH"),   # Trespass (180 stores)
    "atlas_ORG_F9FC5F2A":  (200000000,  1500, "HIGH",   "HIGH"),   # Regatta Great Outdoors (60 stores)
    "atlas_ORG_9D4B5431":  (30000000,   250,  "MEDIUM", "HIGH"),   # Saltrock (22 stores)
    "atlas_ORG_39634715":  (80000000,   600,  "MEDIUM", "HIGH"),   # Charles Clinkard (35 stores)
    "atlas_ORG_32320F4C":  (60000000,   400,  "MEDIUM", "HIGH"),   # Blacks (30 stores)
    "atlas_ORG_9A3DC7ED":  (15000000,   80,   "MEDIUM", "MEDIUM"), # West Marine UK / Force 4 (12 locations)

    # ── ONLINE RETAIL ─────────────────────────────────────────────────────────
    "atlas_ORG_A5C50C1E":  (500000000,  1000, "MEDIUM", "HIGH"),   # Zalando UK (revenue attributed to UK)
    "atlas_ORG_96DB0829":  (3500000000, 3500, "HIGH",   "HIGH"),   # ASOS (duplicate 1)
    "atlas_ORG_28F08A61":  (3500000000, 3500, "HIGH",   "HIGH"),   # ASOS (duplicate 2)
    "atlas_ORG_A091AE9F":  (600000000,  1000, "MEDIUM", "HIGH"),   # Very
    "atlas_ORG_A7D3FD93":  (600000000,  1000, "MEDIUM", "HIGH"),   # Very (duplicate)
    "atlas_ORG_A7729684":  (50000000,   150,  "MEDIUM", "MEDIUM"), # Surfdome
    "atlas_ORG_6FC64BE6":  (200000000,  400,  "MEDIUM", "HIGH"),   # Wiggle
    "atlas_ORG_5DA73448":  (80000000,   200,  "MEDIUM", "MEDIUM"), # Pro:Direct Sport
    "atlas_ORG_9B48556C":  (15000000,   50,   "LOW",    "MEDIUM"), # SportPursuit
    "atlas_ORG_B0415738":  (8000000,    30,   "LOW",    "MEDIUM"), # Absolute Snow
    "atlas_ORG_3B4A18FE":  (100000000,  300,  "MEDIUM", "MEDIUM"), # M&M Direct
    "atlas_ORG_EC86956D":  (200000000,  500,  "MEDIUM", "HIGH"),   # J.D. Williams
    "atlas_ORG_21075C8E":  (100000000,  200,  "LOW",    "MEDIUM"), # Fruugo UK
    "atlas_ORG_03A1682A":  (10000000,   40,   "LOW",    "MEDIUM"), # Webtogs
    "atlas_ORG_2324886D":  (20000000,   50,   "LOW",    "MEDIUM"), # SurfStitch UK
    "atlas_ORG_722F7EAC":  (5000000,    20,   "LOW",    "MEDIUM"), # Chase Watersports

    # ── MARINE CHANDLERS ──────────────────────────────────────────────────────
    "atlas_ORG_4E234CA8":  (20000000,   100,  "MEDIUM", "HIGH"),   # Ocean Safety (specialist safety)
    "atlas_ORG_A8CCB241":  (5000000,    25,   "MEDIUM", "HIGH"),   # Arthur Beale
    "atlas_ORG_6F776444":  (8000000,    40,   "MEDIUM", "HIGH"),   # Cowes Chandlery
    "atlas_ORG_A627437E":  (15000000,   80,   "MEDIUM", "HIGH"),   # Kelvin Hughes (nav/charts specialist)
    "atlas_ORG_3043DF85":  (30000000,   150,  "MEDIUM", "HIGH"),   # Marine Super Store (7 stores)
    "atlas_ORG_4B66112C":  (15000000,   80,   "MEDIUM", "HIGH"),   # Force 4 Chandlery (6 stores)
    "atlas_ORG_C7588599":  (5000000,    20,   "MEDIUM", "MEDIUM"), # Jimmy Green Marine
    "atlas_ORG_DCDF24BD":  (20000000,   100,  "MEDIUM", "HIGH"),   # Spinlock (manufacturer/specialist)
    "atlas_ORG_53F5F3FB":  (3000000,    15,   "LOW",    "MEDIUM"), # Fox's Chandlery
    "atlas_ORG_35CA5A3B":  (3000000,    15,   "LOW",    "MEDIUM"), # Hamble Point Chandlery
    "atlas_ORG_561A9D42":  (2500000,    12,   "LOW",    "MEDIUM"), # Ocean Chandlery
    "atlas_ORG_58FD169F":  (2500000,    12,   "LOW",    "MEDIUM"), # Ellis Marine
    "atlas_ORG_9ECC54AC":  (3000000,    15,   "LOW",    "MEDIUM"), # Salcombe Chandlery
    "atlas_ORG_141CA4AE":  (4000000,    18,   "LOW",    "MEDIUM"), # Premier Ship Models / Premier Chandlery
    "atlas_ORG_900291DA":  (2000000,    10,   "LOW",    "MEDIUM"), # Burgess Marine
    "atlas_ORG_2727D17D":  (2000000,    10,   "LOW",    "MEDIUM"), # Shearwater Marine
    "atlas_ORG_293EE64B":  (2000000,    10,   "LOW",    "MEDIUM"), # Allspars
    "atlas_ORG_27257A4A":  (2500000,    12,   "LOW",    "MEDIUM"), # West Marine UK / Bosun's Locker
    "atlas_ORG_9330EEA0":  (2000000,    10,   "LOW",    "MEDIUM"), # Trafalgar Chandlery
    "atlas_ORG_9E4069E0":  (2000000,    10,   "LOW",    "MEDIUM"), # Lymington Chandlers
    "atlas_ORG_BCE2A149":  (2000000,    10,   "LOW",    "MEDIUM"), # Clyde Chandlers
    "atlas_ORG_4586AE0D":  (10000000,   60,   "LOW",    "MEDIUM"), # Cosalt International (4 stores)
    "atlas_ORG_0105CDA4":  (1500000,    8,    "LOW",    "MEDIUM"), # Quay Maritime
    "atlas_ORG_55AC89B8":  (1200000,    6,    "LOW",    "MEDIUM"), # Port Edgar Marina Chandlery
    "atlas_ORG_D807446B":  (1200000,    6,    "LOW",    "MEDIUM"), # Titchmarsh Marina Chandlery
    "atlas_ORG_61C0EF37":  (1200000,    6,    "LOW",    "MEDIUM"), # Northney Marina Chandlery
    "atlas_ORG_AB159E1B":  (1500000,    8,    "LOW",    "MEDIUM"), # Crusader Sails and Chandlery
    "atlas_ORG_5B8D2796":  (1200000,    6,    "LOW",    "MEDIUM"), # Conwy Marina Chandlery
    "atlas_ORG_81568F73":  (1000000,    5,    "LOW",    "MEDIUM"), # Caley Marina Chandlery
    "atlas_ORG_9FB95DCC":  (1000000,    5,    "LOW",    "MEDIUM"), # Conway Quay Chandlery
    "atlas_ORG_C0A99C54":  (1000000,    5,    "LOW",    "MEDIUM"), # Brunel Quays Chandlery
    "atlas_ORG_2AE35312":  (800000,     4,    "LOW",    "MEDIUM"), # T&D Chandlery (Tollesbury)
    "atlas_ORG_97584370":  (800000,     4,    "LOW",    "MEDIUM"), # Windfall Chandlery
    "atlas_ORG_FA965DEF":  (1500000,    7,    "LOW",    "MEDIUM"), # Poole Chandlery
    "atlas_ORG_E7025BB3":  (1000000,    5,    "LOW",    "MEDIUM"), # Carrickfergus Marina Chandlery

    # ── MARINAS ───────────────────────────────────────────────────────────────
    "atlas_ORG_14DB040F":  (5000000,    35,   "LOW",    "HIGH"),   # Lymington Yacht Haven
    "atlas_ORG_752810B2":  (4000000,    30,   "LOW",    "HIGH"),   # Portavadie Marina
    "atlas_ORG_EFE0F17B":  (6000000,    40,   "LOW",    "HIGH"),   # St Katharine Docks Marina (London premium)
    "atlas_ORG_C4FEA2F2":  (5000000,    35,   "LOW",    "MEDIUM"), # Port Solent Marina
    "atlas_ORG_BD8CFA3E":  (4000000,    30,   "LOW",    "MEDIUM"), # Hamble Point Marina
    "atlas_ORG_814289D7":  (5000000,    35,   "LOW",    "MEDIUM"), # Cowes Yacht Haven
    "atlas_ORG_64F5008B":  (3000000,    20,   "LOW",    "MEDIUM"), # East Cowes Marina
    "atlas_ORG_5232CD4C":  (5000000,    35,   "LOW",    "MEDIUM"), # Ocean Village Marina
    "atlas_ORG_C1E6BD70":  (4000000,    30,   "LOW",    "MEDIUM"), # Sovereign Harbour Marina
    "atlas_ORG_A23D49A1":  (3000000,    20,   "LOW",    "MEDIUM"), # Royal Norfolk and Suffolk Yacht Club Marina
    "atlas_ORG_8DC27392":  (4000000,    28,   "LOW",    "MEDIUM"), # Swanwick Marina
    "atlas_ORG_B9F704C2":  (4000000,    28,   "LOW",    "MEDIUM"), # Haslar Marina
    "atlas_ORG_6EE351BD":  (5000000,    35,   "LOW",    "MEDIUM"), # Largs Yacht Haven
    "atlas_ORG_4AB81293":  (3000000,    22,   "LOW",    "HIGH"),   # Mylor Yacht Harbour
    "atlas_ORG_9D3482C5":  (4000000,    28,   "LOW",    "HIGH"),   # Salcombe Harbour
    "atlas_ORG_47D3C24B":  (3500000,    25,   "LOW",    "HIGH"),   # Dart Marina
    "atlas_ORG_443F8580":  (6000000,    40,   "LOW",    "MEDIUM"), # Chichester Marina (large)
    "atlas_ORG_55F41F09":  (2500000,    18,   "LOW",    "HIGH"),   # Buckler's Hard Yacht Harbour

    # ── BOAT BUILDERS ─────────────────────────────────────────────────────────
    "atlas_ORG_54444F52":  (350000000,  3500, "HIGH",   "HIGH"),   # Princess Yachts
    "atlas_ORG_DE4DECFD":  (250000000,  2500, "HIGH",   "HIGH"),   # Sunseeker International
    "atlas_ORG_F957B630":  (50000000,   300,  "MEDIUM", "HIGH"),   # Oyster Marine

    # ── BOAT DEALERS / BROKERS ────────────────────────────────────────────────
    "atlas_ORG_549AE44A":  (20000000,   80,   "LOW",    "MEDIUM"), # Marine Megastore
    "atlas_ORG_AE4A9ADB":  (15000000,   80,   "LOW",    "MEDIUM"), # Force 4 Chandlery (boat dealer variant)
    "atlas_ORG_A458A4AD":  (10000000,   30,   "LOW",    "HIGH"),   # Sunseeker London (dealer)
    "atlas_ORG_B2190556":  (8000000,    25,   "LOW",    "HIGH"),   # Oyster Yachts dealer
    "atlas_ORG_AF9DC3BD":  (15000000,   40,   "LOW",    "HIGH"),   # Princess Yachts Sunseeker dealership (Poole)
    "atlas_ORG_DF63056C":  (10000000,   35,   "LOW",    "MEDIUM"), # Ancasta Port Hamble
    "atlas_ORG_288525F5":  (10000000,   35,   "LOW",    "MEDIUM"), # Ancasta Port Solent
    "atlas_ORG_35CE405B":  (8000000,    25,   "LOW",    "HIGH"),   # Marine Projects (Plymouth)
    "atlas_ORG_885B4512":  (25000000,   80,   "LOW",    "HIGH"),   # Fairline Yachts UK dealer network
    "atlas_ORG_38C74ADD":  (15000000,   40,   "LOW",    "HIGH"),   # Azimut Yachts UK
    "atlas_ORG_CE3FD36D":  (10000000,   30,   "LOW",    "HIGH"),   # Simpson Marine UK
    "atlas_ORG_91CF8078":  (15000000,   50,   "LOW",    "HIGH"),   # Berthon Boat Company (broker)
    "atlas_ORG_98A7D8F0":  (5000000,    20,   "LOW",    "HIGH"),   # X-Yachts UK / Berthon
    "atlas_ORG_B03468A3":  (5000000,    20,   "LOW",    "HIGH"),   # Hallberg-Rassy UK / Berthon

    # ── SAILING SCHOOLS / EVENTS ──────────────────────────────────────────────
    "atlas_ORG_6056A10C":  (5000000,    30,   "LOW",    "HIGH"),   # The Ocean Race UK
    "atlas_ORG_948748E8":  (8000000,    40,   "MEDIUM", "HIGH"),   # RORC
    "atlas_ORG_4CA45E87":  (25000000,   200,  "MEDIUM", "HIGH"),   # RYA
    "atlas_ORG_65D45FAF":  (5000000,    30,   "MEDIUM", "HIGH"),   # Cowes Week Ltd
    "atlas_ORG_F3B93A84":  (10000000,   50,   "MEDIUM", "HIGH"),   # Clipper Race
    "atlas_ORG_F2F021C7":  (3000000,    20,   "LOW",    "HIGH"),   # Hamble School of Yachting

    # ── YACHT CLUBS ───────────────────────────────────────────────────────────
    "atlas_ORG_0DF6CFC3":  (3000000,    25,   "LOW",    "HIGH"),   # Royal Yacht Squadron
    "atlas_ORG_0A095C9C":  (1500000,    12,   "LOW",    "HIGH"),   # Royal Southern YC
    "atlas_ORG_F24C860A":  (1200000,    10,   "LOW",    "HIGH"),   # Royal Lymington YC
    "atlas_ORG_C35A3C83":  (800000,     8,    "LOW",    "HIGH"),   # Royal Corinthian YC
    "atlas_ORG_4147F0F1":  (800000,     8,    "LOW",    "HIGH"),   # Royal Forth YC
    "atlas_ORG_46523C77":  (1000000,    8,    "LOW",    "HIGH"),   # Parkstone YC
    "atlas_ORG_0EE30482":  (800000,     8,    "LOW",    "HIGH"),   # Royal Harwich YC
    "atlas_ORG_8EC567EF":  (800000,     8,    "LOW",    "HIGH"),   # Royal Western YC of England
    "atlas_ORG_1E3BD24B":  (2000000,    20,   "LOW",    "HIGH"),   # Royal Thames YC
    "atlas_ORG_0431E3BB":  (1200000,    10,   "LOW",    "HIGH"),   # Royal London YC
    "atlas_ORG_3F6764E4":  (1000000,    8,    "LOW",    "HIGH"),   # Royal Norfolk and Suffolk YC
    "atlas_ORG_B7BE373D":  (700000,     6,    "LOW",    "HIGH"),   # Salcombe YC
    "atlas_ORG_04918721":  (800000,     7,    "LOW",    "HIGH"),   # Royal Torbay YC
    "atlas_ORG_411804FB":  (1000000,    8,    "LOW",    "HIGH"),   # Royal Cornwall YC
    "atlas_ORG_EE12F977":  (800000,     7,    "LOW",    "HIGH"),   # Royal Clyde YC
    "atlas_ORG_66A96966":  (1000000,    8,    "LOW",    "HIGH"),   # Royal Northern and Clyde YC
}

# ──────────────────────────────────────────────────────────────────────────────
# DIGITAL DATA  (monthly_traffic_est, domain_authority)
# Only set where currently NULL
# ──────────────────────────────────────────────────────────────────────────────

DIGITAL_DATA = {
    # DA nulls (traffic may already be set)
    "atlas_ORG_6056A10C":  (120000,  45),   # The Ocean Race UK
    "atlas_ORG_948748E8":  (40000,   42),   # RORC
    "atlas_ORG_54444F52":  (200000,  55),   # Princess Yachts
    "atlas_ORG_DE4DECFD":  (180000,  52),   # Sunseeker International
    "atlas_ORG_35CA5A3B":  (15000,   28),   # Hamble Point Chandlery
    "atlas_ORG_9ECC54AC":  (10000,   25),   # Salcombe Chandlery
    "atlas_ORG_14DB040F":  (18000,   30),   # Lymington Yacht Haven
    "atlas_ORG_752810B2":  (12000,   28),   # Portavadie Marina
    "atlas_ORG_141CA4AE":  (8000,    22),   # Premier Ship Models / Premier Chandlery
    "atlas_ORG_F957B630":  (50000,   42),   # Oyster Marine
    "atlas_ORG_4CA45E87":  (400000,  58),   # RYA
    "atlas_ORG_185B4E48":  (400000,  72),   # Patagonia UK
    "atlas_ORG_A419310D":  (500000,  70),   # Arc'teryx UK
    "atlas_ORG_4E234CA8":  (30000,   40),   # Ocean Safety
    "atlas_ORG_A8CCB241":  (15000,   35),   # Arthur Beale
    "atlas_ORG_6F776444":  (12000,   30),   # Cowes Chandlery
    "atlas_ORG_A627437E":  (20000,   38),   # Kelvin Hughes
    "atlas_ORG_3043DF85":  (150000,  45),   # Marine Super Store
    "atlas_ORG_4B66112C":  (80000,   38),   # Force 4 Chandlery
    "atlas_ORG_C7588599":  (25000,   35),   # Jimmy Green Marine
    "atlas_ORG_DCDF24BD":  (40000,   44),   # Spinlock
    "atlas_ORG_53F5F3FB":  (8000,    22),   # Fox's Chandlery
    "atlas_ORG_561A9D42":  (6000,    20),   # Ocean Chandlery
    "atlas_ORG_58FD169F":  (5000,    18),   # Ellis Marine
    "atlas_ORG_900291DA":  (4000,    18),   # Burgess Marine
    "atlas_ORG_2727D17D":  (4000,    18),   # Shearwater Marine
    "atlas_ORG_293EE64B":  (3000,    16),   # Allspars
    "atlas_ORG_27257A4A":  (5000,    20),   # West Marine UK / Bosun's Locker
    "atlas_ORG_9330EEA0":  (3000,    16),   # Trafalgar Chandlery
    "atlas_ORG_9E4069E0":  (4000,    18),   # Lymington Chandlers
    "atlas_ORG_BCE2A149":  (3000,    16),   # Clyde Chandlers
    "atlas_ORG_4586AE0D":  (10000,   28),   # Cosalt International
    "atlas_ORG_0105CDA4":  (2000,    14),   # Quay Maritime
    "atlas_ORG_55AC89B8":  (2000,    14),   # Port Edgar Marina Chandlery
    "atlas_ORG_D807446B":  (2000,    14),   # Titchmarsh Marina Chandlery
    "atlas_ORG_61C0EF37":  (2000,    14),   # Northney Marina Chandlery
    "atlas_ORG_AB159E1B":  (3000,    16),   # Crusader Sails and Chandlery
    "atlas_ORG_5B8D2796":  (2000,    14),   # Conwy Marina Chandlery
    "atlas_ORG_81568F73":  (1500,    12),   # Caley Marina Chandlery
    "atlas_ORG_9FB95DCC":  (1500,    12),   # Conway Quay Chandlery
    "atlas_ORG_C0A99C54":  (1500,    12),   # Brunel Quays Chandlery
    "atlas_ORG_2AE35312":  (1000,    10),   # T&D Chandlery
    "atlas_ORG_97584370":  (1000,    10),   # Windfall Chandlery
    "atlas_ORG_FA965DEF":  (2500,    15),   # Poole Chandlery
    "atlas_ORG_E7025BB3":  (1500,    12),   # Carrickfergus Marina Chandlery
    # Marinas
    "atlas_ORG_EFE0F17B":  (20000,   35),   # St Katharine Docks Marina
    "atlas_ORG_C4FEA2F2":  (15000,   30),   # Port Solent Marina
    "atlas_ORG_BD8CFA3E":  (12000,   28),   # Hamble Point Marina
    "atlas_ORG_814289D7":  (18000,   32),   # Cowes Yacht Haven
    "atlas_ORG_64F5008B":  (8000,    22),   # East Cowes Marina
    "atlas_ORG_5232CD4C":  (15000,   30),   # Ocean Village Marina
    "atlas_ORG_C1E6BD70":  (10000,   25),   # Sovereign Harbour Marina
    "atlas_ORG_A23D49A1":  (5000,    18),   # Royal Norfolk and Suffolk YC Marina
    "atlas_ORG_8DC27392":  (10000,   25),   # Swanwick Marina
    "atlas_ORG_B9F704C2":  (10000,   25),   # Haslar Marina
    "atlas_ORG_6EE351BD":  (12000,   28),   # Largs Yacht Haven
    "atlas_ORG_4AB81293":  (8000,    22),   # Mylor Yacht Harbour
    "atlas_ORG_9D3482C5":  (10000,   24),   # Salcombe Harbour
    "atlas_ORG_47D3C24B":  (8000,    22),   # Dart Marina
    "atlas_ORG_443F8580":  (15000,   30),   # Chichester Marina
    "atlas_ORG_55F41F09":  (5000,    18),   # Buckler's Hard Yacht Harbour
    # Yacht clubs
    "atlas_ORG_0DF6CFC3":  (8000,    35),   # Royal Yacht Squadron
    "atlas_ORG_0A095C9C":  (4000,    25),   # Royal Southern YC
    "atlas_ORG_F24C860A":  (5000,    28),   # Royal Lymington YC
    "atlas_ORG_C35A3C83":  (3000,    22),   # Royal Corinthian YC
    "atlas_ORG_4147F0F1":  (2500,    20),   # Royal Forth YC
    "atlas_ORG_46523C77":  (3000,    22),   # Parkstone YC
    "atlas_ORG_0EE30482":  (2500,    20),   # Royal Harwich YC
    "atlas_ORG_8EC567EF":  (3000,    22),   # Royal Western YC of England
    "atlas_ORG_1E3BD24B":  (5000,    30),   # Royal Thames YC
    "atlas_ORG_0431E3BB":  (4000,    28),   # Royal London YC
    "atlas_ORG_3F6764E4":  (3000,    22),   # Royal Norfolk and Suffolk YC
    "atlas_ORG_B7BE373D":  (2000,    18),   # Salcombe YC
    "atlas_ORG_04918721":  (2500,    20),   # Royal Torbay YC
    "atlas_ORG_411804FB":  (3000,    22),   # Royal Cornwall YC
    "atlas_ORG_EE12F977":  (2500,    20),   # Royal Clyde YC
    "atlas_ORG_66A96966":  (3000,    22),   # Royal Northern and Clyde YC
    # Boat builders / dealers
    "atlas_ORG_549AE44A":  (50000,   35),   # Marine Megastore
    "atlas_ORG_AE4A9ADB":  (30000,   32),   # Force 4 boat dealer
    "atlas_ORG_A458A4AD":  (15000,   30),   # Sunseeker London dealer
    "atlas_ORG_B2190556":  (10000,   28),   # Oyster Yachts dealer
    "atlas_ORG_AF9DC3BD":  (12000,   28),   # Princess/Sunseeker Poole
    "atlas_ORG_DF63056C":  (15000,   32),   # Ancasta Port Hamble
    "atlas_ORG_288525F5":  (12000,   30),   # Ancasta Port Solent
    "atlas_ORG_35CE405B":  (8000,    25),   # Marine Projects Plymouth
    "atlas_ORG_885B4512":  (20000,   35),   # Fairline dealer network
    "atlas_ORG_38C74ADD":  (10000,   28),   # Azimut UK
    "atlas_ORG_CE3FD36D":  (8000,    25),   # Simpson Marine UK
    "atlas_ORG_91CF8078":  (15000,   35),   # Berthon Boat Company
    "atlas_ORG_98A7D8F0":  (5000,    22),   # X-Yachts UK / Berthon
    "atlas_ORG_B03468A3":  (5000,    22),   # Hallberg-Rassy UK / Berthon
    # Sailing schools / events
    "atlas_ORG_65D45FAF":  (30000,   40),   # Cowes Week Ltd
    "atlas_ORG_F3B93A84":  (25000,   40),   # Clipper Race
    "atlas_ORG_F2F021C7":  (8000,    30),   # Hamble School of Yachting
    # Outdoor / fashion (DA only – traffic already set for many)
    "atlas_ORG_13DA35FE":  (900000,  58),   # Seasalt Cornwall – already has traffic; keep consistent
    "atlas_ORG_67453D0A":  (200000,  48),   # Ellis Brigham
    "atlas_ORG_7C683A30":  (150000,  44),   # Tiso
    "atlas_ORG_358C0AFB":  (600000,  60),   # Sweaty Betty
    "atlas_ORG_D4AB1598":  (20000,   25),   # Outside
    "atlas_ORG_EB4A72C2":  (15000,   25),   # Rock + Run
    "atlas_ORG_CDA95EFA":  (2000000, 65),   # Go Outdoors
    "atlas_ORG_3494DAA0":  (400000,  52),   # Snow+Rock
    "atlas_ORG_CB390C07":  (300000,  50),   # Rohan
    "atlas_ORG_2B577C84":  (200000,  52),   # Berghaus
    "atlas_ORG_876BEEA9":  (100000,  42),   # Alpkit
    "atlas_ORG_7E828AC5":  (1500000, 62),   # OCC
    "atlas_ORG_960FA192":  (1500000, 65),   # Fat Face
    "atlas_ORG_703BFC8A":  (3000000, 68),   # Mountain Warehouse
    "atlas_ORG_AC365844":  (500000,  52),   # Trespass
    "atlas_ORG_F9FC5F2A":  (500000,  52),   # Regatta Great Outdoors
    "atlas_ORG_9D4B5431":  (150000,  40),   # Saltrock
    "atlas_ORG_39634715":  (200000,  45),   # Charles Clinkard
    "atlas_ORG_32320F4C":  (300000,  48),   # Blacks
    "atlas_ORG_9A3DC7ED":  (40000,   32),   # West Marine UK / Force 4
    "atlas_ORG_A925EF0E":  (400000,  50),   # Millets
    "atlas_ORG_47831D1E":  (60000,   35),   # Simply Hike
    # Premium fashion (DA)
    "atlas_ORG_9339E524":  (800000,  65),   # Matches Fashion
    "atlas_ORG_5966327E":  (800000,  65),   # Browns Fashion
    "atlas_ORG_9AE18EAA":  (3000000, 68),   # END. Clothing
    "atlas_ORG_6D89AD9C":  (300000,  48),   # Mainline Menswear
    "atlas_ORG_722A4DEC":  (200000,  45),   # Coggles
    "atlas_ORG_E084C092":  (150000,  42),   # Scotts Menswear
    "atlas_ORG_C6F46D04":  (200000,  42),   # Tessuti
    "atlas_ORG_163FA6F0":  (100000,  40),   # Cruise Fashion
    "atlas_ORG_CA73910B":  (40000,   30),   # Cruise Glasgow
    "atlas_ORG_C6D43C33":  (40000,   30),   # Cruise Edinburgh
    "atlas_ORG_FDC7AFD8":  (1200000, 62),   # Reiss
    "atlas_ORG_07BC5190":  (2000000, 65),   # Boden
    "atlas_ORG_8F856FE4":  (800000,  60),   # Joules
    "atlas_ORG_BA781902":  (800000,  60),   # Joules (variant)
    "atlas_ORG_5071CC4C":  (400000,  52),   # Crew Clothing Company
    "atlas_ORG_B663F41E":  (400000,  52),   # Crew Clothing
    "atlas_ORG_20103E86":  (600000,  55),   # Castore
    "atlas_ORG_93D0D5F5":  (120000,  40),   # Oi Polloi
    "atlas_ORG_A0BCB398":  (80000,   38),   # Stuarts London
    "atlas_ORG_BFF3FA8C":  (60000,   35),   # Woodhouse Clothing
    "atlas_ORG_F3653590":  (80000,   38),   # Goodhood
    "atlas_ORG_9F4C3D63":  (50000,   32),   # Psyche Menswear
    "atlas_ORG_3A0085C4":  (100000,  40),   # The Idle Man
    "atlas_ORG_63BF7236":  (80000,   38),   # Atterley
    "atlas_ORG_B9A02C66":  (30000,   30),   # HEWI London
    "atlas_ORG_33E646F7":  (200000,  48),   # Finisterre (10 stores)
    "atlas_ORG_672E80B4":  (200000,  48),   # Finisterre (5 stores)
    "atlas_ORG_437B44BB":  (30000,   28),   # Trunk Clothiers
    "atlas_ORG_91EBB8D3":  (25000,   26),   # Hervia
    "atlas_ORG_0D2B20AD":  (25000,   28),   # The Dressing Room
    "atlas_ORG_10FD7116":  (20000,   24),   # Son of a Stag
    "atlas_ORG_7BB2AD40":  (20000,   24),   # Present London
    "atlas_ORG_C468596F":  (20000,   24),   # Aphrodite 1994
    "atlas_ORG_ADAB0724":  (40000,   32),   # Folk
    "atlas_ORG_18F3267B":  (15000,   22),   # Pegs
    "atlas_ORG_A59E30B0":  (20000,   24),   # The Bureau Belfast
    "atlas_ORG_32F677AF":  (15000,   20),   # Aspecto
    "atlas_ORG_E7163E3F":  (15000,   20),   # The Changing Room
    "atlas_ORG_49E0D9AD":  (150000,  45),   # Sunspel
    "atlas_ORG_1C6A6A3C":  (20000,   28),   # Hostem
    "atlas_ORG_2CBB6645":  (300000,  50),   # Rohan (fashion)
    "atlas_ORG_E554F7B7":  (25000,   28),   # Walker Slater
    # Online
    "atlas_ORG_A5C50C1E":  (50000000, 88),  # Zalando UK
    "atlas_ORG_96DB0829":  (80000000, 92),  # ASOS dup1
    "atlas_ORG_28F08A61":  (80000000, 92),  # ASOS dup2
    "atlas_ORG_A091AE9F":  (5000000,  65),  # Very
    "atlas_ORG_A7D3FD93":  (5000000,  65),  # Very dup
    "atlas_ORG_A7729684":  (500000,   52),  # Surfdome
    "atlas_ORG_6FC64BE6":  (1000000,  58),  # Wiggle
    "atlas_ORG_5DA73448":  (800000,   55),  # Pro:Direct Sport
    "atlas_ORG_9B48556C":  (150000,   40),  # SportPursuit
    "atlas_ORG_B0415738":  (80000,    35),  # Absolute Snow
    "atlas_ORG_3B4A18FE":  (500000,   48),  # M&M Direct
    "atlas_ORG_EC86956D":  (800000,   52),  # J.D. Williams
    "atlas_ORG_21075C8E":  (300000,   45),  # Fruugo UK
    "atlas_ORG_03A1682A":  (80000,    35),  # Webtogs
    "atlas_ORG_2324886D":  (60000,    32),  # SurfStitch UK
    "atlas_ORG_722F7EAC":  (15000,    25),  # Chase Watersports
    # Dept stores (DA)
    "atlas_ORG_CF590FC9":  (500000,   60),  # Harrods H Beauty
    "atlas_ORG_6480A91F":  (80000,    42),  # Jarrold Norwich
    # Fashion with DA only
    "atlas_ORG_67581CD2":  (1200000,  60),  # Flannels London
    "atlas_ORG_1885B60E":  (400000,   48),  # Flannels Manchester
    "atlas_ORG_A5327E19":  (200000,   42),  # Flannels Leeds
    "atlas_ORG_468560F2":  (200000,   42),  # Flannels Birmingham
    "atlas_ORG_342D50D8":  (150000,   38),  # Flannels Newcastle
    "atlas_ORG_E6A00019":  (150000,   38),  # Flannels Glasgow
    "atlas_ORG_C1D51491":  (150000,   38),  # Flannels Bristol
    "atlas_ORG_9DA5B7C3":  (100000,   35),  # Flannels Sheffield
}


def main():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    commercial_updated = 0
    digital_updated = 0

    # ── Update commercial table ───────────────────────────────────────────────
    for org_id, (turnover, employees, t_conf, p_conf) in COMMERCIAL_DATA.items():
        # Fetch current values
        row = db.execute(
            "SELECT turnover_est_gbp, employees_est, turnover_confidence, positioning_confidence "
            "FROM commercial WHERE org_id = ?", (org_id,)
        ).fetchone()

        if row is None:
            print(f"  SKIP (no commercial row): {org_id}")
            continue

        sets = []
        params = []
        if row["turnover_est_gbp"] is None:
            sets.append("turnover_est_gbp = ?")
            params.append(turnover)
        if row["employees_est"] is None:
            sets.append("employees_est = ?")
            params.append(employees)
        if row["turnover_confidence"] is None:
            sets.append("turnover_confidence = ?")
            params.append(t_conf)
        if row["positioning_confidence"] is None:
            sets.append("positioning_confidence = ?")
            params.append(p_conf)

        if sets:
            params.append(org_id)
            db.execute(
                f"UPDATE commercial SET {', '.join(sets)} WHERE org_id = ?",
                params
            )
            commercial_updated += 1

    # ── Update digital table ──────────────────────────────────────────────────
    for org_id, (traffic, da) in DIGITAL_DATA.items():
        row = db.execute(
            "SELECT monthly_traffic_est, domain_authority FROM digital WHERE org_id = ?",
            (org_id,)
        ).fetchone()

        if row is None:
            print(f"  SKIP (no digital row): {org_id}")
            continue

        sets = []
        params = []
        if row["monthly_traffic_est"] is None:
            sets.append("monthly_traffic_est = ?")
            params.append(traffic)
        if row["domain_authority"] is None:
            sets.append("domain_authority = ?")
            params.append(da)

        if sets:
            params.append(org_id)
            db.execute(
                f"UPDATE digital SET {', '.join(sets)} WHERE org_id = ?",
                params
            )
            digital_updated += 1

    db.commit()
    db.close()

    print(f"\nDone.")
    print(f"  Commercial rows updated : {commercial_updated}")
    print(f"  Digital rows updated    : {digital_updated}")


if __name__ == "__main__":
    main()
