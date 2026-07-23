"""
1. Remove monobrand own-label companies and COMPETITOR reference records.
2. Populate brand_stocking for international prospects where brands are known.
"""
import sqlite3, os, uuid

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# ── Monobrands / own-label companies to delete ────────────────────────────────
MONOBRANDS = [
    # Own-brand fashion — not stockists
    'Reiss', 'Castore', 'Sunspel', 'Boden', 'Folk', 'Crew Clothing',
    'The Idle Man',
    # COMPETITOR reference records (useful in strategy docs, not as prospects)
    'Arc\'teryx UK', 'Douglas Gill (Gill Marine)', 'Gill Marine',
    'Helly Hansen Crew Clothing (competitor reference)',
    'Musto', 'North Sails (UK)', 'Rooster Sailing', 'Slam',
]

# ── Brand stocking intel (name → [brands]) ────────────────────────────────────
# Derived from source_notes already in the DB
BRAND_INTEL = {
    # NL
    'Vrolijk Watersport':      ['Musto', 'Helly Hansen', 'Gill', 'Dubarry', 'Sebago'],
    'Dekker Watersport':       ['Musto', 'Helly Hansen', 'Gill'],
    'Maritiem Watersport':     ['Musto', 'Helly Hansen', 'Gill'],
    'Vreeken':                 ['Musto', 'Helly Hansen', 'Gill', 'Dubarry'],
    'De Jong Watersport':      ['Helly Hansen', 'Musto', 'Gill'],
    'Joosten Watersport':      ['Musto', 'Helly Hansen', 'Gill', 'Dubarry', 'Armor Lux'],
    'Sailcenter':              ['Zhik', 'Gill', 'Musto'],
    'SailSupply':              ['Musto', 'Helly Hansen', 'Gill'],
    'Watersportsonline':       ['Helly Hansen', 'Musto', 'Magic Marine'],
    'Watersports Outlet NL':   ['Musto', 'Gill', 'Helly Hansen'],
    'Sailspecials':            ['Musto', 'Helly Hansen', 'Gill'],
    'Bever':                   ['Helly Hansen'],
    # DE
    'SVB Spezialversand GmbH': ['Musto', 'Helly Hansen', 'Gill', 'Zhik'],
    'SVB Filiale Kiel':        ['Musto', 'Helly Hansen', 'Gill', 'Zhik'],
    'FOR-SAIL.de':             ['Gill', 'Musto', 'Zhik'],
    'AquaEquip.de':            ['Musto', 'Helly Hansen', 'Gill'],
    'Hanseheld.de':            ['Musto', 'Helly Hansen', 'Gill'],
    # FR
    'Picksea':                 ['Musto', 'Helly Hansen', 'Gill', 'Slam', 'Zhik', 'Guy Cotten', 'Magic Marine'],
    'Nautisports':             ['Helly Hansen', 'Musto', 'Gill', 'Zhik', 'Dubarry', 'Guy Cotten'],
    'Accastillage Diffusion (AD Nautic)': ['Helly Hansen', 'Gill', 'Guy Cotten'],
    'Uship':                   ['Helly Hansen', 'Gill', 'Musto'],
    # ES
    'Velas y Motores':         ['Musto', 'Gill'],
    'Mallorca Clothing Company': ['Musto', 'Helly Hansen', 'Slam', 'Henri Lloyd'],
    'Nautic Palma':            ['Musto', 'Helly Hansen', 'Gill'],
    'Base Náutica':            ['Helly Hansen', 'Musto'],
    'Salinas Náutica':         ['Helly Hansen', 'Gill'],
    # IE
    'Union Chandlery':         ['Helly Hansen', 'Gill', 'Typhoon', 'Henri Lloyd'],
    'CH Marine':               ['Musto', 'Zhik', 'Gill', 'Rooster'],
    'Viking Marine':           ['Helly Hansen', 'Gill', 'Musto', 'Henri Lloyd'],
    # MT
    'RLR Yachting':            ['Musto', 'Slam', 'Marinepool', 'Zhik'],
    # AU
    'Anaconda':                ['Helly Hansen'],
    'Whitworths Marine (AU)':  ['Musto', 'Helly Hansen', 'Gill'],
    'Whitworths Marine and Leisure': ['Musto', 'Helly Hansen', 'Gill'],
    # CA
    'SAIL Outdoors':           ['Musto', 'Helly Hansen'],
    'Fogh Marine':             ['Musto', 'Helly Hansen', 'Gill', 'Zhik'],
    # US
    'Landfall Navigation':     ['Musto', 'Helly Hansen'],
    'Fisheries Supply':        ['Musto', 'Helly Hansen'],
    'Defender Marine':         ['Musto', 'Helly Hansen', 'Gill'],
    'Bacon Sails & Marine Supply': ['Musto', 'Helly Hansen', 'Gill'],
    # FI
    'Captain\'s Shop':         ['Gill'],
    'Marinea':                 ['Helly Hansen', 'Gill', 'Musto'],
    # PL
    'Centrum Jachtingu':       ['Helly Hansen', 'Henri Lloyd', 'Gill'],
    # LV
    'Regate':                  ['Helly Hansen', 'Gill'],
    # BE
    'AS Adventure':            ['Helly Hansen'],
    # PT
    'Atlantec Nautica':        ['Helly Hansen', 'Musto'],
    'Nautiber':                ['Helly Hansen', 'Musto', 'Gill'],
    # HR
    'Đardin Sport':            ['Musto', 'Helly Hansen', 'Gill'],
    # GR
    'Nautilus Yacht Equipment': ['Henri Lloyd', 'Helly Hansen', 'Gill', 'Musto'],
    # NO
    'Buster Marine':           ['Helly Hansen', 'Gill', 'Musto'],
    'Maritim Marin':           ['Helly Hansen', 'Gill', 'Musto'],
    # DK
    'Danboat':                 ['Helly Hansen', 'Gill', 'Musto'],
    'LJ Marine':               ['Helly Hansen', 'Gill'],
    # SE
    'Maritimus Sweden':        ['Helly Hansen', 'Gill', 'Musto'],
    'Marinshopen':             ['Helly Hansen', 'Gill'],
}


def main():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    # ── 1. Delete monobrands + cascade ───────────────────────────────────────
    deleted = 0
    for name in MONOBRANDS:
        row = db.execute("SELECT id FROM organisations WHERE LOWER(name)=LOWER(?)", (name,)).fetchone()
        if not row:
            print(f"  not found (already gone?): {name}")
            continue
        oid = row['id']
        for tbl in ('locations','opportunities','commercial','brand_stocking',
                    'contacts','digital','sources'):
            db.execute(f"DELETE FROM {tbl} WHERE org_id=?", (oid,))
        db.execute("DELETE FROM relationships WHERE from_entity_id=? OR to_entity_id=?", (oid, oid))
        db.execute("DELETE FROM organisations WHERE id=?", (oid,))
        deleted += 1
        print(f"  deleted: {name}")

    print(f"\n{deleted} monobrands/competitors removed.")

    # ── 2. Insert brand_stocking where missing ────────────────────────────────
    inserted = skipped = 0
    for org_name, brands in BRAND_INTEL.items():
        org = db.execute("SELECT id FROM organisations WHERE LOWER(name)=LOWER(?)", (org_name,)).fetchone()
        if not org:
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
                ('atlas_BS_' + uuid.uuid4().hex[:6].upper(), oid, brand, 'MEDIUM', 'Source notes Jul 2026')
            )
            inserted += 1

    print(f"{inserted} brand_stocking rows inserted, {skipped} already existed.")
    db.commit()
    db.close()


if __name__ == '__main__':
    main()
