#!/usr/bin/env python3
"""
import_b2b_as_orgs.py

Imports all Shopify B2B accounts (that aren't already matched to an org)
as new organisations in the Atlas DB, correctly tagged by country.

Also adds country_code to the locations table if missing.

Run: python3 scripts/import_b2b_as_orgs.py
"""

import sqlite3, uuid, re, os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# Country code → country name + region
COUNTRY_META = {
    'GB': ('United Kingdom', 'Europe'),
    'IE': ('Republic of Ireland', 'Europe'),
    'NO': ('Norway', 'Europe'),
    'SE': ('Sweden', 'Europe'),
    'DK': ('Denmark', 'Europe'),
    'FI': ('Finland', 'Europe'),
    'DE': ('Germany', 'Europe'),
    'NL': ('Netherlands', 'Europe'),
    'BE': ('Belgium', 'Europe'),
    'FR': ('France', 'Europe'),
    'ES': ('Spain', 'Europe'),
    'PT': ('Portugal', 'Europe'),
    'IT': ('Italy', 'Europe'),
    'HR': ('Croatia', 'Europe'),
    'MT': ('Malta', 'Europe'),
    'GR': ('Greece', 'Europe'),
    'CH': ('Switzerland', 'Europe'),
    'PL': ('Poland', 'Europe'),
    'EE': ('Estonia', 'Europe'),
    'LT': ('Lithuania', 'Europe'),
    'GG': ('Guernsey', 'Europe'),
    'JE': ('Jersey', 'Europe'),
    'IM': ('Isle of Man', 'Europe'),
    'US': ('United States', 'Americas'),
    'CA': ('Canada', 'Americas'),
    'AU': ('Australia', 'Asia Pacific'),
    'NZ': ('New Zealand', 'Asia Pacific'),
    'JP': ('Japan', 'Asia Pacific'),
    'HK': ('Hong Kong', 'Asia Pacific'),
    'SG': ('Singapore', 'Asia Pacific'),
    'AE': ('UAE', 'Middle East'),
    'BM': ('Bermuda', 'Americas'),
    'LR': ('Liberia', 'Africa'),
}

# Name pattern → outlet_type
def classify_outlet(name):
    n = name.lower()
    if any(x in n for x in ['chandler','chandlery','chandleries','ship chandler','marine store','boat store','yacht store']):
        return 'Marine Chandlery'
    if any(x in n for x in ['sailing club','yacht club','sail club','seglerclub','segelclub','seilklubb','segelklubb','purjeseura','seilforening']):
        return 'Yacht Club'
    if any(x in n for x in ['marina','harbour','harbor','hafen','havn','hamn','satama','port']):
        return 'Marina'
    if any(x in n for x in ['sailing school','sail school','segelschule','navegacion']):
        return 'Sailing School'
    if any(x in n for x in ['charter','charters','chartering','skipperservice']):
        return 'Charter'
    if any(x in n for x in ['boatyard','boat yard','shipyard','werft','varvet','telakka']):
        return 'Boatyard'
    if any(x in n for x in ['outdoor','sport','sports','intersport','gear','equipment','equipement','ausrustung']):
        return 'Outdoor Retailer'
    if any(x in n for x in ['fashion','clothing','clothes','wear','apparel','mode','moda','bekleidung']):
        return 'Premium Fashion'
    if any(x in n for x in ['university','school','college','academy','training']):
        return 'Sailing School'
    return 'Wholesale'  # default for B2B trade accounts

def should_skip(name):
    n = name.lower()
    skip = ['henri lloyd', 'hl marketing', 'hl sponsorship', 'hl warranty',
            'hl samples', 'henri lloyd samples', 'ecom warranty',
            'box pr', 'henri lloyd - test', 'henri-lloyd internal',
            'ross inc']
    return any(p in n for p in skip)

def now():
    return datetime.utcnow().isoformat()

def run():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    # Add country_code to locations if missing
    try:
        db.execute("ALTER TABLE locations ADD COLUMN country_code TEXT")
        print("Added country_code to locations table")
    except sqlite3.OperationalError:
        pass  # already exists

    # Add source_country to organisations if missing
    try:
        db.execute("ALTER TABLE organisations ADD COLUMN country_code TEXT")
        print("Added country_code to organisations table")
    except sqlite3.OperationalError:
        pass

    # Add is_b2b_customer flag
    try:
        db.execute("ALTER TABLE organisations ADD COLUMN is_b2b_customer INTEGER DEFAULT 0")
        print("Added is_b2b_customer to organisations table")
    except sqlite3.OperationalError:
        pass

    # Add b2b_lifetime_gbp, b2b_orders_count
    for col in ['b2b_lifetime_gbp REAL', 'b2b_orders_count INTEGER']:
        try:
            db.execute(f"ALTER TABLE organisations ADD COLUMN {col}")
        except sqlite3.OperationalError:
            pass

    db.commit()

    # Update existing UK orgs — set country_code from locations.country
    db.execute("""
        UPDATE organisations SET country_code = 'GB'
        WHERE country_code IS NULL
          AND id IN (
            SELECT DISTINCT org_id FROM locations
            WHERE country IN ('England','Scotland','Wales','Northern Ireland','United Kingdom')
          )
    """)

    # Update matched B2B accounts — set country_code and b2b stats on existing orgs
    db.execute("""
        UPDATE organisations SET
            country_code = (SELECT country_code FROM b2b_accounts WHERE org_id = organisations.id LIMIT 1),
            is_b2b_customer = 1,
            b2b_lifetime_gbp = (SELECT ROUND(SUM(total_spent_gbp),2) FROM b2b_accounts WHERE org_id = organisations.id),
            b2b_orders_count = (SELECT SUM(orders_count) FROM b2b_accounts WHERE org_id = organisations.id)
        WHERE id IN (SELECT DISTINCT org_id FROM b2b_accounts WHERE org_id IS NOT NULL)
    """)
    db.commit()

    # Get all unmatched B2B accounts with actual spend
    unmatched = db.execute("""
        SELECT * FROM b2b_accounts
        WHERE org_id IS NULL
          AND orders_count > 0
          AND name NOT LIKE '%Henri%Lloyd%'
          AND name NOT LIKE '%HL %'
          AND name NOT LIKE '%ECOM%'
        ORDER BY total_spent_gbp DESC
    """).fetchall()

    print(f"\nImporting {len(unmatched)} unmatched B2B accounts as new orgs...")

    inserted = skipped = 0
    for b in unmatched:
        name = b['name'].strip()
        if should_skip(name):
            skipped += 1
            continue

        cc = b['country_code'] or ''
        country_meta = COUNTRY_META.get(cc, (cc or 'Unknown', 'International'))
        country_name = country_meta[0]
        outlet_type = classify_outlet(name)

        # Check if already exists (by name + country)
        existing = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name) = LOWER(?)",
            (name,)
        ).fetchone()

        if existing:
            # Update B2B stats on existing record
            db.execute("""
                UPDATE organisations SET
                    is_b2b_customer = 1,
                    b2b_lifetime_gbp = ?,
                    b2b_orders_count = ?,
                    country_code = COALESCE(country_code, ?)
                WHERE id = ?
            """, (b['total_spent_gbp'], b['orders_count'], cc, existing['id']))
            # Link b2b_accounts back
            db.execute("UPDATE b2b_accounts SET org_id = ? WHERE shopify_company_id = ?",
                       (existing['id'], b['shopify_company_id']))
            skipped += 1
            continue

        org_id = str(uuid.uuid4())
        db.execute("""
            INSERT INTO organisations
              (id, name, outlet_type, status, country_code,
               is_b2b_customer, b2b_lifetime_gbp, b2b_orders_count,
               source_primary, source_notes, created_at, updated_at)
            VALUES (?,?,?,'ACTIVE',?,1,?,?,?,?,?,?)
        """, (org_id, name, outlet_type, cc,
              b['total_spent_gbp'], b['orders_count'],
              'shopify_b2b',
              f"Shopify B2B customer · {country_name} · {b['city'] or ''} · {b['orders_count']} orders",
              now(), now()))

        # Create location entry
        if b['city'] or b['address'] or cc:
            db.execute("""
                INSERT INTO locations
                  (org_id, town, address_line1, postcode, country, country_code,
                   location_type, is_primary, created_at, source)
                VALUES (?,?,?,?,?,?,'Primary',1,?,'shopify_b2b')
            """, (org_id, b['city'] or '', b['address'] or '',
                  b['zip'] or '', country_name, cc, now()))

        # Link b2b_accounts back
        db.execute("UPDATE b2b_accounts SET org_id = ? WHERE shopify_company_id = ?",
                   (org_id, b['shopify_company_id']))

        inserted += 1

    # Also link sales_history to new org_ids
    db.execute("""
        UPDATE sales_history SET org_id = (
            SELECT org_id FROM b2b_accounts
            WHERE b2b_accounts.shopify_company_id = sales_history.company_id
              AND b2b_accounts.org_id IS NOT NULL
        )
        WHERE company_id IN (
            SELECT shopify_company_id FROM b2b_accounts WHERE org_id IS NOT NULL
        ) AND (org_id IS NULL OR org_id = '')
    """)

    db.commit()
    db.close()

    print(f"Done: {inserted} new orgs inserted, {skipped} skipped/updated")


def print_summary():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    print("\n=== ORGANISATIONS BY COUNTRY ===")
    rows = db.execute("""
        SELECT country_code, COUNT(*) as n,
               SUM(CASE WHEN is_b2b_customer=1 THEN 1 ELSE 0 END) as b2b,
               ROUND(SUM(COALESCE(b2b_lifetime_gbp,0)),0) as spend
        FROM organisations
        WHERE status != 'INACTIVE'
        GROUP BY country_code ORDER BY spend DESC LIMIT 25
    """).fetchall()
    for r in rows:
        cc = r['country_code'] or '??'
        meta = COUNTRY_META.get(cc, (cc,''))
        print(f"  {cc:4s} {meta[0]:<25s}  {r['n']:4d} orgs  {r['b2b'] or 0:4d} B2B customers  £{r['spend'] or 0:>10,.0f} lifetime")
    db.close()


if __name__ == '__main__':
    run()
    print_summary()
