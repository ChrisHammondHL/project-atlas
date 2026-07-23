#!/usr/bin/env python3
"""
Project Atlas — Export Engine
Generates CSV, Excel (xlsx), and Airtable-compatible JSON exports.
"""

import sqlite3
import csv
import json
import os
from datetime import datetime

DB_PATH   = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
EXPORT_DIR = os.path.join(os.path.dirname(__file__), '..', 'exports')


def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def export_csv(view='v_full_opportunity', filename=None):
    db = get_db()
    rows = db.execute(f"SELECT * FROM {view}").fetchall()
    if not rows:
        print(f"No rows in {view}")
        return
    filename = filename or f"atlas_{view}_{datetime.utcnow().strftime('%Y%m%d')}.csv"
    path = os.path.join(EXPORT_DIR, filename)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows([dict(r) for r in rows])
    db.close()
    print(f"CSV exported: {path} ({len(rows)} rows)")
    return path


def export_excel():
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("openpyxl not installed — run: pip install openpyxl")
        return

    db = get_db()
    wb = openpyxl.Workbook()

    sheets = [
        ('Top 100',         'v_top_100'),
        ('All Opportunities', 'v_full_opportunity'),
        ('Marine Rack',     'v_marine_rack'),
        ('Originals Retail','v_originals_retail'),
        ('Dept Stores',     'v_dept_stores'),
        ('Marina Ecosystem','v_marina_ecosystem'),
        ('Brand Overlap',   'v_brand_overlap'),
    ]

    header_fill  = PatternFill('solid', fgColor='1A1A2E')
    header_font  = Font(color='FFFFFF', bold=True, size=10)
    tier1_fill   = PatternFill('solid', fgColor='D4EDDA')
    tier2_fill   = PatternFill('solid', fgColor='FFF3CD')

    for sheet_name, view in sheets:
        rows = db.execute(f"SELECT * FROM {view}").fetchall()
        if not rows:
            continue
        ws = wb.create_sheet(title=sheet_name)
        if wb.active.title == 'Sheet':
            wb.remove(wb.active)

        headers = list(rows[0].keys())
        for ci, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=ci, value=h.upper().replace('_', ' '))
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')

        for ri, row in enumerate(rows, 2):
            for ci, val in enumerate(dict(row).values(), 1):
                ws.cell(row=ri, column=ci, value=val)
            tier = dict(row).get('score_tier', '')
            if tier == 'TIER_1':
                for ci in range(1, len(headers)+1):
                    ws.cell(row=ri, column=ci).fill = tier1_fill
            elif tier == 'TIER_2':
                for ci in range(1, len(headers)+1):
                    ws.cell(row=ri, column=ci).fill = tier2_fill

        for ci in range(1, len(headers)+1):
            ws.column_dimensions[get_column_letter(ci)].width = 18

        ws.freeze_panes = 'A2'
        ws.auto_filter.ref = ws.dimensions

    filename = f"atlas_full_{datetime.utcnow().strftime('%Y%m%d')}.xlsx"
    path = os.path.join(EXPORT_DIR, filename)
    wb.save(path)
    db.close()
    print(f"Excel exported: {path}")
    return path


def export_airtable():
    """Export in Airtable-compatible JSON format (flat records with string arrays)."""
    db = get_db()
    rows = db.execute("SELECT * FROM v_full_opportunity").fetchall()

    records = []
    for r in rows:
        d = dict(r)
        # Airtable wants arrays as comma-separated strings for multi-select
        opp_types = d.get('opportunity_types') or '[]'
        try:
            opp_list = json.loads(opp_types)
        except Exception:
            opp_list = []
        d['opportunity_types'] = opp_list
        records.append({'fields': d})

    filename = f"atlas_airtable_{datetime.utcnow().strftime('%Y%m%d')}.json"
    path = os.path.join(EXPORT_DIR, filename)
    with open(path, 'w') as f:
        json.dump({'records': records}, f, indent=2, default=str)
    db.close()
    print(f"Airtable JSON exported: {path} ({len(records)} records)")
    return path


def print_summary():
    db = get_db()
    print("\n" + "="*60)
    print("PROJECT ATLAS — DATABASE SUMMARY")
    print("="*60)

    total = db.execute("SELECT COUNT(*) FROM organisations WHERE status!='REJECTED'").fetchone()[0]
    print(f"\nTotal organisations:     {total:>6}")

    by_type = db.execute("""
        SELECT outlet_type, COUNT(*) n FROM organisations
        WHERE status!='REJECTED' GROUP BY outlet_type ORDER BY n DESC
    """).fetchall()
    print("\nBy outlet type:")
    for r in by_type:
        print(f"  {r['outlet_type']:<25} {r['n']:>5}")

    by_tier = db.execute("""
        SELECT score_tier, COUNT(*) n, ROUND(AVG(opportunity_score),1) avg_score
        FROM opportunities GROUP BY score_tier ORDER BY score_tier
    """).fetchall()
    if by_tier:
        print("\nOpportunity tiers:")
        for r in by_tier:
            print(f"  {(r['score_tier'] or 'UNSCORED'):<12} {r['n']:>5} orgs  avg score: {r['avg_score']}")

    top10 = db.execute("""
        SELECT o.name, o.outlet_type, l.town, op.opportunity_score, op.score_tier
        FROM organisations o
        JOIN opportunities op ON op.org_id=o.id
        LEFT JOIN locations l ON l.org_id=o.id AND l.is_primary=1
        ORDER BY op.opportunity_score DESC LIMIT 10
    """).fetchall()
    if top10:
        print("\nTop 10 opportunities:")
        for i, r in enumerate(top10, 1):
            print(f"  {i:>2}. {r['name']:<35} {r['outlet_type']:<20} {r['town'] or '':<20} {r['opportunity_score']}")

    db.close()
    print("="*60 + "\n")


if __name__ == '__main__':
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    os.makedirs(EXPORT_DIR, exist_ok=True)

    if cmd in ('csv', 'all'):
        export_csv('v_full_opportunity', 'atlas_all_opportunities.csv')
        export_csv('v_top_100',          'atlas_top100.csv')
        export_csv('v_marine_rack',      'atlas_marine_rack.csv')
        export_csv('v_originals_retail', 'atlas_originals_retail.csv')

    if cmd in ('excel', 'all'):
        export_excel()

    if cmd in ('airtable', 'all'):
        export_airtable()

    print_summary()
