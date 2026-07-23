"""Norway company enrichment via Brønnøysund Register (brreg.no).

Completely free, no API key required.
Pulls: org number, employees, NACE code, municipality, registered address.

Usage:
    python3 enrich_norway_brreg.py
    python3 enrich_norway_brreg.py --dry-run
    python3 enrich_norway_brreg.py --limit 50
"""

import sqlite3, os, sys, time, json, argparse, urllib.request, urllib.parse

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
BRREG_BASE = 'https://data.brreg.no/enhetsregisteret/api'


def brreg_search(name):
    """Search for a company by name, return best match or None."""
    q = urllib.parse.quote(name)
    url = f'{BRREG_BASE}/enheter?navn={q}&size=5'
    req = urllib.request.Request(url, headers={'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
        items = data.get('_embedded', {}).get('enheter', [])
        if not items:
            return None
        # Take first result — brreg sorts by relevance
        top = items[0]
        top_name = top.get('navn', '').lower()
        search_name = name.lower()
        # Accept if reasonable overlap
        first_word = search_name.split()[0]
        if first_word in top_name or top_name.split()[0] in search_name:
            return top
        return None
    except Exception as e:
        print(f'    brreg error: {e}')
        return None


def parse_employees(company):
    """Extract employee count from brreg record."""
    # antallAnsatte is directly on the entity
    return company.get('antallAnsatte')


def parse_nace(company):
    """Extract NACE codes as a string."""
    nace = company.get('naeringskode1', {})
    if nace:
        return f"{nace.get('kode','')} {nace.get('beskrivelse','')}".strip()
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()

    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    rows = db.execute("""
        SELECT o.id, o.name, o.outlet_type, c.employees_est, c.turnover_est_gbp
        FROM organisations o
        LEFT JOIN commercial c ON c.org_id = o.id
        WHERE o.country_code = 'NO'
          AND o.status != 'INACTIVE'
        ORDER BY COALESCE((SELECT opportunity_score FROM opportunities WHERE org_id=o.id), 0) DESC
    """).fetchall()

    if args.limit:
        rows = rows[:args.limit]

    print(f'Processing {len(rows)} Norwegian organisations...\n')

    updated = not_found = 0

    for row in rows:
        org_id   = row['id']
        org_name = row['name']

        print(f'  {org_name}...', end=' ')

        company = brreg_search(org_name)
        if not company:
            print('not found')
            not_found += 1
            time.sleep(0.3)
            continue

        org_number = company.get('organisasjonsnummer', '')
        ch_name    = company.get('navn', '')
        status     = company.get('konkurs') and 'BANKRUPT' or company.get('underAvvikling') and 'WINDING_UP' or 'active'
        employees  = parse_employees(company)
        nace       = parse_nace(company)
        postcode   = company.get('forretningsadresse', {}).get('postnummer', '')
        municipality = company.get('forretningsadresse', {}).get('kommune', '')

        emp_str = f'{employees} employees' if employees else 'employees unknown'
        print(f'found → {ch_name} ({org_number}) | {emp_str} | NACE:{nace or "—"}')

        if not args.dry_run:
            # Store org number
            db.execute("""
                UPDATE organisations
                SET source_notes = COALESCE(source_notes,'') || ' [BRREG:' || ? || ']'
                WHERE id = ? AND (source_notes IS NULL OR source_notes NOT LIKE '%[BRREG:%')
            """, (org_number, org_id))

            # Update postcode
            if postcode:
                db.execute("""
                    UPDATE locations SET postcode=? WHERE org_id=? AND (postcode IS NULL OR postcode='')
                """, (postcode, org_id))

            # Update employees if we got a real number and don't have one
            if employees is not None and not row['employees_est']:
                # Ensure commercial row exists
                exists = db.execute("SELECT 1 FROM commercial WHERE org_id=?", (org_id,)).fetchone()
                if exists:
                    db.execute("UPDATE commercial SET employees_est=? WHERE org_id=?", (employees, org_id))
                else:
                    import uuid
                    db.execute(
                        "INSERT INTO commercial (id, org_id, employees_est) VALUES (?,?,?)",
                        ('atlas_COM_' + uuid.uuid4().hex[:6].upper(), org_id, employees)
                    )

            # Store NACE
            if nace:
                db.execute("UPDATE commercial SET sic_description=? WHERE org_id=?", (nace, org_id))

        updated += 1
        time.sleep(0.35)

    db.commit()
    db.close()

    print(f'\n── Summary ──')
    print(f'  Matched & updated : {updated}')
    print(f'  Not found on brreg: {not_found}')


if __name__ == '__main__':
    main()
