"""Sweden company enrichment via Bolagsverket open data + allabolag.se scraping.

No API key required. Uses the Swedish Companies Registration Office open search.

Usage:
    python3 enrich_sweden_bolagsverket.py
    python3 enrich_sweden_bolagsverket.py --dry-run
    python3 enrich_sweden_bolagsverket.py --limit 20
"""

import sqlite3, os, time, json, argparse, urllib.request, urllib.parse, uuid, re

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')


def search_sweden(name):
    """Search via Bolagsverket open API."""
    q = urllib.parse.quote(name)
    url = f'https://webbservices.bolagsverket.se/foretag/v1/foretagsinformation?foretagsnamn={q}&maxAntal=5'
    req = urllib.request.Request(
        url,
        headers={
            'Accept': 'application/json',
            'User-Agent': 'Atlas/1.0 (internal; chris@grouphammond.com)'
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
        items = data if isinstance(data, list) else data.get('foretagsinformation', [])
        if not items:
            return None
        top = items[0]
        top_name = top.get('foretagsnamn', '').lower()
        if name.lower().split()[0] in top_name:
            return top
        return None
    except Exception:
        # Fallback: try allabolag.se search (HTML scrape for org number)
        return search_allabolag(name)


def search_allabolag(name):
    """Fallback: scrape allabolag.se for basic company info."""
    q = urllib.parse.quote(name)
    url = f'https://www.allabolag.se/what/{q}'
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': 'Mozilla/5.0 (compatible; Atlas/1.0)',
            'Accept': 'text/html'
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            html = r.read().decode('utf-8', errors='ignore')

        # Extract first company result — look for org number pattern (NNNNNN-NNNN)
        org_match = re.search(r'(\d{6}-\d{4})', html)
        name_match = re.search(r'<h\d[^>]*class="[^"]*company[^"]*"[^>]*>([^<]+)<', html, re.I)
        if not org_match:
            return None
        return {
            'foretagsnamn': name_match.group(1).strip() if name_match else name,
            'organisationsnummer': org_match.group(1),
            '_source': 'allabolag'
        }
    except Exception:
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
        WHERE o.country_code = 'SE'
          AND o.status != 'INACTIVE'
        ORDER BY COALESCE((SELECT opportunity_score FROM opportunities WHERE org_id=o.id), 0) DESC
    """).fetchall()

    if args.limit:
        rows = rows[:args.limit]

    print(f'Processing {len(rows)} Swedish organisations...\n')
    updated = not_found = 0

    for row in rows:
        org_id   = row['id']
        org_name = row['name']
        print(f'  {org_name}...', end=' ', flush=True)

        company = search_sweden(org_name)
        if not company:
            print('not found')
            not_found += 1
            time.sleep(0.4)
            continue

        org_number = company.get('organisationsnummer', '')
        ch_name    = company.get('foretagsnamn', '')
        source     = company.get('_source', 'bolagsverket')

        print(f'found → {ch_name} ({org_number}) [{source}]')

        if not args.dry_run and org_number:
            db.execute("""
                UPDATE organisations
                SET source_notes = COALESCE(source_notes,'') || ' [SE:' || ? || ']'
                WHERE id = ? AND (source_notes IS NULL OR source_notes NOT LIKE '%[SE:%')
            """, (org_number, org_id))

        updated += 1
        time.sleep(0.5)

    db.commit()
    db.close()
    print(f'\n── Summary ──')
    print(f'  Matched & updated : {updated}')
    print(f'  Not found         : {not_found}')


if __name__ == '__main__':
    main()
