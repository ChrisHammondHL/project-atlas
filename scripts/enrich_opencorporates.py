"""OpenCorporates enrichment — fallback for SE, DE, NL, FR, US, AU, and others.

Free tier: 500 requests/month without a key; register free for 10k/month.
Covers 140+ jurisdictions via a single API.

Set env var (optional): OPENCORPORATES_API_TOKEN=your_token
Or pass --token YOUR_TOKEN

Usage:
    python3 enrich_opencorporates.py --country SE
    python3 enrich_opencorporates.py --country DE --limit 50
    python3 enrich_opencorporates.py --country US --dry-run

Supported country codes: SE, DE, NL, FR, US, AU, CA, IT, ES, BE, FI, PL, etc.
"""

import sqlite3, os, sys, time, json, argparse, urllib.request, urllib.parse, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
OC_BASE  = 'https://api.opencorporates.com/v0.4'

# Map our country codes to OpenCorporates jurisdiction codes
JURISDICTION_MAP = {
    'DK': 'dk',
    'SE': 'se',
    'DE': 'de',
    'NL': 'nl',
    'FR': 'fr',
    'US': 'us_de',   # Delaware as default; OC covers all US states
    'AU': 'au',
    'CA': 'ca',
    'IT': 'it',
    'ES': 'es',
    'BE': 'be',
    'FI': 'fi',
    'PL': 'pl',
    'HR': 'hr',
    'GR': 'gr',
    'PT': 'pt',
    'CH': 'ch',
    'IE': 'ie',
    'MT': 'mt',
    'NZ': 'nz',
}


def oc_search(name, jurisdiction, token=None):
    """Search OpenCorporates for a company."""
    q = urllib.parse.quote(name)
    url = f'{OC_BASE}/companies/search?q={q}&jurisdiction_code={jurisdiction}&per_page=5'
    if token:
        url += f'&api_token={token}'
    req = urllib.request.Request(url, headers={'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
        companies = data.get('results', {}).get('companies', [])
        if not companies:
            return None
        top = companies[0].get('company', {})
        top_name = top.get('name', '').lower()
        search_name = name.lower()
        first_word = search_name.split()[0]
        if first_word in top_name or top_name.split()[0] in search_name:
            return top
        return None
    except Exception as e:
        print(f'    oc error: {e}')
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--country', required=True, help='Country code e.g. SE, DE, NL, FR, US')
    parser.add_argument('--token', default=os.environ.get('OPENCORPORATES_API_TOKEN', ''))
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()

    cc = args.country.upper()
    jurisdiction = JURISDICTION_MAP.get(cc)
    if not jurisdiction:
        print(f'No jurisdiction mapping for {cc}. Add it to JURISDICTION_MAP.')
        sys.exit(1)

    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    rows = db.execute("""
        SELECT o.id, o.name, o.outlet_type, c.employees_est, c.turnover_est_gbp
        FROM organisations o
        LEFT JOIN commercial c ON c.org_id = o.id
        WHERE o.country_code = ?
          AND o.status != 'INACTIVE'
        ORDER BY COALESCE((SELECT opportunity_score FROM opportunities WHERE org_id=o.id), 0) DESC
    """, (cc,)).fetchall()

    if args.limit:
        rows = rows[:args.limit]

    print(f'Processing {len(rows)} {cc} organisations via OpenCorporates ({jurisdiction})...\n')

    updated = not_found = 0

    for row in rows:
        org_id   = row['id']
        org_name = row['name']

        print(f'  {org_name}...', end=' ')

        company = oc_search(org_name, jurisdiction, args.token)
        if not company:
            print('not found')
            not_found += 1
            time.sleep(0.5)
            continue

        oc_number  = company.get('company_number', '')
        ch_name    = company.get('name', '')
        status     = company.get('current_status', '') or company.get('company_type', '')
        inactive   = company.get('inactive', False)
        reg_addr   = company.get('registered_address', {}) or {}
        postcode   = reg_addr.get('postal_code', '') if isinstance(reg_addr, dict) else ''

        status_str = 'INACTIVE' if inactive else 'active'
        print(f'found → {ch_name} ({oc_number}) | {status_str} | {status}')

        if not args.dry_run:
            db.execute("""
                UPDATE organisations
                SET source_notes = COALESCE(source_notes,'') || ' [OC:' || ? || ']'
                WHERE id = ? AND (source_notes IS NULL OR source_notes NOT LIKE '%[OC:%')
            """, (oc_number, org_id))

            if postcode:
                db.execute("""
                    UPDATE locations SET postcode=? WHERE org_id=? AND (postcode IS NULL OR postcode='')
                """, (postcode, org_id))

            # Flag inactive companies for review
            if inactive:
                db.execute("""
                    UPDATE organisations SET status='REVIEW' WHERE id=?
                """, (org_id,))
                print(f'    *** flagged INACTIVE — may need removing')

        updated += 1
        time.sleep(0.6)  # conservative — free tier is limited

    db.commit()
    db.close()

    print(f'\n── Summary ──')
    print(f'  Matched & updated : {updated}')
    print(f'  Not found on OC   : {not_found}')
    print(f'\nNote: free tier = 500 req/month. Register at opencorporates.com for 10k/month free.')


if __name__ == '__main__':
    main()
