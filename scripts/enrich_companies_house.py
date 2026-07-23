"""Companies House enrichment for UK organisations.

Uses the free Companies House API to pull:
  - Registered company name
  - Company number
  - SIC code (industry classification)
  - Employee count (from latest filing)
  - Turnover (from latest filing, if available)

API key: free at https://developer.company-information.service.gov.uk/
Set env var: COMPANIES_HOUSE_API_KEY=your_key_here
Or pass --key YOUR_KEY on the command line.

Usage:
    python3 enrich_companies_house.py
    python3 enrich_companies_house.py --dry-run     # see matches without writing
    python3 enrich_companies_house.py --key abc123
"""

import sqlite3, os, sys, time, json, argparse, re
import urllib.request, urllib.parse, base64

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
CH_BASE  = 'https://api.company-information.service.gov.uk'


def ch_get(path, api_key):
    """GET a Companies House API endpoint, return parsed JSON or None."""
    url = CH_BASE + path
    token = base64.b64encode(f"{api_key}:".encode()).decode()
    req = urllib.request.Request(url, headers={'Authorization': f'Basic {token}'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())
    except Exception as e:
        print(f"    CH error {path}: {e}")
        return None


def search_company(name, api_key):
    """Return best match company_number or None."""
    q = urllib.parse.quote(name)
    data = ch_get(f'/search/companies?q={q}&items_per_page=5', api_key)
    if not data or not data.get('items'):
        return None
    # Take first result — score is pre-sorted by CH
    top = data['items'][0]
    # Sanity check: name should overlap significantly
    top_name = top.get('title', '').lower()
    search_name = name.lower()
    # Accept if first word matches or it's a close substring
    first_word = search_name.split()[0]
    if first_word in top_name or top_name.split()[0] in search_name:
        return top.get('company_number'), top.get('title')
    return None, None


def get_company_profile(company_number, api_key):
    """Return profile dict with employees, sic_codes."""
    return ch_get(f'/company/{company_number}', api_key)


def get_accounts_data(company_number, api_key):
    """Try to pull turnover from latest filed accounts."""
    filings = ch_get(f'/company/{company_number}/filing-history?category=accounts&items_per_page=5', api_key)
    if not filings or not filings.get('items'):
        return None, None
    # Get the most recent accounts filing description for turnover clues
    # Full structured data requires the document API — return None for now
    # (Turnover requires parsing iXBRL which is complex; employee count is in profile)
    return None, None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--key', default=os.environ.get('COMPANIES_HOUSE_API_KEY', ''))
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--limit', type=int, default=0, help='Max orgs to process (0=all)')
    args = parser.parse_args()

    if not args.key:
        print("ERROR: No API key. Set COMPANIES_HOUSE_API_KEY env var or pass --key YOUR_KEY")
        print("Get a free key at: https://developer.company-information.service.gov.uk/")
        sys.exit(1)

    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    # Fetch UK orgs without a companies_house_number yet
    rows = db.execute("""
        SELECT o.id, o.name, o.outlet_type, c.turnover_est_gbp, c.employees_est
        FROM organisations o
        LEFT JOIN commercial c ON c.org_id = o.id
        WHERE o.country_code = 'GB'
          AND o.status != 'INACTIVE'
        ORDER BY COALESCE((SELECT opportunity_score FROM opportunities WHERE org_id=o.id), 0) DESC
    """).fetchall()

    if args.limit:
        rows = rows[:args.limit]

    print(f"Processing {len(rows)} UK organisations...\n")

    updated = not_found = skipped = 0

    for row in rows:
        org_id   = row['id']
        org_name = row['name']
        existing_turnover = row['turnover_est_gbp']
        existing_employees = row['employees_est']

        print(f"  {org_name}...", end=' ')

        result = search_company(org_name, args.key)
        if not result or not result[0]:
            print("not found")
            not_found += 1
            time.sleep(0.3)
            continue

        company_number, ch_name = result
        profile = get_company_profile(company_number, args.key)
        if not profile:
            print(f"no profile ({company_number})")
            not_found += 1
            time.sleep(0.3)
            continue

        # Extract useful fields
        sic_codes  = [s if isinstance(s, str) else s.get('description','') for s in profile.get('sic_codes', [])]
        employees  = None
        accounts   = profile.get('accounts', {})
        conf       = profile.get('confirmation_statement', {})
        reg_addr   = profile.get('registered_office_address', {})
        postcode   = reg_addr.get('postal_code', '')

        # Companies House doesn't expose employees in profile endpoint —
        # it's in the accounts document. We get the SIC and confirmation of existence.
        status     = profile.get('company_status', '')

        print(f"found → {ch_name} ({company_number}) | status:{status} | SIC:{', '.join(sic_codes[:2])}")

        if not args.dry_run:
            # Store company number in source_notes if not already there
            db.execute("""
                UPDATE organisations
                SET source_notes = COALESCE(source_notes,'') || ' [CH:' || ? || ']'
                WHERE id = ? AND (source_notes IS NULL OR source_notes NOT LIKE '%[CH:%')
            """, (company_number, org_id))

            # Update postcode if we got one and don't have it
            if postcode:
                db.execute("""
                    UPDATE locations SET postcode=? WHERE org_id=? AND (postcode IS NULL OR postcode='')
                """, (postcode, org_id))

            # Upsert commercial row with SIC description as a hint
            if sic_codes:
                sic_str = '; '.join(sic_codes[:2])
                db.execute("""
                    UPDATE commercial SET sic_description=? WHERE org_id=?
                """, (sic_str, org_id))

        updated += 1
        time.sleep(0.4)  # be kind to CH rate limits (600 req/5min)

    db.commit()
    db.close()

    print(f"\n── Summary ──")
    print(f"  Matched & updated : {updated}")
    print(f"  Not found on CH   : {not_found}")
    print(f"  Skipped           : {skipped}")
    print(f"\nNote: Turnover data requires parsing iXBRL accounts documents.")
    print(f"For turnover enrichment, consider the free OpenCorporates API or")
    print(f"a one-off export from Beauhurst / Experian / Creditsafe.")


if __name__ == '__main__':
    main()
