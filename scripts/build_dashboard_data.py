#!/usr/bin/env python3
"""
Generate atlas_data.json for the dashboard.
Runs scoring first, then exports a flat JSON the dashboard can fetch.
"""
import sqlite3
import json
import os
from datetime import datetime, timezone

DB_PATH    = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
DASH_PATH  = os.path.join(os.path.dirname(__file__), '..', 'dashboard', 'atlas_data.json')

def main():
    # Run scoring first
    import score
    score.run_scoring()

    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    rows = db.execute("SELECT * FROM v_full_opportunity").fetchall()

    # Also fetch brands_stocked per org
    brands_map = {}
    for r in db.execute("SELECT org_id, brand FROM brand_stocking WHERE stocked=1"):
        brands_map.setdefault(r['org_id'], []).append(r['brand'])

    records = []
    for r in rows:
        d = dict(r)
        d['brands_stocked'] = brands_map.get(d['id'], [])
        # Parse opportunity_types JSON -> keep as list
        try:
            d['opportunity_types'] = json.loads(d['opportunity_types'] or '[]')
        except Exception:
            d['opportunity_types'] = []
        records.append(d)

    # Summary stats
    scored = [r for r in records if r.get('opportunity_score') is not None]
    by_type = {}
    for r in records:
        t = r.get('outlet_type','OTHER')
        by_type[t] = by_type.get(t, 0) + 1
    by_tier = {}
    for r in records:
        t = r.get('score_tier','UNSCORED')
        by_tier[t] = by_tier.get(t, 0) + 1

    output = {
        'generated': datetime.now(timezone.utc).strftime('%d %b %Y %H:%M UTC'),
        'total': len(records),
        'scored': len(scored),
        'avg_score': round(sum(r['opportunity_score'] for r in scored) / len(scored), 1) if scored else None,
        'by_type': by_type,
        'by_tier': by_tier,
        'records': records,
    }

    with open(DASH_PATH, 'w') as f:
        json.dump(output, f, default=str, separators=(',', ':'))

    db.close()
    print(f"Dashboard data written: {len(records)} organisations → {DASH_PATH}")

    # Print quick summary
    print(f"\n{'='*55}")
    print(f"PROJECT ATLAS — CURRENT DATABASE STATE")
    print(f"{'='*55}")
    print(f"  Total organisations:  {len(records)}")
    print(f"  Scored:               {len(scored)}")
    if scored:
        avg = sum(r['opportunity_score'] for r in scored) / len(scored)
        print(f"  Average score:        {avg:.1f}")
    print(f"\n  By tier:")
    for tier in ['TIER_1','TIER_2','TIER_3','TIER_4']:
        print(f"    {tier}:  {by_tier.get(tier, 0)}")
    print(f"\n  By outlet type:")
    for t, n in sorted(by_type.items(), key=lambda x: -x[1]):
        print(f"    {t:<25} {n}")
    print(f"{'='*55}\n")

if __name__ == '__main__':
    main()
