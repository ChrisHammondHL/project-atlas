"""Denmark company enrichment via CVR Register (cvrapi.dk).

Completely free, no API key required.
Pulls: CVR number, employees, industry code, address, company type.

Usage:
    python3 enrich_denmark_cvr.py
    python3 enrich_denmark_cvr.py --dry-run
    python3 enrich_denmark_cvr.py --limit 50
"""

import sqlite3, os, sys, time, json, argparse, urllib.request, urllib.parse, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
CVR_BASE = 'https://cvrapi.dk/api'


def cvr_search(name):
    """Search for a Danish company by name."""
    q = urllib.parse.quote(name)
    url = f'{CVR_BASE}?search={q}&country=dk'
    req = urllib.request.Request(
        url,
        headers={
            'Accept': 'application/json',
            'User-Agent': 'ProjectAtlas/1.0 (internal enrichment tool; chris@grouphammond.com)'
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
        if isinstance(data, list):
            data = data[0] if data else None
        if not data or 'error' in data:
            return None
        return data
    except Exception as e:
        print(f'    cvr error: {e}')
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
        SELECT o.id, o.name, o.outlet_type, c.employees_est, c.turnover_est_gbp
        FROM organisations o
        LEFT JOIN commercial c ON c.org_id = o.id
        WHERE o.country_code = 'DK'
          AND o.status != 'INACTIVE'
        ORDER BY COALESCE((SELECT opportunity_score FROM opportunities WHERE org_id=o.id), 0) DESC
    """).fetchall()

    if args.limit:
        rows = rows[:args.limit]

    print(f'Processing {len(rows)} Danish organisations...\n')

    updated = not_found = 0

    for row in rows:
        org_id   = row['id']
        org_name = row['name']

        print(f'  {org_name}...', end=' ')

        company = cvr_search(org_name)
        if not company:
            print('not found')
            not_found += 1
            time.sleep(0.5)
            continue

        cvr_number = str(company.get('vat', ''))
        ch_name    = company.get('name', '')
        employees  = company.get('employees')
        industry   = company.get('industrycode', '')
        industry_desc = company.get('industrydesc', '')
        postcode   = str(company.get('zipcode', ''))
        city       = company.get('city', '')
        nace_str   = f'{industry} {industry_desc}'.strip() if industry else industry_desc

        emp_str = f'{employees} employees' if employees else 'employees unknown'
        print(f'found → {ch_name} (CVR:{cvr_number}) | {emp_str} | {nace_str or "—"}')

        if not args.dry_run:
            db.execute("""
                UPDATE organisations
                SET source_notes = COALESCE(source_notes,'') || ' [CVR:' || ? || ']'
                WHERE id = ? AND (source_notes IS NULL OR source_notes NOT LIKE '%[CVR:%')
            """, (cvr_number, org_id))

            if postcode:
                db.execute("""
                    UPDATE locations SET postcode=? WHERE org_id=? AND (postcode IS NULL OR postcode='')
                """, (postcode, org_id))

            if employees is not None and not row['employees_est']:
                exists = db.execute("SELECT 1 FROM commercial WHERE org_id=?", (org_id,)).fetchone()
                if exists:
                    db.execute("UPDATE commercial SET employees_est=? WHERE org_id=?", (employees, org_id))
                else:
                    db.execute(
                        "INSERT INTO commercial (id, org_id, employees_est) VALUES (?,?,?)",
                        ('atlas_COM_' + uuid.uuid4().hex[:6].upper(), org_id, employees)
                    )

            if nace_str:
                db.execute("UPDATE commercial SET sic_description=? WHERE org_id=?", (nace_str, org_id))

        updated += 1
        time.sleep(0.5)  # CVR asks for reasonable rate limiting

    db.commit()
    db.close()

    print(f'\n── Summary ──')
    print(f'  Matched & updated : {updated}')
    print(f'  Not found on CVR  : {not_found}')


if __name__ == '__main__':
    main()
