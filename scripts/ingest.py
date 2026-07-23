#!/usr/bin/env python3
"""
Project Atlas — Data Ingestion Engine
Loads structured organisation records into the SQLite database.
Handles deduplication, ID generation, and relationship creation.
"""

import sqlite3
import json
import uuid
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')


def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def generate_id(prefix):
    return f"atlas_{prefix}_{uuid.uuid4().hex[:8].upper()}"


def org_exists(db, name, postcode=None):
    """Check for duplicate by name + optional postcode."""
    if postcode:
        row = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name)=LOWER(?) AND id IN (SELECT org_id FROM locations WHERE postcode=?)",
            (name, postcode)
        ).fetchone()
    else:
        row = db.execute(
            "SELECT id FROM organisations WHERE LOWER(name)=LOWER(?)", (name,)
        ).fetchone()
    return row['id'] if row else None


def ingest_organisation(db, record):
    """
    Ingest one organisation record (dict).
    Returns (org_id, created: bool).
    """
    name     = (record.get('name') or '').strip()
    postcode = (record.get('postcode') or '').strip() or None
    if not name:
        return None, False

    existing = org_exists(db, name, postcode)
    if existing:
        return existing, False

    org_id = generate_id('ORG')
    now = datetime.utcnow().isoformat()

    db.execute("""
        INSERT INTO organisations
            (id, name, trading_name, parent_company, outlet_type, subcategory,
             ownership, chain_count, status, data_quality, confidence,
             year_founded, companies_house, vat_number, created_at, updated_at,
             source_primary, source_notes)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        org_id,
        name,
        record.get('trading_name'),
        record.get('parent_company'),
        record.get('outlet_type', 'OTHER'),
        record.get('subcategory'),
        record.get('ownership', 'INDEPENDENT'),
        record.get('chain_count'),
        record.get('status', 'ACTIVE'),
        record.get('data_quality', 'RAW'),
        record.get('confidence', 0.5),
        record.get('year_founded'),
        record.get('companies_house'),
        record.get('vat_number'),
        now, now,
        record.get('source_primary'),
        record.get('source_notes'),
    ))

    # Location
    loc_id = generate_id('LOC')
    db.execute("""
        INSERT INTO locations
            (id, org_id, address_line1, address_line2, town, county, country,
             postcode, latitude, longitude, location_type, is_seasonal,
             floor_space_sqft, nearest_marina, distance_to_coast_km, is_primary, source)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,?)
    """, (
        loc_id, org_id,
        record.get('address_line1'), record.get('address_line2'),
        record.get('town'), record.get('county'),
        record.get('country', 'England'),
        postcode,
        record.get('latitude'), record.get('longitude'),
        record.get('location_type'),
        1 if record.get('is_seasonal') else 0,
        record.get('floor_space_sqft'),
        record.get('nearest_marina'),
        record.get('distance_to_coast_km'),
        record.get('source_primary'),
    ))

    # Digital
    if any(record.get(k) for k in ['website', 'instagram_handle', 'monthly_traffic_est']):
        dig_id = generate_id('DIG')
        db.execute("""
            INSERT INTO digital
                (id, org_id, website, domain, has_ecommerce, monthly_traffic_est,
                 domain_authority, instagram_handle, instagram_followers,
                 facebook_url, linkedin_url, tiktok_handle, source)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            dig_id, org_id,
            record.get('website'),
            record.get('domain') or (record.get('website', '').replace('https://','').replace('http://','').split('/')[0] or None),
            1 if record.get('has_ecommerce') else 0,
            record.get('monthly_traffic_est'),
            record.get('domain_authority'),
            record.get('instagram_handle'),
            record.get('instagram_followers'),
            record.get('facebook_url'),
            record.get('linkedin_url'),
            record.get('tiktok_handle'),
            record.get('source_primary'),
        ))

    # Commercial
    if any(record.get(k) for k in ['positioning', 'turnover_est_gbp', 'employees_est']):
        com_id = generate_id('COM')
        db.execute("""
            INSERT INTO commercial
                (id, org_id, turnover_est_gbp, employees_est, turnover_confidence,
                 positioning, avg_selling_price_est, positioning_confidence,
                 product_categories, product_count_est, brand_count_est, source)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            com_id, org_id,
            record.get('turnover_est_gbp'),
            record.get('employees_est'),
            record.get('turnover_confidence', 'LOW'),
            record.get('positioning'),
            record.get('avg_selling_price_est'),
            record.get('positioning_confidence', 'LOW'),
            json.dumps(record.get('product_categories', [])),
            record.get('product_count_est'),
            record.get('brand_count_est'),
            record.get('source_primary'),
        ))

    # Brands stocked
    for brand in record.get('brands_stocked', []):
        if isinstance(brand, str):
            brand = {'name': brand}
        db.execute("""
            INSERT OR IGNORE INTO brand_stocking
                (id, org_id, brand, stocked, sku_count_est, is_featured,
                 is_discounted, verified, confidence, source)
            VALUES (?,?,?,1,?,?,?,0,?,?)
        """, (
            generate_id('BRN'), org_id,
            brand.get('name'), brand.get('sku_count_est'),
            1 if brand.get('is_featured') else 0,
            1 if brand.get('is_discounted') else 0,
            brand.get('confidence', 'LOW'),
            record.get('source_primary'),
        ))

    # Source log
    db.execute("""
        INSERT INTO sources (id, org_id, field_name, source_type, source_url, source_name, captured_at, confidence)
        VALUES (?,?,?,?,?,?,?,?)
    """, (
        generate_id('SRC'), org_id, 'RECORD',
        record.get('source_type', 'WEB_SEARCH'),
        record.get('source_url'), record.get('source_name'),
        now, record.get('source_confidence', 'MEDIUM')
    ))

    return org_id, True


def ingest_batch(records):
    """Ingest a list of organisation dicts. Returns (created, skipped) counts."""
    db = get_db()
    created = skipped = 0
    for r in records:
        try:
            _, is_new = ingest_organisation(db, r)
            if is_new:
                created += 1
            else:
                skipped += 1
        except Exception as e:
            print(f"  ERROR ingesting {r.get('name','?')}: {e}")
    db.commit()
    db.close()
    return created, skipped


def ingest_json_file(path):
    """Load a JSON file (array of records) and ingest."""
    with open(path) as f:
        records = json.load(f)
    created, skipped = ingest_batch(records)
    print(f"Ingested {path}: {created} new, {skipped} skipped")
    return created, skipped


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("Usage: python ingest.py <records.json>")
        sys.exit(1)
    ingest_json_file(sys.argv[1])
