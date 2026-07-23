"""Netherlands company enrichment via KVK (Chamber of Commerce) open search.

Uses the public KVK zoeken.kvk.nl search — no API key required for basic lookup.

Usage:
    python3 enrich_netherlands_kvk.py
    python3 enrich_netherlands_kvk.py --dry-run
"""

import sqlite3, os, time, json, argparse, urllib.request, urllib.parse, uuid, re

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')


def search_kvk(name):
    """Search KVK via their public API endpoint."""
    q = urllib.parse.quote(name)
    url = f'https://zoeken.kvk.nl/Address.aspx/SearchOpening?q={q}'
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': 'Mozilla/5.0 (compatible; Atlas/1.0)',
            'Accept': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            raw = r.read().decode('utf-8', errors='ignore')
        data = json.loads(raw)
        items = data.get('d', {}).get('items', []) if isinstance(data.get('d'), dict) else []
        if not items:
            return None
        top = items[0]
        top_name = top.get('name', '').lower()
        if name.lower().split()[0] in top_name:
            return top
        return None
    except Exception as e:
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()

    db = sqlite3.connect(DB_PATH, timeout=30)
    db.execute("PRAGMA journal_mode=WAL")
    db.row_factory = sqlite3.Row

    rows = db.execute("""
        SELECT o.id, o.name, o.outlet_type, c.employees_est
        FROM organisations o
        LEFT JOIN commercial c ON c.org_id = o.id
        WHERE o.country_code = 'NL'
          AND o.status != 'INACTIVE'
        ORDER BY COALESCE((SELECT opportunity_score FROM opportunities WHERE org_id=o.id), 0) DESC
    """).fetchall()

    if args.limit:
        rows = rows[:args.limit]

    print(f'Processing {len(rows)} Dutch organisations...\n')
    updated = not_found = 0

    for row in rows:
        org_id   = row['id']
        org_name = row['name']
        print(f'  {org_name}...', end=' ', flush=True)

        company = search_kvk(org_name)
        if not company:
            print('not found')
            not_found += 1
            time.sleep(0.4)
            continue

        kvk_number = company.get('kvkNumber', '') or company.get('dossierNumber', '')
        ch_name    = company.get('name', '') or company.get('tradeName', '')
        city       = company.get('city', '')

        print(f'found → {ch_name} (KVK:{kvk_number}) | {city}')

        if not args.dry_run and kvk_number:
            db.execute("""
                UPDATE organisations
                SET source_notes = COALESCE(source_notes,'') || ' [KVK:' || ? || ']'
                WHERE id = ? AND (source_notes IS NULL OR source_notes NOT LIKE '%[KVK:%')
            """, (kvk_number, org_id))

        updated += 1
        time.sleep(0.5)

    db.commit()
    db.close()
    print(f'\n── Summary ──')
    print(f'  Matched & updated : {updated}')
    print(f'  Not found         : {not_found}')


if __name__ == '__main__':
    main()
