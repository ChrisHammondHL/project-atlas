#!/usr/bin/env python3
"""
sync_b2b_accounts.py — Pull all Shopify B2B companies into the Atlas DB,
then fuzzy-match them against the intelligence organisations table.

Creates / updates two things:
  1. b2b_accounts table  — every Shopify B2B company with lifetime spend
  2. b2b_org_matches table — fuzzy matches between b2b companies and orgs

Run:  python3 scripts/sync_b2b_accounts.py [companies_json_file]
      (if no file given, reads from /tmp/b2b_all_companies.json)
"""

import sqlite3, json, re, os, sys
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

SKIP = {
    'henri lloyd', 'hl marketing', 'hl sponsorship', 'hl warranty',
    'hl samples', 'henri lloyd samples', 'henri-lloyd internal',
    'ecom warranty', 'box pr', 'henri lloyd - test', 'henri-lloyd internal',
}
STOP = {
    'ltd','limited','plc','llp','llc','inc','gmbh','oy','ab','as','srl','sl',
    'pty','co','the','and','uk','gb','group','services','international',
    'marine','sailing','yacht','club','chandlery','chandleries','shop',
    'store','outdoor','charter','school','company','boatyard','boats',
    'yachting','center','centre','harbour','marina','harbor',
}

def norm(s):
    s = s.lower()
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

def stem(t):
    for suf in ('eries','ries','ies','es','ing','ers','er','s'):
        if t.endswith(suf) and len(t) - len(suf) >= 3:
            return t[:-len(suf)]
    return t

def tokens(s):
    words = norm(s).split()
    return set(stem(w) for w in words if w not in STOP and len(w) >= 3)

def shopify_id(gid):
    return gid.split('/')[-1]

def should_skip(name):
    n = name.lower().strip()
    return any(p in n for p in SKIP)

def init_tables(db):
    db.execute("""
    CREATE TABLE IF NOT EXISTS b2b_accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        shopify_company_id TEXT UNIQUE,
        name TEXT,
        total_spent_gbp REAL,
        orders_count INTEGER,
        country_code TEXT,
        city TEXT,
        address TEXT,
        zip TEXT,
        updated_at TEXT,
        org_id TEXT,          -- matched organisations.id
        match_score REAL,     -- 0-1 fuzzy match confidence
        synced_at TEXT
    )""")
    db.execute("CREATE INDEX IF NOT EXISTS idx_b2b_shopify ON b2b_accounts(shopify_company_id)")
    db.execute("CREATE INDEX IF NOT EXISTS idx_b2b_org ON b2b_accounts(org_id)")

    # Also ensure sales_history has org_id linkage
    try:
        db.execute("ALTER TABLE sales_history ADD COLUMN org_id TEXT")
    except sqlite3.OperationalError:
        pass

    db.commit()

def load_companies(raw_edges):
    """Parse GraphQL edges into flat dicts."""
    companies = []
    for e in raw_edges:
        n = e['node']
        name = n.get('name', '').strip()
        if not name or should_skip(name):
            continue
        loc = n.get('locations', {}).get('edges', [])
        addr = loc[0]['node'].get('billingAddress') if loc else None
        companies.append({
            'shopify_company_id': shopify_id(n['id']),
            'name': name,
            'total_spent_gbp': float(n.get('totalSpent', {}).get('amount', 0)),
            'orders_count': n.get('ordersCount', {}).get('count', 0),
            'country_code': (addr or {}).get('countryCode', ''),
            'city': (addr or {}).get('city', '') or '',
            'address': (addr or {}).get('address1', '') or '',
            'zip': (addr or {}).get('zip', '') or '',
            'updated_at': n.get('updatedAt', ''),
        })
    return companies

def fuzzy_match(companies, db):
    """
    Match each B2B company against organisations table using token Jaccard.
    Returns list of (company_dict, org_id, org_name, score).
    """
    orgs = db.execute("SELECT id, name FROM organisations").fetchall()
    org_index = [(r['id'], r['name'], tokens(r['name'])) for r in orgs]

    matched = []
    for co in companies:
        ctoks = tokens(co['name'])
        if not ctoks:
            matched.append((co, None, None, 0.0))
            continue

        best_score = 0.0
        best_org_id = None
        best_org_name = None

        for org_id, org_name, otoks in org_index:
            if not otoks:
                continue
            inter = ctoks & otoks
            if not inter:
                continue
            score = len(inter) / len(ctoks | otoks)
            if score > best_score:
                best_score = score
                best_org_id = org_id
                best_org_name = org_name

        matched.append((co, best_org_id if best_score >= 0.35 else None,
                        best_org_name if best_score >= 0.35 else None,
                        best_score))
    return matched

def upsert_accounts(db, matched):
    now = datetime.utcnow().isoformat()
    inserted = updated = 0
    for co, org_id, org_name, score in matched:
        existing = db.execute(
            "SELECT id FROM b2b_accounts WHERE shopify_company_id=?",
            (co['shopify_company_id'],)
        ).fetchone()
        if existing:
            db.execute("""
                UPDATE b2b_accounts SET
                  name=?, total_spent_gbp=?, orders_count=?,
                  country_code=?, city=?, address=?, zip=?,
                  updated_at=?, org_id=?, match_score=?, synced_at=?
                WHERE shopify_company_id=?
            """, (co['name'], co['total_spent_gbp'], co['orders_count'],
                  co['country_code'], co['city'], co['address'], co['zip'],
                  co['updated_at'], org_id, round(score, 3), now,
                  co['shopify_company_id']))
            updated += 1
        else:
            db.execute("""
                INSERT INTO b2b_accounts
                  (shopify_company_id, name, total_spent_gbp, orders_count,
                   country_code, city, address, zip, updated_at,
                   org_id, match_score, synced_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """, (co['shopify_company_id'], co['name'], co['total_spent_gbp'],
                  co['orders_count'], co['country_code'], co['city'],
                  co['address'], co['zip'], co['updated_at'],
                  org_id, round(score, 3), now))
            inserted += 1

    # Link sales_history rows to org_id via shopify_company_id
    db.execute("""
        UPDATE sales_history SET org_id = (
            SELECT org_id FROM b2b_accounts
            WHERE b2b_accounts.shopify_company_id = sales_history.company_id
              AND b2b_accounts.org_id IS NOT NULL
        )
        WHERE company_id IN (SELECT shopify_company_id FROM b2b_accounts WHERE org_id IS NOT NULL)
    """)
    db.commit()
    return inserted, updated


def print_summary(db):
    total = db.execute("SELECT COUNT(*) FROM b2b_accounts").fetchone()[0]
    with_orders = db.execute("SELECT COUNT(*) FROM b2b_accounts WHERE orders_count > 0").fetchone()[0]
    matched = db.execute("SELECT COUNT(*) FROM b2b_accounts WHERE org_id IS NOT NULL").fetchone()[0]
    top = db.execute("""
        SELECT b.name, b.total_spent_gbp, b.orders_count, b.country_code,
               o.name as org_name, b.match_score
        FROM b2b_accounts b
        LEFT JOIN organisations o ON b.org_id = o.id
        WHERE b.orders_count > 0
        ORDER BY b.total_spent_gbp DESC
        LIMIT 20
    """).fetchall()

    print(f"\nB2B Accounts: {total} total, {with_orders} with orders, {matched} matched to orgs")
    print(f"\nTop 20 accounts by spend:")
    for r in top:
        tag = f" → [{r['org_name']}] ({r['match_score']:.0%})" if r['org_name'] else ""
        print(f"  £{r['total_spent_gbp']:>10,.0f}  {r['orders_count']:>3} orders  [{r['country_code']}]  {r['name']}{tag}")


if __name__ == '__main__':
    # Load all company data from the three JSON files we fetched
    tool_dir = os.path.expanduser(
        '~/.claude/projects/-Users-christopherhammond-Downloads-manage2sail/'
        '76bec877-04e9-4c5e-b7ab-07fa29d89f00/tool-results'
    )

    # Build inline P3 data (fetched directly — too large for file)
    P3_EDGES = json.loads(open(os.path.join(os.path.dirname(__file__),
                                            '../sources/b2b_p3.json')).read()) \
        if os.path.exists(os.path.join(os.path.dirname(__file__), '../sources/b2b_p3.json')) \
        else []

    edges = []
    for fname in [
        'mcp-bdf75e96-4352-4be7-9431-4963a3c4443a-graphql_query-1784491655559.txt',
        'mcp-bdf75e96-4352-4be7-9431-4963a3c4443a-graphql_query-1784491698264.txt',
    ]:
        path = os.path.join(tool_dir, fname)
        if os.path.exists(path):
            d = json.load(open(path))
            edges.extend(d['data']['companies']['edges'])

    edges.extend(P3_EDGES)
    print(f"Loaded {len(edges)} raw company edges")

    companies = load_companies(edges)
    print(f"After filtering: {len(companies)} companies")

    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    init_tables(db)

    matched = fuzzy_match(companies, db)
    match_count = sum(1 for _, org_id, _, s in matched if org_id)
    print(f"Fuzzy matched {match_count}/{len(companies)} to orgs (score >= 0.35)")

    ins, upd = upsert_accounts(db, matched)
    print(f"Upserted: {ins} inserted, {upd} updated")

    print_summary(db)
    db.close()
