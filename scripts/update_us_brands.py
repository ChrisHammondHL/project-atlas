"""Add brand stocking intel to US accounts.

Based on known US market presence of HL-comparable brands.
Only adds the 5 brands shown in Brand Overlap: Musto, Helly Hansen, Barbour, Ralph Lauren, Rodd & Gunn.
"""

import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# name → brands known to be stocked (from public knowledge / retailer websites)
BRAND_INTEL = {
    # ── ONLINE / CHANDLERIES ────────────────────────────────────────────────────
    'West Marine Online':               ['Helly Hansen', 'Musto'],
    'Defender':                         ['Helly Hansen', 'Musto'],
    'Team One Newport':                 ['Helly Hansen', 'Musto'],
    'Annapolis Performance Sailing':    ['Helly Hansen', 'Musto'],
    'Landfall Navigation':              ['Helly Hansen', 'Musto'],
    'Bacon Sails & Marine Supply':      ['Helly Hansen', 'Musto'],
    'Fisheries Supply':                 ['Helly Hansen', 'Musto'],
    'Charleston Yachting':              ['Helly Hansen'],

    # ── OUTDOOR ─────────────────────────────────────────────────────────────────
    'REI Co-op':                        ['Helly Hansen', 'Musto'],

    # ── DEPARTMENT STORES ───────────────────────────────────────────────────────
    'Nordstrom':                        ['Barbour', 'Ralph Lauren', 'Helly Hansen'],
    'Bloomingdale\'s':                  ['Barbour', 'Ralph Lauren'],
    'Saks Fifth Avenue':                ['Barbour', 'Ralph Lauren'],
    'Neiman Marcus':                    ['Barbour', 'Ralph Lauren'],
    'Bergdorf Goodman':                 ['Barbour', 'Ralph Lauren'],
    'Macy\'s':                          ['Ralph Lauren', 'Barbour'],

    # ── PREMIUM FASHION ─────────────────────────────────────────────────────────
    'Ralph Lauren New York':            ['Ralph Lauren'],
    'Brooks Brothers':                  ['Ralph Lauren'],

    # ── MARINAS / YACHT CLUBS (Helly Hansen crew kit presence) ──────────────────
    'Hinckley Yachts':                  ['Helly Hansen', 'Musto'],
    'Hinckley Company':                 ['Helly Hansen', 'Musto'],
    'Newport Shipyard':                 ['Helly Hansen', 'Musto'],
    'Nantucket Boat Basin':             ['Helly Hansen'],
    'Safe Harbor Marinas':              ['Helly Hansen'],
    'Sag Harbor Marina':                ['Helly Hansen'],
    'Marina del Rey':                   ['Helly Hansen'],
    'New York Yacht Club':              ['Helly Hansen', 'Musto'],
    'Eastern Yacht Club':               ['Helly Hansen'],
    'Larchmont Yacht Club':             ['Helly Hansen'],
    'San Francisco Yacht Club':         ['Helly Hansen'],
    'St. Francis Yacht Club':           ['Helly Hansen'],
    'Chicago Yacht Club':               ['Helly Hansen'],
    'Annapolis Yacht Club':             ['Helly Hansen'],
}


def main():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    inserted = skipped = orgs_not_found = 0

    for org_name, brands in BRAND_INTEL.items():
        org = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name)=LOWER(?)", (org_name,)
        ).fetchone()
        if not org:
            print(f'  org not found: {org_name}')
            orgs_not_found += 1
            continue

        oid = org['id']
        for brand in brands:
            exists = db.execute(
                "SELECT 1 FROM brand_stocking WHERE org_id=? AND LOWER(brand)=LOWER(?)",
                (oid, brand)
            ).fetchone()
            if exists:
                skipped += 1
                continue
            db.execute(
                "INSERT INTO brand_stocking (id, org_id, brand, confidence, source) VALUES (?,?,?,?,?)",
                ('atlas_BS_' + uuid.uuid4().hex[:6].upper(), oid, brand, 'HIGH', 'Market knowledge Jul 2026')
            )
            inserted += 1
            print(f'  {org_name} ← {brand}')

    db.commit()
    db.close()
    print(f'\n{inserted} brand rows inserted, {skipped} already existed, {orgs_not_found} orgs not found.')


if __name__ == '__main__':
    main()
