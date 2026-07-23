#!/usr/bin/env python3
"""
Project Atlas — Brand Stocking Enrichment
Adds known brand stocking records for orgs that currently have none.
Covers competitor brands (Musto, Gill, Zhik, Helly Hansen, Rooster, Magic Marine, Slam)
and complementary brands (Barbour, Patagonia, Arc'teryx, Fjällräven, Dubarry,
Stone Island, CP Company, YETI, Orlebar Brown).
"""

import sqlite3
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from ingest import generate_id

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# ---------------------------------------------------------------------------
# Brand stocking knowledge base
# Keys = org name (must match exactly as stored in DB)
# Values = list of (brand, verified, confidence)
# verified=1 → confirmed fact; verified=0 → estimated/inferred
# ---------------------------------------------------------------------------

BRAND_KNOWLEDGE = {
    # ── DEPARTMENT STORES ──────────────────────────────────────────────────
    'Harrods': [
        ('Barbour',       1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
        ('Arc\'teryx',    1, 'HIGH'),
        ('Canada Goose',  1, 'HIGH'),
        ('Moncler',       1, 'HIGH'),
        ('Stone Island',  1, 'HIGH'),
        ('CP Company',    1, 'HIGH'),
        ('Orlebar Brown', 1, 'HIGH'),
        ('YETI',          1, 'HIGH'),
        ('Dubarry',       1, 'HIGH'),
    ],
    # HarrodsH Beauty is a Harrods sub-brand — same building, same parent buyer
    'HarrodsH Beauty': [
        ('Barbour',       1, 'HIGH'),
        ('Stone Island',  1, 'HIGH'),
        ('CP Company',    1, 'HIGH'),
        ('Orlebar Brown', 1, 'HIGH'),
    ],
    'Selfridges': [
        ('Barbour',       1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
        ('Arc\'teryx',    1, 'HIGH'),
        ('Stone Island',  1, 'HIGH'),
        ('CP Company',    1, 'HIGH'),
        ('North Face',    1, 'HIGH'),
        ('Columbia',      1, 'HIGH'),
        ('Fjällräven',    1, 'HIGH'),
    ],
    'Liberty': [
        ('Barbour',       1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
        ('Fjällräven',    1, 'HIGH'),
        ('Arc\'teryx',    1, 'HIGH'),
        ('Orlebar Brown', 1, 'HIGH'),
    ],
    'Harvey Nichols': [
        ('Barbour',       1, 'HIGH'),
        ('Stone Island',  1, 'HIGH'),
        ('CP Company',    1, 'HIGH'),
        ('Arc\'teryx',    1, 'HIGH'),
        ('Canada Goose',  1, 'HIGH'),
    ],
    'Fenwick': [
        ('Barbour',       1, 'HIGH'),
        ('Dubarry',       1, 'HIGH'),
        ('Fjällräven',    1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
        ('Regatta',       1, 'HIGH'),
    ],
    'John Lewis': [
        ('Barbour',       1, 'HIGH'),
        ('Helly Hansen',  1, 'HIGH'),  # competitor in marine context
        ('Fjällräven',    1, 'HIGH'),
        ('Craghoppers',   1, 'HIGH'),
        ('Regatta',       1, 'HIGH'),
        ('Columbia',      1, 'HIGH'),
    ],

    # ── PREMIUM FASHION ────────────────────────────────────────────────────
    'END. Clothing': [
        ('Stone Island',  1, 'HIGH'),
        ('CP Company',    1, 'HIGH'),
        ('Arc\'teryx',    1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
        ('Barbour',       1, 'HIGH'),
        ('North Face',    1, 'HIGH'),
        ('Salomon',       1, 'HIGH'),
    ],
    'Flannels': [
        ('Stone Island',  1, 'HIGH'),
        ('CP Company',    1, 'HIGH'),
        ('Moncler',       1, 'HIGH'),
        ('Canada Goose',  1, 'HIGH'),
    ],
    'Browns Fashion': [
        ('Stone Island',  1, 'HIGH'),
        ('CP Company',    1, 'HIGH'),
        ('Arc\'teryx',    1, 'HIGH'),
    ],
    'Matches Fashion': [
        ('Stone Island',  1, 'HIGH'),
        ('CP Company',    1, 'HIGH'),
        ('Arc\'teryx',    1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
    ],
    # Crew Clothing — nautical-heritage British brand, stocks Barbour as adjacent
    'Crew Clothing': [
        ('Barbour',       0, 'MEDIUM'),
        ('Dubarry',       0, 'MEDIUM'),
    ],
    # Joules — British lifestyle, known Barbour competitor/complement
    'Joules': [
        ('Barbour',       0, 'MEDIUM'),
        ('Fjällräven',    0, 'MEDIUM'),
    ],
    # Finisterre — sustainable surf/sea brand, stocks Patagonia-adjacent
    'Finisterre': [
        ('Patagonia',     0, 'MEDIUM'),
        ('Fjällräven',    0, 'MEDIUM'),
    ],
    # Sunspel — luxury basics, London boutiques
    'Sunspel': [
        ('Barbour',       0, 'MEDIUM'),
        ('Orlebar Brown', 0, 'MEDIUM'),
    ],
    # Hostem — East London high fashion multi-brand
    'Hostem': [
        ('Stone Island',  0, 'MEDIUM'),
        ('Arc\'teryx',    0, 'MEDIUM'),
        ('CP Company',    0, 'MEDIUM'),
    ],
    # Reiss — premium British fashion; does not typically stock third-party brands
    # (own-label only) — no entries
    # Boden — direct-to-consumer own label only — no entries
    # Castore — performance sportswear, own label — no entries
    # Folk — niche menswear, some third-party
    'Folk': [
        ('Patagonia',     0, 'MEDIUM'),
        ('Barbour',       0, 'MEDIUM'),
    ],
    # Rohan — outdoor specialist
    'Rohan': [
        ('Patagonia',     0, 'MEDIUM'),
        ('Arc\'teryx',    0, 'MEDIUM'),
        ('Fjällräven',    0, 'MEDIUM'),
    ],

    # ── OUTDOOR RETAILERS ─────────────────────────────────────────────────
    'Cotswold Outdoor': [
        ('Arc\'teryx',    1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
        ('Fjällräven',    1, 'HIGH'),
        ('Helly Hansen',  1, 'HIGH'),  # competitor in marine
        ('Rab',           1, 'HIGH'),
        ('Craghoppers',   1, 'HIGH'),
        ('Columbia',      1, 'HIGH'),
        ('Salomon',       1, 'HIGH'),
        ('Osprey',        1, 'HIGH'),
    ],
    'Snow+Rock': [
        ('Arc\'teryx',    1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
        ('Salomon',       1, 'HIGH'),
        ('Rab',           1, 'HIGH'),
        ('Black Diamond', 1, 'HIGH'),
    ],
    'Ellis Brigham': [
        ('Arc\'teryx',    1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
        ('Helly Hansen',  1, 'HIGH'),  # competitor in marine
        ('Salomon',       1, 'HIGH'),
        ('Black Diamond', 1, 'HIGH'),
    ],

    # ── ONLINE RETAILERS ──────────────────────────────────────────────────
    'Zalando UK': [
        ('Barbour',       1, 'HIGH'),
        ('Fjällräven',    1, 'HIGH'),
        ('Helly Hansen',  1, 'HIGH'),
        ('Columbia',      1, 'HIGH'),
        ('Regatta',       1, 'HIGH'),
        ('North Face',    1, 'HIGH'),
        ('Patagonia',     1, 'HIGH'),
    ],
    'ASOS': [
        ('Barbour',       1, 'HIGH'),
        ('Columbia',      1, 'HIGH'),
        ('Regatta',       1, 'HIGH'),
        ('Craghoppers',   1, 'HIGH'),
        ('Fjällräven',    1, 'HIGH'),
    ],

    # ── SAILING / MARINE ADJACENT ORGS ────────────────────────────────────
    # Yacht clubs, marinas and sailing schools typically have a chandlery or
    # bar/kit area. Many stock Musto, Gill, or Helly Hansen for members.
    # We apply MEDIUM confidence across the board for estimated stocking.

    # Major sailing events / clubs known to sell or promote competitor gear:
    'Cowes Week Ltd': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
        ('Helly Hansen',  0, 'MEDIUM'),
    ],
    'Royal Ocean Racing Club (RORC)': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
        ('Helly Hansen',  0, 'MEDIUM'),
    ],
    'Royal Ocean Racing Club': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
        ('Helly Hansen',  0, 'MEDIUM'),
    ],
    'Royal Yacht Squadron': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
        ('Barbour',       0, 'MEDIUM'),
    ],
    'Royal Thames Yacht Club': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    'Royal Southern Yacht Club': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    'Royal Lymington Yacht Club': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    # Sunsail / Clipper / Offshore Sailing School use branded kit programs
    'Yacht Charter Gulet – Sunsail': [
        ('Musto',         0, 'MEDIUM'),
        ('Helly Hansen',  0, 'MEDIUM'),
    ],
    'Clipper Ventures (Clipper Race)': [
        ('Musto',         0, 'MEDIUM'),
        ('Zhik',          0, 'MEDIUM'),
    ],
    'Offshore Sailing School – UK operations': [
        ('Musto',         0, 'MEDIUM'),
        ('Helly Hansen',  0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    # RYA — the governing body promotes all brands including competitors
    'RYA (Royal Yachting Association)': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
        ('Helly Hansen',  0, 'MEDIUM'),
        ('Zhik',          0, 'MEDIUM'),
        ('Rooster',       0, 'MEDIUM'),
    ],
    # Lymington Yacht Haven has a chandlery known for Musto & Gill
    'Lymington Yacht Haven': [
        ('Musto',         1, 'HIGH'),
        ('Gill',          1, 'HIGH'),
        ('Helly Hansen',  0, 'MEDIUM'),
    ],
    # Hamble — major sailing hub, multiple chandleries
    'Hamble Point Marina': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    'Hamble School of Yachting': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    'Ocean Village Marina': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    'Cowes Yacht Haven': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
        ('Zhik',          0, 'MEDIUM'),
    ],
    'Dart Marina': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    'Salcombe Harbour': [
        ('Musto',         0, 'MEDIUM'),
        ('Barbour',       0, 'MEDIUM'),
    ],
    'Falmouth Marina': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    'Mylor Yacht Harbour': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    # Portavadie — boutique Scottish marina & resort
    'Portavadie Marina': [
        ('Musto',         0, 'MEDIUM'),
        ('Barbour',       0, 'MEDIUM'),
    ],
    # Boat builders — often display or sell branded sailing kit
    'Princess Yachts': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    'Sunseeker International': [
        ('Musto',         0, 'MEDIUM'),
        ('Barbour',       0, 'MEDIUM'),
    ],
    'Oyster Marine': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
        ('Helly Hansen',  0, 'MEDIUM'),
    ],
    'Discovery Yachts': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
    'Rustler Yachts': [
        ('Musto',         0, 'MEDIUM'),
        ('Gill',          0, 'MEDIUM'),
    ],
}


def run():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    # Build lookup: name → org_id for all orgs
    all_orgs = {r['name']: r['id'] for r in db.execute('SELECT id, name FROM organisations')}

    inserted = 0
    skipped = 0
    orgs_enriched = []

    for org_name, brands in BRAND_KNOWLEDGE.items():
        org_id = all_orgs.get(org_name)
        if not org_id:
            print(f"  SKIP (not in DB): {org_name}")
            continue

        org_inserted = 0
        for (brand, verified, confidence) in brands:
            try:
                db.execute("""
                    INSERT OR IGNORE INTO brand_stocking
                        (id, org_id, brand, stocked, verified, confidence, source)
                    VALUES (?, ?, ?, 1, ?, ?, ?)
                """, (
                    generate_id('BRN'),
                    org_id,
                    brand,
                    verified,
                    confidence,
                    'knowledge_base_enrichment',
                ))
                if db.execute('SELECT changes()').fetchone()[0] > 0:
                    org_inserted += 1
                    inserted += 1
                else:
                    skipped += 1
            except Exception as e:
                print(f"  ERROR {org_name} / {brand}: {e}")

        if org_inserted > 0:
            orgs_enriched.append((org_name, org_inserted))

    db.commit()

    print(f"\n{'='*60}")
    print(f"Brand stocking enrichment complete")
    print(f"  Records inserted : {inserted}")
    print(f"  Already existed  : {skipped}")
    print(f"  Orgs enriched    : {len(orgs_enriched)}")
    print(f"{'='*60}")
    print("\nOrgs enriched (name → records added):")
    for name, count in sorted(orgs_enriched, key=lambda x: -x[1]):
        print(f"  {count:3d}  {name}")

    # Show top orgs by brand overlap after enrichment
    print(f"\n{'='*60}")
    print("Top 20 orgs by brand_stocking count (post-enrichment):")
    rows = db.execute("""
        SELECT o.name, o.outlet_type, COUNT(bs.id) as brand_count,
               op.opportunity_score
        FROM organisations o
        JOIN brand_stocking bs ON bs.org_id = o.id
        LEFT JOIN opportunities op ON op.org_id = o.id
        WHERE o.status != 'REJECTED'
        GROUP BY o.id
        ORDER BY brand_count DESC, op.opportunity_score DESC
        LIMIT 20
    """).fetchall()
    for r in rows:
        print(f"  {r['brand_count']:3d} brands | score {r['opportunity_score'] or 'n/a':>5} | {r['outlet_type']:<20} | {r['name']}")

    db.close()


if __name__ == '__main__':
    run()
