#!/usr/bin/env python3
"""
Ingest Shopify B2B order data into the Atlas sales_history table.
Run: python3 ingest_shopify_sales.py
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

SKIP_NAMES = [
    'henri lloyd', 'hl marketing', 'hl sponsorship', 'hl warranty',
    'hl samples', 'henri lloyd samples', 'henri-lloyd internal',
    'ecom warranty', 'box pr', 'henrik lloyd', 'hl samples',
]

ORDERS = [
  {"id":"gid://shopify/Order/6505279488346","createdAt":"2025-02-06T16:08:21Z","amount":"1029.57","company_id":"gid://shopify/Company/14350451034","company":"CREWKIT.CO.UK"},
  {"id":"gid://shopify/Order/6505305440602","createdAt":"2025-02-06T16:26:01Z","amount":"0.0","company_id":"gid://shopify/Company/14351892826","company":"Purple Patch (Hamble) Ltd"},
  {"id":"gid://shopify/Order/6512523936090","createdAt":"2025-02-10T10:56:47Z","amount":"0.0","company_id":"gid://shopify/Company/14351892826","company":"Purple Patch (Hamble) Ltd"},
  {"id":"gid://shopify/Order/6512614179162","createdAt":"2025-02-10T11:51:55Z","amount":"0.0","company_id":"gid://shopify/Company/14364541274","company":"Fox's Chandleries Ltd"},
  {"id":"gid://shopify/Order/6514480382298","createdAt":"2025-02-11T12:00:58Z","amount":"0.0","company_id":"gid://shopify/Company/14364410202","company":"Odlo International AG"},
  {"id":"gid://shopify/Order/6528183239002","createdAt":"2025-02-19T13:03:45Z","amount":"327.31","company_id":"gid://shopify/Company/14351892826","company":"Purple Patch (Hamble) Ltd"},
  {"id":"gid://shopify/Order/6813908795738","createdAt":"2025-06-17T09:12:01Z","amount":"81.97","company_id":"gid://shopify/Company/14368932186","company":"HL SPONSORSHIP"},
  {"id":"gid://shopify/Order/6813911187802","createdAt":"2025-06-17T09:13:25Z","amount":"15613.75","company_id":"gid://shopify/Company/14380532058","company":"Yachting Mission 524 doo"},
  {"id":"gid://shopify/Order/6814151541082","createdAt":"2025-06-17T11:43:26Z","amount":"5266.42","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
  {"id":"gid://shopify/Order/6814433083738","createdAt":"2025-06-17T14:44:23Z","amount":"4853.04","company_id":"gid://shopify/Company/15914697050","company":"Ocean Signal Limited"},
  {"id":"gid://shopify/Order/6814470111578","createdAt":"2025-06-17T15:06:19Z","amount":"153.57","company_id":"gid://shopify/Company/15947628890","company":"Marco Lottini"},
  {"id":"gid://shopify/Order/6814529913178","createdAt":"2025-06-17T15:46:23Z","amount":"260.0","company_id":"gid://shopify/Company/14353006938","company":"TTC MARINE LTD"},
  {"id":"gid://shopify/Order/6815445287258","createdAt":"2025-06-18T08:18:38Z","amount":"522.54","company_id":"gid://shopify/Company/15946678618","company":"Nemo Sailing Oy"},
  {"id":"gid://shopify/Order/6815746130266","createdAt":"2025-06-18T11:05:43Z","amount":"41.59","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
  {"id":"gid://shopify/Order/6815815926106","createdAt":"2025-06-18T11:48:03Z","amount":"2781.54","company_id":"gid://shopify/Company/14350319962","company":"BOX PR LTD"},
  {"id":"gid://shopify/Order/6817090634074","createdAt":"2025-06-19T07:50:06Z","amount":"3104.11","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
  {"id":"gid://shopify/Order/6817837744474","createdAt":"2025-06-19T15:40:50Z","amount":"1679.56","company_id":"gid://shopify/Company/14365163866","company":"Svensk Drakklubb"},
  {"id":"gid://shopify/Order/6819197976922","createdAt":"2025-06-20T12:49:45Z","amount":"3094.76","company_id":"gid://shopify/Company/15918039386","company":"Goldstone Projects Limited"},
  {"id":"gid://shopify/Order/6827974099290","createdAt":"2025-06-24T07:06:53Z","amount":"17143.39","company_id":"gid://shopify/Company/15737454938","company":"LEAVIT INC.,"},
  {"id":"gid://shopify/Order/6828193349978","createdAt":"2025-06-24T08:10:58Z","amount":"43.16","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
  {"id":"gid://shopify/Order/6828966936922","createdAt":"2025-06-24T11:12:15Z","amount":"634.24","company_id":"gid://shopify/Company/14351139162","company":"KLINGENBERG A/S"},
  {"id":"gid://shopify/Order/6829495288154","createdAt":"2025-06-24T13:11:13Z","amount":"224.54","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
  {"id":"gid://shopify/Order/6831581725018","createdAt":"2025-06-25T06:45:40Z","amount":"833.13","company_id":"gid://shopify/Company/16002318682","company":"Nautor Swan"},
  {"id":"gid://shopify/Order/6832020390234","createdAt":"2025-06-25T10:07:52Z","amount":"269.08","company_id":"gid://shopify/Company/14369947994","company":"CK Hulo Pty Ltd"},
  {"id":"gid://shopify/Order/6832691806554","createdAt":"2025-06-25T16:10:42Z","amount":"367.95","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
  {"id":"gid://shopify/Order/6832705667418","createdAt":"2025-06-25T16:18:42Z","amount":"314.79","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
  {"id":"gid://shopify/Order/6833500782938","createdAt":"2025-06-26T06:24:06Z","amount":"141.84","company_id":"gid://shopify/Company/14386168154","company":"Calipso Group di Colla Riccardo"},
  {"id":"gid://shopify/Order/6835997016410","createdAt":"2025-06-26T16:00:03Z","amount":"433.2","company_id":"gid://shopify/Company/16156066138","company":"WJ Law Residential LLP"},
  {"id":"gid://shopify/Order/6840851497306","createdAt":"2025-06-27T08:22:16Z","amount":"140.0","company_id":"gid://shopify/Company/14351139162","company":"KLINGENBERG A/S"},
  {"id":"gid://shopify/Order/6849388904794","createdAt":"2025-06-30T19:34:00Z","amount":"126.95","company_id":"gid://shopify/Company/16336716122","company":"NautorSwan"},
]

# Now embed the FY26 and FY27 data from the full pages (extracted from tool results)
FY26_ORDERS_RAW = None  # will load from files
FY27_ORDERS_RAW = None

def fy_label(dt_str):
    dt = datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
    m = dt.month
    y = dt.year
    if m >= 7:
        fy_end_year = y + 1
    else:
        fy_end_year = y
    return f"FY{str(fy_end_year)[-2:]}"

def should_skip(name):
    n = name.lower()
    return any(p in n for p in SKIP_NAMES)

def shopify_numeric_id(gid):
    return gid.split('/')[-1]

def init_table(db):
    db.execute("""
    CREATE TABLE IF NOT EXISTS sales_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id TEXT UNIQUE,
        company_id TEXT,
        company_name TEXT,
        order_date TEXT,
        fy TEXT,
        amount_gbp REAL,
        created_at TEXT
    )
    """)
    db.execute("CREATE INDEX IF NOT EXISTS idx_sh_company ON sales_history(company_id)")
    db.execute("CREATE INDEX IF NOT EXISTS idx_sh_fy ON sales_history(fy)")
    db.commit()

def ingest_orders(db, orders):
    now = datetime.utcnow().isoformat()
    inserted = updated = skipped = 0
    for o in orders:
        company_name = o.get('company', '')
        amount = float(o.get('amount', 0))
        if should_skip(company_name):
            skipped += 1
            continue
        if amount <= 0:
            skipped += 1
            continue
        order_id = shopify_numeric_id(o['id'])
        company_id = shopify_numeric_id(o.get('company_id', ''))
        order_date = o['createdAt'][:10]
        fy = fy_label(o['createdAt'])
        existing = db.execute("SELECT id FROM sales_history WHERE order_id=?", (order_id,)).fetchone()
        if existing:
            db.execute("""UPDATE sales_history SET company_name=?, amount_gbp=?, fy=? WHERE order_id=?""",
                       (company_name, amount, fy, order_id))
            updated += 1
        else:
            db.execute("""INSERT INTO sales_history (order_id, company_id, company_name, order_date, fy, amount_gbp, created_at)
                          VALUES (?,?,?,?,?,?,?)""",
                       (order_id, company_id, company_name, order_date, fy, amount, now))
            inserted += 1
    db.commit()
    return inserted, updated, skipped

if __name__ == '__main__':
    import glob, sys

    tool_dir = os.path.expanduser(
        '~/.claude/projects/-Users-christopherhammond-Downloads-manage2sail/'
        '76bec877-04e9-4c5e-b7ab-07fa29d89f00/tool-results'
    )

    all_orders = list(ORDERS)  # start with FY25 orders already embedded above

    # Load FY26 and FY27 pages from tool result files
    tool_files = [
        'toolu_01RpbTRSWLdUSpGw3kGbvbaW.txt',  # FY26 page 1
        'toolu_01KsrsmtknES6y9BSMQktbra.txt',   # FY26 page 2
        'toolu_015J8oG8aY1sxcLXBvWyap6r.txt',   # FY26 page 3
    ]

    for fname in tool_files:
        path = os.path.join(tool_dir, fname)
        if not os.path.exists(path):
            print(f"WARNING: missing {path}")
            continue
        with open(path) as f:
            data = json.load(f)
        edges = data['data']['orders']['edges']
        for e in edges:
            node = e['node']
            pe = node.get('purchasingEntity', {})
            co = pe.get('company') if pe else None
            all_orders.append({
                'id': node['id'],
                'createdAt': node['createdAt'],
                'amount': node['totalPriceSet']['shopMoney']['amount'],
                'company_id': co['id'] if co else '',
                'company': co['name'] if co else '',
            })

    # FY27 orders are inline in the conversation — embed them here
    FY27 = [
      {"id":"gid://shopify/Order/8129948352858","createdAt":"2026-07-01T08:17:37Z","amount":"41.22","company_id":"gid://shopify/Company/15827304794","company":"HL Warranty"},
      {"id":"gid://shopify/Order/8130252734810","createdAt":"2026-07-01T10:27:47Z","amount":"33.33","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
      {"id":"gid://shopify/Order/8130694807898","createdAt":"2026-07-01T13:27:07Z","amount":"212.5","company_id":"gid://shopify/Company/21785084250","company":"Prometheus Sailing Ltd"},
      {"id":"gid://shopify/Order/8132732617050","createdAt":"2026-07-02T08:00:48Z","amount":"71.24","company_id":"gid://shopify/Company/18528141658","company":"ECOM WARRANTY"},
      {"id":"gid://shopify/Order/8135767753050","createdAt":"2026-07-03T10:48:12Z","amount":"1151.83","company_id":"gid://shopify/Company/14369947994","company":"CK Hulo Pty Ltd"},
      {"id":"gid://shopify/Order/8141325467994","createdAt":"2026-07-05T08:27:21Z","amount":"836.38","company_id":"gid://shopify/Company/14369947994","company":"CK Hulo Pty Ltd"},
      {"id":"gid://shopify/Order/8141850247514","createdAt":"2026-07-05T11:30:01Z","amount":"1036.2","company_id":"gid://shopify/Company/14352875866","company":"THE GREAT BRITISH VALETING COMPANY"},
      {"id":"gid://shopify/Order/8144366305626","createdAt":"2026-07-06T07:11:03Z","amount":"1440.0","company_id":"gid://shopify/Company/26866909530","company":"Production Yachts Ltd"},
      {"id":"gid://shopify/Order/8145008787802","createdAt":"2026-07-06T10:23:28Z","amount":"1358.5","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8145441685850","createdAt":"2026-07-06T12:34:52Z","amount":"91.37","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8145470095706","createdAt":"2026-07-06T12:44:37Z","amount":"218.04","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8145723359578","createdAt":"2026-07-06T14:13:47Z","amount":"676.69","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8145789649242","createdAt":"2026-07-06T14:36:39Z","amount":"397.2","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8145852039514","createdAt":"2026-07-06T14:58:23Z","amount":"145.17","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8145975837018","createdAt":"2026-07-06T15:41:21Z","amount":"81.82","company_id":"gid://shopify/Company/14350451034","company":"CREWKIT.CO.UK"},
      {"id":"gid://shopify/Order/8146008572250","createdAt":"2026-07-06T15:52:51Z","amount":"1054.35","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8157186228570","createdAt":"2026-07-07T11:06:55Z","amount":"498.09","company_id":"gid://shopify/Company/14369947994","company":"CK Hulo Pty Ltd"},
      {"id":"gid://shopify/Order/8157411377498","createdAt":"2026-07-07T12:45:57Z","amount":"597.73","company_id":"gid://shopify/Company/14368932186","company":"HL SPONSORSHIP"},
      {"id":"gid://shopify/Order/8158119461210","createdAt":"2026-07-07T18:03:40Z","amount":"145.66","company_id":"gid://shopify/Company/18528141658","company":"ECOM WARRANTY"},
      {"id":"gid://shopify/Order/8159323783514","createdAt":"2026-07-08T09:38:31Z","amount":"49.46","company_id":"gid://shopify/Company/15827304794","company":"HL Warranty"},
      {"id":"gid://shopify/Order/8160099795290","createdAt":"2026-07-08T15:04:35Z","amount":"75.31","company_id":"gid://shopify/Company/18528141658","company":"ECOM WARRANTY"},
      {"id":"gid://shopify/Order/8161543094618","createdAt":"2026-07-09T09:17:06Z","amount":"2365.04","company_id":"gid://shopify/Company/14380335450","company":"Jackson Yacht Services"},
      {"id":"gid://shopify/Order/8161563345242","createdAt":"2026-07-09T09:26:00Z","amount":"557.21","company_id":"gid://shopify/Company/14351827290","company":"Printing Crazy"},
      {"id":"gid://shopify/Order/8164184031578","createdAt":"2026-07-10T11:17:00Z","amount":"386.6","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
      {"id":"gid://shopify/Order/8164210737498","createdAt":"2026-07-10T11:28:07Z","amount":"162.0","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
      {"id":"gid://shopify/Order/8164339089754","createdAt":"2026-07-10T12:20:56Z","amount":"140.42","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8164687577434","createdAt":"2026-07-10T14:54:01Z","amount":"24.83","company_id":"gid://shopify/Company/18528141658","company":"ECOM WARRANTY"},
      {"id":"gid://shopify/Order/8170874405210","createdAt":"2026-07-13T13:47:19Z","amount":"77.11","company_id":"gid://shopify/Company/14380171610","company":"Sailforce Partnership Ltd"},
      {"id":"gid://shopify/Order/8170999349594","createdAt":"2026-07-13T14:42:22Z","amount":"225.1","company_id":"gid://shopify/Company/21737996634","company":"Sailor24.pl"},
      {"id":"gid://shopify/Order/8171180228954","createdAt":"2026-07-13T15:53:50Z","amount":"36.72","company_id":"gid://shopify/Company/15827304794","company":"HL Warranty"},
      {"id":"gid://shopify/Order/8172705448282","createdAt":"2026-07-14T10:05:29Z","amount":"79.0","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
      {"id":"gid://shopify/Order/8172737560922","createdAt":"2026-07-14T10:20:05Z","amount":"29.18","company_id":"gid://shopify/Company/14434140506","company":"HL Marketing"},
      {"id":"gid://shopify/Order/8173079036250","createdAt":"2026-07-14T12:50:10Z","amount":"721.05","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8173211156826","createdAt":"2026-07-14T13:47:51Z","amount":"2019.65","company_id":"gid://shopify/Company/14432272730","company":"Dennett Boat Builders"},
      {"id":"gid://shopify/Order/8173560136026","createdAt":"2026-07-14T16:25:26Z","amount":"79.76","company_id":"gid://shopify/Company/14368932186","company":"HL SPONSORSHIP"},
      {"id":"gid://shopify/Order/8173984416090","createdAt":"2026-07-14T20:06:24Z","amount":"518.69","company_id":"gid://shopify/Company/23210164570","company":"Boots- und Yachtservice Sichert"},
      {"id":"gid://shopify/Order/8174703149402","createdAt":"2026-07-15T08:09:57Z","amount":"2360.77","company_id":"gid://shopify/Company/27090354522","company":"Four Seasons Yacht Charter & Sailing School"},
      {"id":"gid://shopify/Order/8175373189466","createdAt":"2026-07-15T12:58:26Z","amount":"42.12","company_id":"gid://shopify/Company/14368932186","company":"HL SPONSORSHIP"},
      {"id":"gid://shopify/Order/8175377285466","createdAt":"2026-07-15T13:00:15Z","amount":"70.2","company_id":"gid://shopify/Company/14368932186","company":"HL SPONSORSHIP"},
      {"id":"gid://shopify/Order/8175395733850","createdAt":"2026-07-15T13:07:56Z","amount":"1507.57","company_id":"gid://shopify/Company/14368932186","company":"HL SPONSORSHIP"},
      {"id":"gid://shopify/Order/8175550923098","createdAt":"2026-07-15T14:13:22Z","amount":"31.75","company_id":"gid://shopify/Company/18528141658","company":"ECOM WARRANTY"},
      {"id":"gid://shopify/Order/8175713681754","createdAt":"2026-07-15T15:20:02Z","amount":"56.11","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8175726657882","createdAt":"2026-07-15T15:25:30Z","amount":"160.0","company_id":"gid://shopify/Company/18528141658","company":"ECOM WARRANTY"},
      {"id":"gid://shopify/Order/8178572165466","createdAt":"2026-07-16T21:07:17Z","amount":"144.5","company_id":"gid://shopify/Company/27371864410","company":"Adamson International"},
      {"id":"gid://shopify/Order/8181369635162","createdAt":"2026-07-17T10:04:41Z","amount":"469.22","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8181954478426","createdAt":"2026-07-17T10:39:21Z","amount":"187.41","company_id":"gid://shopify/Company/15941173594","company":"Jacek Nowak Sail-or"},
      {"id":"gid://shopify/Order/8183769006426","createdAt":"2026-07-17T12:57:18Z","amount":"140.42","company_id":"gid://shopify/Company/14368145754","company":"HENRI LLOYD SAMPLES"},
      {"id":"gid://shopify/Order/8193064042842","createdAt":"2026-07-19T11:36:25Z","amount":"2242.7","company_id":"gid://shopify/Company/14369947994","company":"CK Hulo Pty Ltd"},
    ]
    all_orders.extend(FY27)

    # Also extract from the large FY25 page 1 file
    fy25_file = os.path.join(tool_dir, 'toolu_01BYfCqgVvw8uDGj6rnt3z21.txt')
    if os.path.exists(fy25_file):
        with open(fy25_file) as f:
            data = json.load(f)
        for e in data['data']['orders']['edges']:
            node = e['node']
            pe = node.get('purchasingEntity', {})
            co = pe.get('company') if pe else None
            all_orders.append({
                'id': node['id'],
                'createdAt': node['createdAt'],
                'amount': node['totalPriceSet']['shopMoney']['amount'],
                'company_id': co['id'] if co else '',
                'company': co['name'] if co else '',
            })

    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    init_table(db)

    ins, upd, skip = ingest_orders(db, all_orders)
    print(f"Done: {ins} inserted, {upd} updated, {skip} skipped")

    # Show summary by FY
    rows = db.execute("""
        SELECT fy, COUNT(*) as orders, ROUND(SUM(amount_gbp),2) as total
        FROM sales_history
        GROUP BY fy ORDER BY fy
    """).fetchall()
    print("\nSales by FY:")
    for r in rows:
        print(f"  {r['fy']}: {r['orders']} orders, £{r['total']:,.2f}")
