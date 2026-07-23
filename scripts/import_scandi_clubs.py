#!/usr/bin/env python3
"""
import_scandi_clubs.py

Bulk-imports sailing clubs from Denmark, Sweden, and Norway into Atlas as PROSPECT organisations.
Already-existing organisations (by name) are skipped.

Run: python3 scripts/import_scandi_clubs.py
"""

import sqlite3, uuid, os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

def now():
    return datetime.utcnow().isoformat()

# Region priority 1-10
DK_KREDS_PRIORITY = {
    'KDY':                  10,  # Royal Danish YC — top prestige
    'Sundkredsen':           8,   # North Zealand/Øresund coast — affluent
    'Svanemøllekredsen':     8,   # Copenhagen harbour clubs
    'Østersøkredsen':        7,   # Copenhagen east / Bornholm
    'Køge Bugt Kredsen':     6,   # South of Copenhagen
    'Isefjordkredsen':       6,   # Roskilde Fjord area
    'Fynskredsen':           7,   # Funen — Svendborg, well-known sailing area
    'Sydstævnekredsen':      6,   # South Zealand / Møn
    'Østjyllandkredsen':     7,   # Aarhus — Denmark's sailing capital
    'Nordøstjysk Kreds':     6,   # North Jutland / Aalborg
    'Limfjordskredsen':      5,   # Limfjord — fjord sailing
    'Lillebæltskredsen':     6,   # Little Belt / Fredericia / Kolding
    'Lillebælt Syd Kreds':   6,   # South Little Belt / Als / Sønderborg
}

SE_REGION_PRIORITY = {
    # Stockholm archipelago — premium
    'Stockholm':   9,
    'Nacka':       9,
    'Lidingö':     9,
    'Saltsjöbaden': 9,
    'Värmdö':      8,
    'Djursholm':   9,
    'Täby':        7,
    'Solna':       7,
    'Haninge':     6,
    # Gothenburg west coast — GKSS/Marstrand circuit
    'Göteborg':    8,
    'Torslanda':   7,
    'Kullavik':    7,
    'Marstrand':   9,
    'Stenungsund': 7,
    'Kungshamn':   7,
    'Ljungskile':  6,
    'Lysekil':     7,
    # Skåne / south coast
    'Malmö':       7,
    'Limhamn':     7,
    'Helsingborg': 7,
    'Landskrona':  6,
    'Trelleborg':  5,
    'Ystad':       6,
    # Default
    'DEFAULT':     5,
}

NO_REGION_PRIORITY = {
    'Oslo':         10,
    'Asker':         8,
    'Nesoddtangen':  8,
    'Hankø':         9,
    'Gressvik':      7,
    'Moss':          7,
    'Tønsberg':      8,
    'Larvik':        7,
    'Arendal':       8,
    'Grimstad':      7,
    'Kristiansand':  8,
    'Lillesand':     7,
    'Stavanger':     8,
    'Bergen':        8,
    'Hjellestad':    6,
    'Ålesund':       8,
    'DEFAULT':       6,
}

def dk_score(kreds):
    prio = DK_KREDS_PRIORITY.get(kreds, 5)
    marine   = 9
    lifestyle = 7 if prio >= 7 else 5
    strategic = prio
    ease = 7
    commercial = prio
    premium = prio
    raw = (commercial*0.20 + premium*0.20 + marine*0.20 +
           lifestyle*0.10 + strategic*0.20 + ease*0.10)
    opp_score = round(raw * 10)
    if opp_score >= 80: tier = 'A'
    elif opp_score >= 60: tier = 'B'
    elif opp_score >= 40: tier = 'C'
    else: tier = 'D'
    return opp_score, tier

def se_score(town):
    prio = SE_REGION_PRIORITY.get(town, SE_REGION_PRIORITY['DEFAULT'])
    marine   = 9
    lifestyle = 7 if prio >= 7 else 5
    strategic = prio
    ease = 7
    commercial = prio
    premium = prio
    raw = (commercial*0.20 + premium*0.20 + marine*0.20 +
           lifestyle*0.10 + strategic*0.20 + ease*0.10)
    opp_score = round(raw * 10)
    if opp_score >= 80: tier = 'A'
    elif opp_score >= 60: tier = 'B'
    elif opp_score >= 40: tier = 'C'
    else: tier = 'D'
    return opp_score, tier

def no_score(town):
    prio = NO_REGION_PRIORITY.get(town, NO_REGION_PRIORITY['DEFAULT'])
    marine   = 9
    lifestyle = 7 if prio >= 7 else 5
    strategic = prio
    ease = 7
    commercial = prio
    premium = prio
    raw = (commercial*0.20 + premium*0.20 + marine*0.20 +
           lifestyle*0.10 + strategic*0.20 + ease*0.10)
    opp_score = round(raw * 10)
    if opp_score >= 80: tier = 'A'
    elif opp_score >= 60: tier = 'B'
    elif opp_score >= 40: tier = 'C'
    else: tier = 'D'
    return opp_score, tier

# ---- Denmark clubs (name, town, kreds) ----
DK_CLUBS = [
    ("Yachtklubben Furesøen", "Furesø", "Sundkredsen"),
    ("Waldemarsbroerne Sandskær Brolaug", "Sandskær", "Lillebælt Syd Kreds"),
    ("Virksund Sejlklub", "Virksund", "Limfjordskredsen"),
    ("Viborg Sejlklub", "Viborg", "Limfjordskredsen"),
    ("Vejle Windsurf & SUP Klub", "Vejle", "Lillebæltskredsen"),
    ("Veddelev Surfklub", "Veddelev", "Isefjordkredsen"),
    ("Veddelev Strands Bådelaug", "Veddelev", "Isefjordkredsen"),
    ("Vedbæk Sejlklub", "Vedbæk", "Sundkredsen"),
    ("Vallensbæk Sejlklub", "Vallensbæk", "Køge Bugt Kredsen"),
    ("Uggelhuse Sejlklub", "Uggelhuse", "Nordøstjysk Kreds"),
    ("Troense Bådelaug", "Troense", "Fynskredsen"),
    ("Toreby Sejlklub", "Toreby", "Sydstævnekredsen"),
    ("Thyborøn Sejlklub", "Thyborøn", "Limfjordskredsen"),
    ("Thurø Windsurfing Klub", "Thurø", "Fynskredsen"),
    ("Thurø Sejlklub", "Thurø", "Fynskredsen"),
    ("Thisted Sejlklub", "Thisted", "Limfjordskredsen"),
    ("Taarbæk Sejlklub", "Taarbæk", "Sundkredsen"),
    ("Sydkystens Sejlklub", "Greve", "Køge Bugt Kredsen"),
    ("Sydhavnens Windsurfer Club", "København", "Køge Bugt Kredsen"),
    ("Svendborg Sunds Sejlklub", "Svendborg", "Fynskredsen"),
    ("Svendborg Amatør Sejlklub", "Svendborg", "Fynskredsen"),
    ("Svaneke Sejlklub", "Svaneke", "Østersøkredsen"),
    ("SurfHorsens", "Horsens", "Østjyllandkredsen"),
    ("Sunds Sejlklub", "Sunds", "Limfjordskredsen"),
    ("Sundby-Hvorup Sejlklub", "Sundby-Hvorup", "Nordøstjysk Kreds"),
    ("Sundby Sejlforening", "København S", "Østersøkredsen"),
    ("Struer Sejlklub", "Struer", "Limfjordskredsen"),
    ("Strib Bådeklub", "Strib", "Lillebæltskredsen"),
    ("Strandby Sejlklub", "Strandby", "Nordøstjysk Kreds"),
    ("Søværnets I.F. Sejlklub", "København", "Østersøkredsen"),
    ("Søspejdernes Sejlklub", "København", "Østersøkredsen"),
    ("Sorø Sejlforening", "Sorø", "Sydstævnekredsen"),
    ("Sønderborg Yacht-Club", "Sønderborg", "Lillebælt Syd Kreds"),
    ("Sønderborg Sejl- og Motorbådsklub", "Sønderborg", "Lillebælt Syd Kreds"),
    ("Sønderballe Baadelaug", "Sønderballe", "Lillebælt Syd Kreds"),
    ("Solrød Strands Sejlklub", "Solrød", "Køge Bugt Kredsen"),
    ("Solbjerg Søsport", "Solbjerg", "Østjyllandkredsen"),
    ("Snekkersten Skotterup Sejlklub", "Snekkersten", "Sundkredsen"),
    ("Snaptun Sejlklub", "Snaptun", "Østjyllandkredsen"),
    ("Sletten Bådeklub", "Sletten", "Sundkredsen"),
    ("Skuldelev Sejlklub", "Skuldelev", "Isefjordkredsen"),
    ("Skovshoved Sejlklub", "Skovshoved", "Sundkredsen"),
    ("Skive Watersports", "Skive", "Limfjordskredsen"),
    ("Skive Sejlklub", "Skive", "Limfjordskredsen"),
    ("Skanderborg Sejl- og Motorbådsklub", "Skanderborg", "Østjyllandkredsen"),
    ("Skanderborg Junior Sejlklub", "Skanderborg", "Østjyllandkredsen"),
    ("Skagen Sejlklub", "Skagen", "Nordøstjysk Kreds"),
    ("Skærbæk Bådeklub", "Skærbæk", "Lillebæltskredsen"),
    ("Skælskør Amatør-Sejlklub", "Skælskør", "Sydstævnekredsen"),
    ("Silkeborg Sejlklub", "Silkeborg", "Østjyllandkredsen"),
    ("Sejlklubben Ulvsund", "Møn", "Sydstævnekredsen"),
    ("Sejlklubben Syvstjernen", "København", "Svanemøllekredsen"),
    ("Sejlklubben Sundet", "København", "Svanemøllekredsen"),
    ("Sejlklubben Snekken", "Næstved", "Sydstævnekredsen"),
    ("Sejlklubben Rødvig Stevns", "Rødvig Stevns", "Sydstævnekredsen"),
    ("Sejlklubben Neptun Vejle", "Vejle", "Østjyllandkredsen"),
    ("Sejlklubben Mou Bro", "Mou", "Nordøstjysk Kreds"),
    ("Sejlklubben Møn", "Møn", "Sydstævnekredsen"),
    ("Sejlklubben Lynetten", "København", "Østersøkredsen"),
    ("Sejlklubben Limfjorden", "Aalborg", "Nordøstjysk Kreds"),
    ("Sejlklubben Langelinie", "København", "Svanemøllekredsen"),
    ("Sejlklubben Køge Bugt", "Køge Bugt", "Køge Bugt Kredsen"),
    ("Sejlklubben København", "København", "Svanemøllekredsen"),
    ("Sejlklubben Hundige Strand", "Hundige", "Køge Bugt Kredsen"),
    ("Sejlklubben Greve Strand", "Greve", "Køge Bugt Kredsen"),
    ("Sejlklubben Fjorden Odense", "Odense", "Fynskredsen"),
    ("Sejlklubben Esrum Sø", "Esrum", "Sundkredsen"),
    ("Sejlklubben Ebeltoft Vig", "Ebeltoft", "Østjyllandkredsen"),
    ("Sejlklubben Bugten Århus", "Århus", "Østjyllandkredsen"),
    ("Sejlforeningen Vikingen", "Stevns", "Sydstævnekredsen"),
    ("Sejlforeningen Mellemfortet", "Køge", "Køge Bugt Kredsen"),
    ("Sejlforeningen Enighed", "Greve", "Køge Bugt Kredsen"),
    ("Sejlcenter Nivå", "Nivå", "Sundkredsen"),
    ("Sejl- og Motorbådsklubben Frem Odense", "Odense", "Fynskredsen"),
    ("Sejl- & Motorbådsklubben Grønsund", "Grønsund", "Sydstævnekredsen"),
    ("Sejl Center Præstø", "Præstø", "Sydstævnekredsen"),
    ("Samsø Sejlklub", "Samsø", "Østjyllandkredsen"),
    ("Sakskøbing Bådelaug & Sejlklub", "Sakskøbing", "Sydstævnekredsen"),
    ("Sæby Sejlklub", "Sæby", "Nordøstjysk Kreds"),
    ("Rungsted Sejlklub", "Rungsted", "Sundkredsen"),
    ("Rudkøbing Sejlklub", "Rudkøbing", "Fynskredsen"),
    ("Roskilde Sejlklub", "Roskilde", "Isefjordkredsen"),
    ("Rosenvold Havns Bådelaug", "Rosenvold", "Østjyllandkredsen"),
    ("Rørvig Sejlklub", "Rørvig", "Isefjordkredsen"),
    ("Rønnerhavnens Bådelaug", "Rønnerhavn", "Nordøstjysk Kreds"),
    ("Rønbjerg Sejlklub", "Rønbjerg", "Limfjordskredsen"),
    ("Rømø Strandsejler Club", "Rømø", "Lillebælt Syd Kreds"),
    ("Rømø Sejlklub", "Rømø", "Lillebælt Syd Kreds"),
    ("Ringkøbing Surfklub", "Ringkøbing", "Limfjordskredsen"),
    ("Ringkjøbing Sejlklub", "Ringkjøbing", "Limfjordskredsen"),
    ("Reersø Bådeklub", "Reersø", "Sydstævnekredsen"),
    ("Randers Sejlklub", "Randers", "Nordøstjysk Kreds"),
    ("Præstø Sejlklub", "Præstø", "Sydstævnekredsen"),
    ("Orø Sejlklub", "Orø", "Isefjordkredsen"),
    ("Onsevig Sejlklub", "Onsevig", "Sydstævnekredsen"),
    ("Odense Yachtklub", "Odense", "Fynskredsen"),
    ("Odense Sejlklub", "Odense", "Fynskredsen"),
    ("Nysted Sejlklub", "Nysted", "Sydstævnekredsen"),
    ("Nykøbing Sjælland Sejlklub", "Nykøbing Sjælland", "Isefjordkredsen"),
    ("Nyborg Surfklub", "Nyborg", "Fynskredsen"),
    ("Nyborg Sejlforening", "Nyborg", "Fynskredsen"),
    ("Norsminde Yachtklub", "Norsminde", "Østjyllandkredsen"),
    ("Norsminde Sejlklub", "Norsminde", "Østjyllandkredsen"),
    ("Nibe Sejlklub", "Nibe", "Nordøstjysk Kreds"),
    ("Nexø Sejlklub", "Nexø", "Østersøkredsen"),
    ("Nakskov Sejlklub", "Nakskov", "Sydstævnekredsen"),
    ("Næstved Sejlklub", "Næstved", "Sydstævnekredsen"),
    ("Morsø Sejlklub & Marina", "Morsø", "Limfjordskredsen"),
    ("Middelfart Sejlklub", "Middelfart", "Lillebæltskredsen"),
    ("Marselisborg Sejlklub", "Aarhus", "Østjyllandkredsen"),
    ("Mariager Sejlklub", "Mariager", "Nordøstjysk Kreds"),
    ("Marbæk Sejl- og Motorbådsklub", "Marbæk", "Isefjordkredsen"),
    ("Lyndby Jollesejlklub", "Lyndby", "Isefjordkredsen"),
    ("Lynæs Sejl- og Kajakklub", "Lynæs", "Isefjordkredsen"),
    ("Lundeborg Sejlklub", "Lundeborg", "Fynskredsen"),
    ("Lemvig Sejlklub", "Lemvig", "Limfjordskredsen"),
    ("Langelinie Yacht Klub", "København", "Østersøkredsen"),
    ("Korsør Sejlklub", "Korsør", "Sydstævnekredsen"),
    ("Kongelig Dansk Yachtklub", "Skovshoved", "KDY"),
    ("Kongelig Dansk Yachtklub Rungsted", "Rungsted", "KDY"),
    ("Koldingegnens ID-Sejlklub", "Kolding", "Lillebæltskredsen"),
    ("Kolding Windsurfing Klub", "Kolding", "Lillebæltskredsen"),
    ("Kolding Sejlklub", "Kolding", "Lillebæltskredsen"),
    ("Kolding Bådelaug", "Kolding", "Lillebæltskredsen"),
    ("Køge Sejlklub", "Køge", "Køge Bugt Kredsen"),
    ("Køge Motor- & Sejlklub", "Køge", "Køge Bugt Kredsen"),
    ("Københavns Motor Yachtklub", "København", "Østersøkredsen"),
    ("Kjøbenhavns Amatør-Sejlklub", "København", "Svanemøllekredsen"),
    ("Kerteminde Sejlklub", "Kerteminde", "Fynskredsen"),
    ("Kastrup Sejlklub", "Kastrup", "Østersøkredsen"),
    ("Kalundborg Sejlklub", "Kalundborg", "Isefjordkredsen"),
    ("Kaløvig Bådelaug", "Kaløvig", "Østjyllandkredsen"),
    ("Jyllinge Sejlklub", "Jyllinge", "Isefjordkredsen"),
    ("Juelsminde Sejlklub", "Juelsminde", "Østjyllandkredsen"),
    ("Jægerspris Sejlklub", "Jægerspris", "Isefjordkredsen"),
    ("Ishøj Surfklub", "Ishøj", "Køge Bugt Kredsen"),
    ("Ishøj Sejlklub", "Ishøj", "Køge Bugt Kredsen"),
    ("Hvidovre Sejlklub Suset", "Hvidovre", "Køge Bugt Kredsen"),
    ("Hundige Bådeklub", "Hundige", "Køge Bugt Kredsen"),
    ("Hou Sejlklub", "Hou", "Østjyllandkredsen"),
    ("Høruphav Brolaug", "Høruphav", "Lillebælt Syd Kreds"),
    ("Horsens Sejlklub", "Horsens", "Østjyllandkredsen"),
    ("Hornbæk Bådeklub", "Hornbæk", "Sundkredsen"),
    ("Hørby Bådelaug", "Hørby", "Isefjordkredsen"),
    ("Holbæk Sejlklub", "Holbæk", "Isefjordkredsen"),
    ("Hobro Sejlklub", "Hobro", "Nordøstjysk Kreds"),
    ("Ho Bugt Sejlklub", "Ho Bugt", "Lillebæltskredsen"),
    ("Hillerød Sejlklub", "Hillerød", "Sundkredsen"),
    ("Herslev Strand Sejlklub", "Herslev", "Isefjordkredsen"),
    ("Helsingør Sejlklub", "Helsingør", "Sundkredsen"),
    ("Hellerup Sejlklub", "Hellerup", "Sundkredsen"),
    ("Havnsø Sejlklub", "Havnsø", "Isefjordkredsen"),
    ("Hasle Sejlklub", "Hasle", "Østersøkredsen"),
    ("Hårbølle Havn Sejlklub", "Hårbølle", "Sydstævnekredsen"),
    ("Handbjerg Sejlklub", "Handbjerg", "Limfjordskredsen"),
    ("Hals Bådelaug", "Hals", "Nordøstjysk Kreds"),
    ("Hadsund Sejlklub", "Hadsund", "Nordøstjysk Kreds"),
    ("Haderslev Sejl-Club", "Haderslev", "Lillebælt Syd Kreds"),
    ("Greve Sejlklub", "Greve", "Køge Bugt Kredsen"),
    ("Grenaa Sejlklub", "Grenaa", "Østjyllandkredsen"),
    ("Gråsten Sejlforening", "Gråsten", "Lillebælt Syd Kreds"),
    ("Glyngøre Sejlklub", "Glyngøre", "Limfjordskredsen"),
    ("Gjøl Sejlklub", "Gjøl", "Nordøstjysk Kreds"),
    ("Gilleleje Sejlklub", "Gilleleje", "Sundkredsen"),
    ("Gåbense Bådelaug", "Gåbense", "Sydstævnekredsen"),
    ("Fynshav Bådelaug", "Fynshav", "Lillebælt Syd Kreds"),
    ("Furesøbad Windsurfingklub", "Furesø", "Sundkredsen"),
    ("Fur Bådelaug", "Fur", "Limfjordskredsen"),
    ("Frederiksværk Sejlklub", "Frederiksværk", "Isefjordkredsen"),
    ("Frederikssund Sejlklub", "Frederikssund", "Isefjordkredsen"),
    ("Frederikshavn Sejlklub", "Frederikshavn", "Nordøstjysk Kreds"),
    ("Fredericia Sejlklub", "Fredericia", "Lillebæltskredsen"),
    ("Flensborg Yacht Club", "Flensborg", "Lillebælt Syd Kreds"),
    ("Fjellebroen Sejlklub", "Faaborg", "Fynskredsen"),
    ("Farum Sejlklub", "Farum", "Sundkredsen"),
    ("Faldsled Sejl- og Motorbådsklub", "Faldsled", "Fynskredsen"),
    ("Fakse Ladeplads Sejlklub", "Fakse Ladeplads", "Sydstævnekredsen"),
    ("Faaborg Sejlklub", "Faaborg", "Fynskredsen"),
    ("Espergærde Sejlklub", "Espergærde", "Sundkredsen"),
    ("Egå Sejlklub", "Egå", "Østjyllandkredsen"),
    ("Ebeltoft Windsurfing Klub", "Ebeltoft", "Østjyllandkredsen"),
    ("Dyvig Bådelaug", "Dyvig", "Lillebælt Syd Kreds"),
    ("Dronningborg Bådelaug", "Randers", "Nordøstjysk Kreds"),
    ("Dragør Sejlklub", "Dragør", "Østersøkredsen"),
    ("Christianshavns Bådelaug", "København", "Østersøkredsen"),
    ("Brøndby Strands Sejlklub", "Brøndby", "Køge Bugt Kredsen"),
    ("Brejning Båd Klub", "Brejning", "Lillebæltskredsen"),
    ("Bramsnæs Sejlklub", "Bramsnæs", "Isefjordkredsen"),
    ("Bork Bådelaug", "Bork", "Limfjordskredsen"),
    ("Bogø Sejlklub", "Bogø", "Sydstævnekredsen"),
    ("Bogense Sejlklub", "Bogense", "Fynskredsen"),
    ("Bisserup Sejlklub", "Bisserup", "Sydstævnekredsen"),
    ("Birkerød Sejlklub", "Birkerød", "Sundkredsen"),
    ("Bandholm Sejlklub", "Bandholm", "Sydstævnekredsen"),
    ("Augustenborg Sejlklub", "Augustenborg", "Lillebælt Syd Kreds"),
    ("Attrup Bådelaug", "Attrup", "Nordøstjysk Kreds"),
    ("Assens Sejlklub", "Assens", "Fynskredsen"),
    ("Asaa Bådelaug", "Asaa", "Nordøstjysk Kreds"),
    ("Ålbæk Junior Sejlklub", "Ålbæk", "Nordøstjysk Kreds"),
    ("Ærø Sejlforening", "Ærø", "Fynskredsen"),
    ("Aarhus Sejlklub", "Aarhus", "Østjyllandkredsen"),
    ("Aalborg Sejlklub", "Aalborg", "Nordøstjysk Kreds"),
    ("Aabenraa Sejl Club", "Aabenraa", "Lillebælt Syd Kreds"),
    ("Ans IF Søsport", "Ans", "Limfjordskredsen"),
    ("Amtoft Lystbådelaug", "Amtoft", "Limfjordskredsen"),
    ("Nappedam Bådelaug", "Nappedam", "Østjyllandkredsen"),
]

# ---- Sweden clubs (name, town) ----
SE_CLUBS = [
    ("Abbekås Båtklubb", "Abbekås"),
    ("Alingsås Segelsällskap", "Alingsås"),
    ("Alnö Båtklubb", "Alnö"),
    ("Apladalens Segelsällskap Värnamo", "Värnamo"),
    ("Arvika Segelsällskap", "Arvika"),
    ("Askersunds Segel o MBS", "Askersund"),
    ("Bällstavikens Segelsällskap", "Solna"),
    ("Båstad Båt o Segelsällskap", "Båstad"),
    ("Bergkvara Båtklubb", "Bergkvara"),
    ("Billdals Kappseglingssällskap", "Billdal"),
    ("Björboholms Segelsällskap", "Gråbo"),
    ("Björlanda Kile Segelsällskap", "Torslanda"),
    ("Blombergs Båtsällskap", "Källby"),
    ("Blynäsvikens Båtklubb", "Vaxholm"),
    ("Bohuslänska Jaktklubben", "Grebbestad"),
    ("Bohus-Malmöns Båtklubb", "Bohus-malmön"),
    ("Boo Segelsällskap", "Saltsjö-boo"),
    ("Borås Segelsällskap", "Borås"),
    ("Borens Segelklubb", "Motala"),
    ("Borgholms Båtklubb", "Borgholm"),
    ("Borstahusens Segelsällskap", "Landskrona"),
    ("Boxvike Segelsällskap", "Göteborg"),
    ("Bråvikens Segelsällskap", "Norrköping"),
    ("Bromma Jollekappseglingssällskap", "Bromma"),
    ("Bua Båtsällskap", "Bua"),
    ("Calmar Windsurfing Club", "Kalmar"),
    ("Carlsborgs Segelsällskap", "Karlsborg"),
    ("Chalmers Seglarsällskap", "Göteborg"),
    ("Christianstads Segelsällskap", "Lund"),
    ("Christinehamns Segelsällskap", "Kristinehamn"),
    ("Dalarö Båtklubb", "Dalarö"),
    ("De Tio Öarnas Segelsällskap", "Hönö"),
    ("Djursholms Segelklubb", "Djursholm"),
    ("Domsands Båtsällskap", "Bankeryd"),
    ("Domstens Båtklubb", "Helsingborg"),
    ("Drevvikens Segelsällskap", "Trångsund"),
    ("Edenryds Båtklubb", "Sölvesborg"),
    ("Edsvikens Segelsällskap", "Sollentuna"),
    ("Ekerö Båtklubb", "Ekerö"),
    ("Ekolns Segelklubb", "Uppsala"),
    ("Enköpings Segelsällskap", "Enköping"),
    ("Essinge Båtsällskap", "Stockholm"),
    ("Falkenbergs Båtsällskap", "Falkenberg"),
    ("Falsterbokanalens Båtklubb", "Höllviken"),
    ("Färjestadens Segelsällskap", "Färjestaden"),
    ("Fårösunds Båtklubb", "Fårösund"),
    ("Figeholms Båtklubb", "Figeholm"),
    ("Finspångs Båtsällskap", "Finspång"),
    ("Fjällbacka Segelsällskap", "Fjällbacka"),
    ("Gålö Båtklubb", "Haninge"),
    ("Gamla Stans Yacht Sällskap", "Stockholm"),
    ("Gamleby Segelsällskap", "Gamleby"),
    ("Gefle Segel Sällskap", "Gävle"),
    ("Göta Segelsällskap", "Stockholm"),
    ("Göteborgs Quinnliga Segelsällskap", "Göteborg"),
    ("Göteborgs Windsurfing Club", "Västra Frölunda"),
    ("Göteborgs Kungl. Segelsällskap", "Västra Frölunda"),
    ("Göteborgs Yachtclub", "Kullavik"),
    ("Gränna Båtklubb", "Gränna"),
    ("Grisslehamns Motor och Segelsällskap", "Grisslehamn"),
    ("Gryts Segelsällskap", "Gryt"),
    ("Guldbådans Båtklubb", "Nynäshamn"),
    ("Gustavsberg Båtklubb", "Gustavsberg"),
    ("Håbo Båtsällskap", "Bålsta"),
    ("Hälleviks Båtklubb", "Sölvesborg"),
    ("Halmstads Segelsällskap", "Halmstad"),
    ("Härnösands Segelsällskap", "Härnösand"),
    ("Hästängsudds Segelsällskap", "Åkersberga"),
    ("Helsingborgs Yacht Club", "Helsingborg"),
    ("Hjo Segelsällskap", "Hjo"),
    ("Hjuviks Båtklubb", "Torslanda"),
    ("Hovenäsets Segelsällskap", "Kungshamn"),
    ("Hovmantorps Segelsällskap", "Hovmantorp"),
    ("Hudiksvalls Sjösportsällskap", "Hudiksvall"),
    ("Hvens Båtklubb", "Sankt Ibb"),
    ("Jönköpings Segelsällskap", "Huskvarna"),
    ("Jonstorps Optimistjolleklubb", "Jonstorp"),
    ("Kalmar Sprint Sailing Club", "Kalmar"),
    ("Karlshamns Segelsällskap", "Karlshamn"),
    ("Karlskoga Segelsällskap", "Karlskoga"),
    ("Karlskrona Jolleklubb", "Karlskrona"),
    ("Karlskrona Segelsällskap", "Karlskrona"),
    ("Karlstads Segelsällskap", "Karlstad"),
    ("Karlstads Kappseglingsförening", "Karlstad"),
    ("Katamaranklubben", "Stockholm"),
    ("Kiviks Båtklubb", "Kivik"),
    ("Klinte Båtklubb", "Klintehamn"),
    ("Knivsta Optimist & Jolleklubb", "Knivsta"),
    ("Köpings Seglarklubb", "Köping"),
    ("Korshamns Båtklubb", "Kullavik"),
    ("Kramfors Båtklubb", "Kramfors"),
    ("Kristinehamns Kappseglare", "Kristinehamn"),
    ("Kullaviks Kanot & Kappseglingsklubb", "Kullavik"),
    ("Kullens Segelsällskap", "Mölle"),
    ("Kungälvs Motor- och Segelbåtssällskap", "Lycke"),
    ("Kungliga Tekniska Högskolans Segelsällskap", "Stockholm"),
    ("Kungsängens Båtsällskap", "Kungsängen"),
    ("Kungsörs Segelsällskap", "Kungsör"),
    ("Lagunens Kappseglingsklubb", "Limhamn"),
    ("Landskrona Segelsällskap", "Landskrona"),
    ("Långedrags Segelsällskap", "Västra Frölunda"),
    ("Lännersta Båtklubb", "Saltsjö-boo"),
    ("Lerbergets Segelsällskap", "Lerberget"),
    ("Lerums Segelsällskap", "Lerum"),
    ("Lidingö Båtklubb", "Lidingö"),
    ("Lidingö Jolleseglare", "Lidingö"),
    ("Lidingö Segelsällskap", "Lidingö"),
    ("Lidingö Windsurfing Club", "Lidingö"),
    ("Liljeholmens Båtklubb", "Stockholm"),
    ("Linköpings Jolleseglarklubb", "Linköping"),
    ("Linköpings Segelsällskap", "Linköping"),
    ("Ljungskile Segelsällskap", "Ljungskile"),
    ("Loftahammars Båtsällskap", "Loftahammar"),
    ("Lommabuktens Seglarklubb", "Lomma"),
    ("Ludvika Segelsällskap", "Ludvika"),
    ("Luleå Segelsällskap", "Luleå"),
    ("Lysekils SS Gullmar", "Lysekil"),
    ("Mälarhöjdens Båtklubb", "Hägersten"),
    ("Malmö Segelsällskap", "Limhamn"),
    ("Mariefreds Båtklubb", "Mariefred"),
    ("Mariestads Segelklubb", "Mariestad"),
    ("Marks Segelklubb", "Skene"),
    ("Marstrands Segelsällskap", "Marstrand"),
    ("Mollösunds Båtförening", "Mollösund"),
    ("Mönsterås Segelklubb", "Mönsterås"),
    ("Mora Segelsällskap", "Mora"),
    ("Mörbylånga Båtklubb", "Mörbylånga"),
    ("Motala Segelklubb", "Motala"),
    ("Motala Segelsällskap", "Motala"),
    ("Nättraby Båtklubb", "Nättraby"),
    ("Norrköpings Segelklubb", "Norrköping"),
    ("Norrköpings Segelsällskap", "Vikbolandet"),
    ("Norrtälje Segelsällskap", "Norrtälje"),
    ("Nyhamns Byalags Båtklubb", "Nyhamnsläge"),
    ("Nyköpings Segelsällskap", "Nyköping"),
    ("Nynäshamns SS-Nynäshamns YC", "Nynäshamn"),
    ("Oaxens Båtklubb", "Mörkö"),
    ("Orkens Segelsällskap", "Onsala"),
    ("Oskarshamns Segelsällskap", "Oskarshamn"),
    ("Oxelösunds Segelsällskap", "Oxelösund"),
    ("Partille Segelsällskap", "Landvetter"),
    ("Piteå Segelsällskap", "Piteå"),
    ("Råå Jolleklubb", "Råå"),
    ("Råå-Helsingborg Segelsällskap", "Råå"),
    ("Rådasjöns Segelsällskap", "Mölndal"),
    ("Ramsjöstrands Segelsällskap", "Båstad"),
    ("Ronneby Segelsällskap", "Ronneby"),
    ("Royal Swedish Yacht Club", "Saltsjöbaden"),
    ("Runmarö Yacht Club", "Runmarö"),
    ("Runns Segelsällskap", "Falun"),
    ("Rute Båtklubb", "Lärbro"),
    ("Sail Yacht Society Racing Club", "Stockholm"),
    ("Saltsjöbadens Båtklubb", "Saltsjöbaden"),
    ("Saltsjöbadens Yacht Club", "Gryt"),
    ("Sandvikens Segelsällskap", "Sandviken"),
    ("Särö Båtklubb", "Särö"),
    ("Segelklubben Surfing", "Gävle"),
    ("Segelsällskapet Angantyr", "Ljungby"),
    ("Segelsällskapet Aros", "Västerås"),
    ("Segelsällskapet Brunnsviken", "Stockholm"),
    ("Segelsällskapet Färingarna", "Skå"),
    ("Segelsällskapet Gäddviken", "Nacka"),
    ("Segelsällskapet Görväln", "Järfälla"),
    ("Segelsällskapet Hjälmaren", "Lillkyrka"),
    ("Segelsällskapet Norderviken", "Fjällbacka"),
    ("Segelsällskapet Roxen", "Linköping"),
    ("Segelsällskapet Sjöhästen", "Djursholm"),
    ("Segelsällskapet Vättern", "Vadstena"),
    ("Segelsällskapet Vega", "Stockholm"),
    ("Segelsällskapet Vendels", "Frillesås"),
    ("Segelsällskapet Viken-Ägir", "Uddevalla"),
    ("Segalsällskapet Westgötarne", "Lidköping"),
    ("Selaö Yacht Club", "Stallarholmen"),
    ("Sigtuna Båtklubb", "Sigtuna"),
    ("Simrishamns Segelsällskap", "Simrishamn"),
    ("Sjötorps Segelsällskap", "Torsö"),
    ("Skanörs Båtklubb", "Skanör"),
    ("Skoghalls Båtsällskap", "Skoghall"),
    ("Skurusundets Båtsällskap", "Nacka"),
    ("Slite Båtklubb", "Slite"),
    ("Söderhamns Segelsällskap", "Söderhamn"),
    ("Söderköpings Båtklubb", "Söderköping"),
    ("Södertälje Båtklubb", "Södertälje"),
    ("Södertälje Båtsällskap", "Södertälje"),
    ("Sollentuna Södra Kappseglingssällskap", "Sollentuna"),
    ("Sollerö Segelsällskap", "Sollerön"),
    ("Solna Strands Kappseglingsklubb", "Solna"),
    ("Sölvesborgs Segelsällskap", "Sölvesborg"),
    ("Sommens Segelsällskap", "Tranås"),
    ("Sotefjordens Segelsällskap", "Hunnebostrand"),
    ("Stenungsbaden Yacht Club", "Stenungsund"),
    ("Stenungsunds Segelsällskap", "Stenungsund"),
    ("Stockholms Segelsällskap", "Bromma"),
    ("Stockholms Segelklubb", "Stockholm"),
    ("Stockholms Yachtklubb", "Stockholm"),
    ("Stora Stenars Segelsällskap", "Hamburgsund"),
    ("Storsjöns Segelsällskap", "Östersund"),
    ("Strängnäs Segelsällskap", "Strängnäs"),
    ("Strömstads Segelsällskap", "Strömstad"),
    ("Sundsvalls Segelsällskap", "Alnö"),
    ("Svanesunds Segelsällskap", "Svanesund"),
    ("Svindersviks Båtklubb", "Nacka"),
    ("Tjörns Segelsällskap", "Skärhamn"),
    ("Torekov Yachtklubb", "Torekov"),
    ("Torekovs Båt och Segelklubb", "Torekov"),
    ("Torshälla Segelsällskap", "Torshälla"),
    ("Tranebergs Segelsällskap", "Bromma"),
    ("Trelleborgs Båtsällskap", "Trelleborg"),
    ("Trollbäckens Båtsällskap", "Tyresö"),
    ("Trosa Båtklubb", "Trosa"),
    ("Tyresö Båtklubb", "Tyresö"),
    ("Umeå Segelsällskap", "Obbola"),
    ("Upsala Segelsällskap", "Uppsala"),
    ("Ursvikens Segelsällskap", "Skelleftehamn"),
    ("Vänersborg Sailing Club", "Vänersborg"),
    ("Varbergs Segelsällskap", "Varberg"),
    ("Värmdö Jolleseglare", "Värmdö"),
    ("Växjö Kappseglingsklubb", "Växjö"),
    ("Velamsunds Båtklubb", "Saltsjö-boo"),
    ("Viggbyholms Båtklubb", "Täby"),
    ("Viggbyholms Segelsällskap", "Täby"),
    ("Vikingarnas Segelsällskap", "Stockholm"),
    ("Waldemarsviks Segelklubb", "Valdemarsvik"),
    ("Wärmdö Skeppslags SS", "Värmdö"),
    ("Westerås Segelsällskap", "Västerås"),
    ("Westerviks Segelsällskap", "Västervik"),
    ("Wisby Segelsällskap", "Visby"),
    ("Åhus Windsurfingclub", "Åhus"),
    ("Ålstens Båtsällskap", "Bromma"),
    ("Ängelholm-Skäldervikens SS", "Ängelholm"),
    ("Ödsmåls Kappseglingsklubb", "Ödsmål"),
    ("Örnsköldsviks Segelsällskap", "Örnsköldsvik"),
    ("Ösmo Båtklubb", "Ösmo"),
    ("Österhaninge Båtklubb", "Haninge"),
    ("Österskärs Vattensportklubb", "Österskär"),
    ("Östertälje Båtklubb", "Södertälje"),
    ("Östhammars Segelsällskap", "Östhammar"),
    ("Ystads Segelsällskap", "Ystad"),
]

# ---- Norway clubs (name, town) ----
NO_CLUBS = [
    ("Arendals Seilforening", "Arendal"),
    ("Asker Seilforening", "Asker"),
    ("Bergens Seilforening", "Bergen"),
    ("Brevik Seilforening", "Porsgrunn"),
    ("Bundefjorden Seilforening", "Oslo"),
    ("Christianssands Seilforening", "Kristiansand"),
    ("Drammens Seilforening", "Drammen"),
    ("Fredrikstad Seilforening", "Fredrikstad"),
    ("Gandsfjord Seilforening", "Stavanger"),
    ("Grimstad Seilforening", "Grimstad"),
    ("Halden Seilforening", "Halden"),
    ("Hankø Yacht Club", "Gressvik"),
    ("Haugesund Sailing Association", "Haugesund"),
    ("Hjellestad Seilforening", "Hjellestad"),
    ("Karmøy Seilforening", "Kopervik"),
    ("Kongelig Norsk Seilforening", "Oslo"),
    ("Kristiansund Seilforening", "Kristiansund"),
    ("Larvik Seilforening", "Larvik"),
    ("Lillesand Seilforening", "Lillesand"),
    ("Milde Båtlag", "Hjellestad"),
    ("Moss Seilforening", "Moss"),
    ("Nesodden Seilforening", "Nesoddtangen"),
    ("Oslo Seilforening", "Oslo"),
    ("RAN Seilforening", "Fjell"),
    ("Sarpsborg Seilforening", "Sarpsborg"),
    ("Seilskyteklubben Colin Archer", "Oslo"),
    ("Stavanger Seilforening", "Stavanger"),
    ("Stord Seilforening", "Stord"),
    ("Tønsberg Seilforening", "Tønsberg"),
    ("Ålesunds Seilforening", "Ålesund"),
    ("Åsgårdstrand Yacht Club", "Åsgårdstrand"),
]


def insert_club(db, name, town, country, cc, kreds_or_region, opp_score, tier, source_tag):
    existing = db.execute(
        "SELECT id FROM organisations WHERE LOWER(name) = LOWER(?)", (name,)
    ).fetchone()
    if existing:
        return False

    org_id = str(uuid.uuid4())
    db.execute("""
        INSERT INTO organisations
          (id, name, outlet_type, status, country_code, source_primary, source_notes, created_at, updated_at)
        VALUES (?,?,'Yacht Club','PROSPECT',?,?,?,?,?)
    """, (org_id, name, cc, source_tag,
          f"National federation affiliated club · {town} · {kreds_or_region}",
          now(), now()))

    db.execute("""
        INSERT INTO locations (org_id, town, country, country_code, location_type, is_primary, created_at, source)
        VALUES (?,?,?,?,'Primary',1,?,?)
    """, (org_id, town, country, cc, now(), source_tag))

    opp_types = "Technical Sailing,Teamwear,Accessories"
    db.execute("""
        INSERT INTO opportunities
          (org_id, opportunity_types, fit_technical, fit_lifestyle, fit_originals,
           fit_archive, fit_corporate, fit_teamwear, fit_accessories, fit_footwear,
           score_commercial_size, score_premium_pos, score_marine_relevance,
           score_lifestyle_rel, score_strategic_imp, score_ease_acquisition,
           opportunity_score, score_tier, recommended_approach, priority_notes,
           calculated_at, created_at, updated_at)
        VALUES (?,?,1,0,0,0,0,1,1,0,?,?,9,5,?,7,?,?,?,?,?,?,?)
    """, (org_id, opp_types,
          opp_score // 10, opp_score // 10, opp_score // 10,
          opp_score, tier,
          f"Contact via club secretary or commodore. {country} federation affiliated club — rail installation, kit programme, or recommended-brand status.",
          f"National federation affiliated club in {town}, {kreds_or_region}.",
          now(), now(), now()))

    db.execute("""
        INSERT INTO commercial (org_id, turnover_est_gbp, positioning, created_at, source)
        VALUES (?,?,?,?,?)
    """, (org_id, 100000, 'Premium', now(), source_tag))

    return True


def run():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    counts = {'DK': [0, 0], 'SE': [0, 0], 'NO': [0, 0]}

    for (name, town, kreds) in DK_CLUBS:
        opp_score, tier = dk_score(kreds)
        ok = insert_club(db, name, town, 'Denmark', 'DK', kreds, opp_score, tier, 'dansk_sejlunion')
        if ok:
            counts['DK'][0] += 1
        else:
            counts['DK'][1] += 1

    for (name, town) in SE_CLUBS:
        opp_score, tier = se_score(town)
        ok = insert_club(db, name, town, 'Sweden', 'SE', 'Svensk Segling', opp_score, tier, 'svenska_seglarf')
        if ok:
            counts['SE'][0] += 1
        else:
            counts['SE'][1] += 1

    for (name, town) in NO_CLUBS:
        opp_score, tier = no_score(town)
        ok = insert_club(db, name, town, 'Norway', 'NO', 'Norges Seilforbund', opp_score, tier, 'norges_sf')
        if ok:
            counts['NO'][0] += 1
        else:
            counts['NO'][1] += 1

    db.commit()

    print(f"Denmark:  {counts['DK'][0]} inserted, {counts['DK'][1]} skipped")
    print(f"Sweden:   {counts['SE'][0]} inserted, {counts['SE'][1]} skipped")
    print(f"Norway:   {counts['NO'][0]} inserted, {counts['NO'][1]} skipped")

    for cc in ('DK', 'SE', 'NO'):
        total = db.execute("SELECT COUNT(*) FROM organisations WHERE country_code=?", (cc,)).fetchone()[0]
        by_tier = db.execute("""
            SELECT op.score_tier, COUNT(*) as n
            FROM organisations o JOIN opportunities op ON op.org_id = o.id
            WHERE o.country_code=? GROUP BY op.score_tier ORDER BY op.score_tier
        """, (cc,)).fetchall()
        print(f"\n{cc} total: {total}  — ", end="")
        print("  ".join(f"Tier {r['score_tier']}: {r['n']}" for r in by_tier))

    db.close()


if __name__ == '__main__':
    run()
