"""France company enrichment via INSEE SIRENE API.

Completely free, no API key required.
Endpoint: https://recherche-entreprises.api.gouv.fr/search

Pulls: SIREN number, NAF code (industry), employee band, address/postcode.

Usage:
    python3 enrich_france_sirene.py
    python3 enrich_france_sirene.py --dry-run
    python3 enrich_france_sirene.py --limit 20
"""

import sqlite3, os, time, json, argparse, urllib.request, urllib.parse, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
SIRENE_BASE = 'https://recherche-entreprises.api.gouv.fr'

# NAF employee band codes → approximate midpoint
EMPLOYEE_BANDS = {
    'NN': None, '00': 0, '01': 1, '02': 3, '03': 6, '11': 10, '12': 18,
    '21': 35, '22': 75, '31': 150, '32': 375, '41': 750, '42': 1750,
    '51': 3500, '52': 7500, '53': 15000,
}


def sirene_search(name):
    q = urllib.parse.quote(name)
    url = f'{SIRENE_BASE}/search?q={q}&per_page=5'
    req = urllib.request.Request(url, headers={'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
        results = data.get('results', [])
        if not results:
            return None
        top = results[0]
        top_name = top.get('nom_complet', '').lower()
        search_name = name.lower()
        first_word = search_name.split()[0]
        if first_word in top_name or top_name.split()[0] in search_name:
            return top
        return None
    except Exception as e:
        print(f'    sirene error: {e}')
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
        WHERE o.country_code = 'FR'
          AND o.status != 'INACTIVE'
        ORDER BY COALESCE((SELECT opportunity_score FROM opportunities WHERE org_id=o.id), 0) DESC
    """).fetchall()

    if args.limit:
        rows = rows[:args.limit]

    print(f'Processing {len(rows)} French organisations...\n')
    updated = not_found = 0

    for row in rows:
        org_id   = row['id']
        org_name = row['name']
        print(f'  {org_name}...', end=' ')

        company = sirene_search(org_name)
        if not company:
            print('not found')
            not_found += 1
            time.sleep(0.3)
            continue

        siren      = company.get('siren', '')
        ch_name    = company.get('nom_complet', '')
        naf        = company.get('activite_principale', '')
        naf_label  = company.get('libelle_activite_principale', {})
        if isinstance(naf_label, dict):
            naf_label = naf_label.get('naf2008', '') or naf_label.get('naf', '')
        emp_band   = company.get('tranche_effectif_salarie', 'NN')
        employees  = EMPLOYEE_BANDS.get(emp_band)
        postcode   = company.get('siege', {}).get('code_postal', '')
        naf_str    = f'{naf} {naf_label}'.strip()

        emp_str = f'~{employees} employees' if employees else 'employees unknown'
        print(f'found → {ch_name} ({siren}) | {emp_str} | NAF:{naf_str or "—"}')

        if not args.dry_run:
            db.execute("""
                UPDATE organisations
                SET source_notes = COALESCE(source_notes,'') || ' [SIREN:' || ? || ']'
                WHERE id = ? AND (source_notes IS NULL OR source_notes NOT LIKE '%[SIREN:%')
            """, (siren, org_id))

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

            if naf_str:
                db.execute("UPDATE commercial SET sic_description=? WHERE org_id=?", (naf_str, org_id))

        updated += 1
        time.sleep(0.3)

    db.commit()
    db.close()
    print(f'\n── Summary ──')
    print(f'  Matched & updated : {updated}')
    print(f'  Not found on SIRENE: {not_found}')


if __name__ == '__main__':
    main()
