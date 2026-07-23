#!/usr/bin/env python3
"""
Import Shopify B2B companies into the Atlas pipeline.
Run: python3 import_shopify_b2b.py [companies.json]
Idempotent — upserts by shopify_id.
"""

import sqlite3
import json
import sys
import os
import uuid
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

SKIP_PATTERNS = [
    'henri lloyd', 'hl marketing', 'hl sponsorship', 'hl warranty',
    'hl samples', 'henri-lloyd internal', 'ecom warranty',
    'henri lloyd - test', '(old)',
]

def should_skip(name):
    n = name.lower()
    return any(p in n for p in SKIP_PATTERNS)

def confidence_from_recency(updated_at, orders_count):
    if orders_count == 0:
        return 20
    try:
        updated = datetime.fromisoformat(updated_at.replace('Z', '+00:00'))
        days_ago = (datetime.now(timezone.utc) - updated).days
    except Exception:
        return 30
    if days_ago <= 90:
        return 70
    elif days_ago <= 180:
        return 50
    return 30

def channel_from_country(country_code):
    if country_code in ('GB', 'IE'):
        return 'Wholesale UK'
    elif country_code in ('US', 'CA', 'AU', 'NZ', 'JP'):
        return 'Wholesale International'
    return 'Wholesale Export'

def stage_from_confidence(conf):
    if conf >= 70:
        return 'NEGOTIATION'
    elif conf >= 50:
        return 'PROPOSAL'
    elif conf >= 30:
        return 'QUALIFIED'
    return 'PROSPECT'

def shopify_id_from_gid(gid):
    return 'shopify_' + gid.split('/')[-1]

def import_companies(companies):
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    # Add shopify_id column if missing
    try:
        db.execute("ALTER TABLE pipeline ADD COLUMN shopify_id TEXT")
        db.commit()
    except sqlite3.OperationalError:
        pass

    now = datetime.utcnow().isoformat()
    inserted = updated = skipped = 0

    for co in companies:
        name = co.get('name', '').strip()
        if not name or should_skip(name):
            skipped += 1
            continue

        gid = co.get('id', '')
        shopify_id = shopify_id_from_gid(gid)
        total_spent = float((co.get('totalSpent') or {}).get('amount', 0) or 0)
        orders_count = int((co.get('ordersCount') or {}).get('count', 0) or 0)
        updated_at = co.get('updatedAt', '')

        contact = ((co.get('mainContact') or {}).get('customer') or {})
        email = contact.get('email', '') or ''
        first = contact.get('firstName', '') or ''
        last = contact.get('lastName', '') or ''
        contact_name = f"{first} {last}".strip()

        locs = (co.get('locations') or {}).get('nodes', [])
        addr = (locs[0].get('shippingAddress') or {}) if locs else {}
        city = addr.get('city', '') or ''
        country_code = addr.get('countryCode', 'GB') or 'GB'

        conf = confidence_from_recency(updated_at, orders_count)
        opp = int(total_spent)
        channel = channel_from_country(country_code)
        stage = stage_from_confidence(conf)
        weighted = int(opp * conf / 100)
        notes = f"Contact: {contact_name} <{email}> | {city}, {country_code} | {orders_count} orders, £{total_spent:,.0f} total spend"

        existing = db.execute(
            "SELECT id FROM pipeline WHERE shopify_id = ?", (shopify_id,)
        ).fetchone()

        if existing:
            db.execute("""
                UPDATE pipeline SET account_name=?, confidence=?, opportunity_gbp=?,
                weighted_gbp=?, notes=?, updated_at=? WHERE shopify_id=?
            """, (name, conf, opp, weighted, notes, now, shopify_id))
            updated += 1
        else:
            # Link to manually-added record with same name
            name_existing = db.execute(
                "SELECT id FROM pipeline WHERE account_name=? AND shopify_id IS NULL", (name,)
            ).fetchone()
            if name_existing:
                db.execute("UPDATE pipeline SET shopify_id=?, notes=? WHERE id=?",
                           (shopify_id, notes, name_existing['id']))
                updated += 1
            else:
                db.execute("""
                    INSERT INTO pipeline
                        (id, shopify_id, account_name, account_type, outlet_type,
                         stage, confidence, opportunity_gbp, weighted_gbp,
                         notes, created_at, updated_at)
                    VALUES (?,?,?,'EXISTING',?,?,?,?,?,?,?,?)
                """, (str(uuid.uuid4()), shopify_id, name, channel,
                      stage, conf, opp, weighted, notes, now, now))
                inserted += 1

    db.commit()
    db.close()
    return inserted, updated, skipped


if __name__ == '__main__':
    json_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), 'b2b_companies.json'
    )
    with open(json_path) as f:
        companies = json.load(f)
    ins, upd, skip = import_companies(companies)
    print(f"Done: {ins} inserted, {upd} updated, {skip} skipped")
