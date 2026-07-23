#!/usr/bin/env python3
"""
Project Atlas — Opportunity Scoring Engine
Calculates weighted opportunity scores for all organisations.
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

# Scoring weights — must sum to 100
# NOTE: likelihood is weighted higher (10 vs 5) to prevent
# near-impossible accounts (e.g. single-door luxury) outscoring
# achievable high-volume accounts (e.g. John Lewis 34 doors).
WEIGHTS = {
    'commercial_size':   15,
    'premium_pos':       10,   # reduced: brand prestige alone shouldn't dominate
    'marine_relevance':  12,
    'lifestyle_rel':      8,
    'brand_overlap':     10,
    'location':           8,
    'traffic':            7,
    'digital_maturity':   5,
    'assortment':         5,
    'strategic_imp':      7,
    'likelihood':        10,   # increased: ease of acquisition matters more
    'door_count':         3,   # new: reward multi-door accounts
}
assert sum(WEIGHTS.values()) == 100

# Henri Lloyd range fit — by outlet type
HL_FIT = {
    'MARINE_CHANDLER':  {'technical': 9, 'lifestyle': 6, 'originals': 5, 'archive': 4, 'corporate': 3, 'teamwear': 7, 'accessories': 8, 'footwear': 6},
    'MARINA':           {'technical': 8, 'lifestyle': 7, 'originals': 6, 'archive': 4, 'corporate': 4, 'teamwear': 6, 'accessories': 7, 'footwear': 6},
    'YACHT_CLUB':       {'technical': 8, 'lifestyle': 7, 'originals': 7, 'archive': 6, 'corporate': 6, 'teamwear': 9, 'accessories': 7, 'footwear': 6},
    'SAILING_SCHOOL':   {'technical': 8, 'lifestyle': 5, 'originals': 4, 'archive': 3, 'corporate': 5, 'teamwear': 9, 'accessories': 7, 'footwear': 7},
    'BOAT_DEALER':      {'technical': 7, 'lifestyle': 6, 'originals': 5, 'archive': 4, 'corporate': 6, 'teamwear': 5, 'accessories': 6, 'footwear': 5},
    'BOAT_BUILDER':     {'technical': 8, 'lifestyle': 5, 'originals': 5, 'archive': 4, 'corporate': 7, 'teamwear': 7, 'accessories': 6, 'footwear': 5},
    'BOAT_BROKER':      {'technical': 7, 'lifestyle': 7, 'originals': 6, 'archive': 5, 'corporate': 5, 'teamwear': 5, 'accessories': 6, 'footwear': 5},
    'CHARTER':          {'technical': 7, 'lifestyle': 7, 'originals': 6, 'archive': 5, 'corporate': 7, 'teamwear': 7, 'accessories': 6, 'footwear': 5},
    'DEPT_STORE':       {'technical': 5, 'lifestyle': 9, 'originals': 9, 'archive': 8, 'corporate': 3, 'teamwear': 2, 'accessories': 8, 'footwear': 8},
    'PREMIUM_FASHION':  {'technical': 4, 'lifestyle': 8, 'originals': 9, 'archive': 7, 'corporate': 2, 'teamwear': 2, 'accessories': 7, 'footwear': 7},
    'OUTDOOR':          {'technical': 8, 'lifestyle': 7, 'originals': 6, 'archive': 5, 'corporate': 3, 'teamwear': 4, 'accessories': 7, 'footwear': 8},
    'ONLINE':           {'technical': 7, 'lifestyle': 7, 'originals': 7, 'archive': 5, 'corporate': 3, 'teamwear': 4, 'accessories': 7, 'footwear': 7},
    'HOSPITALITY':      {'technical': 4, 'lifestyle': 7, 'originals': 7, 'archive': 5, 'corporate': 6, 'teamwear': 5, 'accessories': 6, 'footwear': 5},
    'CORPORATE':        {'technical': 5, 'lifestyle': 5, 'originals': 4, 'archive': 3, 'corporate': 9, 'teamwear': 9, 'accessories': 6, 'footwear': 5},
    'EVENT':            {'technical': 6, 'lifestyle': 6, 'originals': 6, 'archive': 4, 'corporate': 6, 'teamwear': 6, 'accessories': 7, 'footwear': 5},
    'OTHER':            {'technical': 4, 'lifestyle': 4, 'originals': 4, 'archive': 3, 'corporate': 3, 'teamwear': 3, 'accessories': 4, 'footwear': 4},
}

COMPETITOR_BRANDS = {'Musto','Gill','Zhik','Helly Hansen','Rooster','Magic Marine','Slam','Guy Cotten'}
COMPLEMENTARY_BRANDS = {'Barbour','Patagonia','Arc\'teryx','Fjällräven','Dubarry','Stone Island','CP Company','YETI','Orlebar Brown'}


def score_commercial_size(org, commercial, digital=None):
    t = (commercial or {}).get('turnover_est_gbp') or 0
    e = (commercial or {}).get('employees_est') or 0
    chain = org.get('chain_count') or 1
    traffic = (digital or {}).get('monthly_traffic_est') or 0

    # Direct financials
    if t > 50_000_000 or e > 500:  return 10
    if t > 10_000_000 or e > 100:  return 8
    if t > 2_000_000  or e > 20:   return 7

    # Traffic proxy (dept stores / online have strong traffic)
    if traffic > 2_000_000: return 9
    if traffic > 500_000:   return 7
    if traffic > 100_000:   return 6
    if traffic > 20_000:    return 5

    # Chain size proxy
    if chain >= 50:  return 7
    if chain >= 10:  return 6
    if chain >= 3:   return 5

    if t > 500_000 or e > 5: return 4
    return 3


def score_premium(commercial):
    if not commercial:
        return 3
    p = (commercial.get('positioning') or '').upper()
    return {'LUXURY': 10, 'PREMIUM': 8, 'MID': 5, 'VALUE': 2}.get(p, 3)


def score_marine(outlet_type):
    return {
        'MARINE_CHANDLER': 10, 'MARINA': 9, 'YACHT_CLUB': 9,
        'SAILING_SCHOOL': 9,  'BOAT_DEALER': 8, 'BOAT_BUILDER': 8,
        'BOAT_BROKER': 8,     'CHARTER': 8,     'OUTDOOR': 6,
        'DEPT_STORE': 3,      'PREMIUM_FASHION': 2, 'ONLINE': 5,
        'HOSPITALITY': 4,     'CORPORATE': 3,   'EVENT': 6,
    }.get(outlet_type, 3)


def score_lifestyle(outlet_type, positioning):
    base = {
        'DEPT_STORE': 9, 'PREMIUM_FASHION': 9, 'HOSPITALITY': 7,
        'ONLINE': 6, 'OUTDOOR': 7, 'MARINA': 6, 'YACHT_CLUB': 7,
        'MARINE_CHANDLER': 4,
    }.get(outlet_type, 4)
    if (positioning or '').upper() in ('LUXURY', 'PREMIUM'):
        base = min(10, base + 1)
    return base


def score_brand_overlap(brands_stocked):
    if not brands_stocked:
        return 3
    names = {b.upper() for b in brands_stocked}
    comp_count = len(names & {b.upper() for b in COMPETITOR_BRANDS})
    comp_count_compl = len(names & {b.upper() for b in COMPLEMENTARY_BRANDS})
    score = 3
    if comp_count >= 2:   score += 3
    elif comp_count == 1: score += 1
    if comp_count_compl >= 2: score += 3
    elif comp_count_compl == 1: score += 1
    return min(10, score)


def score_location(location, outlet_type):
    if not location:
        return 3
    coast = location.get('distance_to_coast_km') or 999
    loc_type = (location.get('location_type') or '').upper()
    score = 3
    if coast < 5:   score += 4
    elif coast < 20: score += 2
    elif coast < 50: score += 1
    if loc_type in ('WATERFRONT', 'MARINA'): score += 2
    if outlet_type in ('MARINA', 'YACHT_CLUB', 'MARINE_CHANDLER'): score += 1
    return min(10, score)


def score_traffic(digital):
    if not digital:
        return 2
    t = digital.get('monthly_traffic_est') or 0
    if t > 500_000:  return 10
    if t > 100_000:  return 8
    if t > 50_000:   return 7
    if t > 10_000:   return 5
    if t > 1_000:    return 3
    return 2


def score_digital(digital):
    if not digital:
        return 2
    score = 2
    if digital.get('website'):         score += 1
    if digital.get('has_ecommerce'):   score += 2
    da = digital.get('domain_authority') or 0
    if da > 50:   score += 3
    elif da > 30: score += 2
    elif da > 10: score += 1
    ig = digital.get('instagram_followers') or 0
    if ig > 50000:  score += 2
    elif ig > 5000: score += 1
    return min(10, score)


def score_assortment(commercial):
    if not commercial:
        return 3
    bc = commercial.get('brand_count_est') or 0
    pc = commercial.get('product_count_est') or 0
    score = 3
    if bc > 20:  score += 3
    elif bc > 5: score += 2
    elif bc > 0: score += 1
    if pc > 200: score += 2
    elif pc > 50: score += 1
    return min(10, score)


def score_strategic(outlet_type, positioning):
    base = {
        'DEPT_STORE': 10, 'PREMIUM_FASHION': 9, 'MARINA': 8,
        'YACHT_CLUB': 8, 'MARINE_CHANDLER': 7, 'OUTDOOR': 7,
        'BOAT_DEALER': 6, 'SAILING_SCHOOL': 6, 'ONLINE': 6,
        'CHARTER': 5, 'HOSPITALITY': 5,
    }.get(outlet_type, 4)
    if (positioning or '').upper() == 'LUXURY': base = min(10, base + 1)
    return base


def score_likelihood(outlet_type, positioning, brands_stocked):
    names = {(b or '').upper() for b in (brands_stocked or [])}
    comp = len(names & {b.upper() for b in COMPETITOR_BRANDS})
    # Already stocks competitor = easier sell; dept store = harder acquisition
    base = {
        'MARINE_CHANDLER': 7, 'MARINA': 6, 'YACHT_CLUB': 7,
        'SAILING_SCHOOL': 7, 'OUTDOOR': 6, 'ONLINE': 7,
        'BOAT_DEALER': 5,    'DEPT_STORE': 3, 'PREMIUM_FASHION': 4,
    }.get(outlet_type, 5)
    if comp >= 1: base = min(10, base + 2)
    return base


def calculate_score(org, location, digital, commercial, brands_stocked, _digital2=None):
    outlet_type = org.get('outlet_type', 'OTHER')
    positioning = (commercial or {}).get('positioning')

    chain_count = org.get('chain_count') or 0
    door_score = min(10, 3 + int(chain_count ** 0.5)) if chain_count > 1 else 3

    inputs = {
        'commercial_size': score_commercial_size(org, commercial, digital),
        'premium_pos':     score_premium(commercial),
        'marine_relevance': score_marine(outlet_type),
        'lifestyle_rel':   score_lifestyle(outlet_type, positioning),
        'brand_overlap':   score_brand_overlap(brands_stocked),
        'location':        score_location(location, outlet_type),
        'traffic':         score_traffic(digital),
        'digital_maturity': score_digital(digital),
        'assortment':      score_assortment(commercial),
        'strategic_imp':   score_strategic(outlet_type, positioning),
        'likelihood':      score_likelihood(outlet_type, positioning, brands_stocked),
        'door_count':      door_score,
    }

    weighted = sum(inputs[k] * WEIGHTS[k] / 10 for k in WEIGHTS)
    score = round(weighted, 1)

    # Phase-1 thresholds (pre-full-enrichment). Raise to 75/55/35 after enrichment pass.
    tier = 'TIER_4'
    if score >= 68: tier = 'TIER_1'
    elif score >= 50: tier = 'TIER_2'
    elif score >= 35: tier = 'TIER_3'

    fit = HL_FIT.get(outlet_type, HL_FIT['OTHER'])

    return score, tier, inputs, fit


def run_scoring():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    now = datetime.utcnow().isoformat()

    orgs = db.execute("SELECT * FROM organisations WHERE status != 'REJECTED'").fetchall()
    updated = 0

    for org in orgs:
        oid = org['id']
        location   = db.execute("SELECT * FROM locations WHERE org_id=? AND is_primary=1", (oid,)).fetchone()
        digital    = db.execute("SELECT * FROM digital WHERE org_id=?", (oid,)).fetchone()
        commercial = db.execute("SELECT * FROM commercial WHERE org_id=?", (oid,)).fetchone()
        brands_q   = db.execute("SELECT brand FROM brand_stocking WHERE org_id=?", (oid,)).fetchall()
        brands_list = [r['brand'] for r in brands_q]

        score, tier, inputs, fit = calculate_score(
            dict(org),
            dict(location) if location else None,
            dict(digital) if digital else None,
            dict(commercial) if commercial else None,
            brands_list,
            dict(digital) if digital else None,
        )

        # Opportunity types inference
        opp_types = infer_opportunity_types(dict(org), brands_list)

        # Upsert
        existing = db.execute("SELECT id FROM opportunities WHERE org_id=?", (oid,)).fetchone()
        if existing:
            db.execute("""
                UPDATE opportunities SET
                    opportunity_score=?, score_tier=?, opportunity_types=?,
                    score_commercial_size=?, score_premium_pos=?, score_digital_maturity=?,
                    score_brand_overlap=?, score_location=?, score_marine_relevance=?,
                    score_lifestyle_rel=?, score_traffic=?, score_assortment=?,
                    score_likelihood=?, score_strategic_imp=?,
                    fit_technical=?, fit_lifestyle=?, fit_originals=?,
                    fit_archive=?, fit_corporate=?, fit_teamwear=?,
                    fit_accessories=?, fit_footwear=?,
                    calculated_at=?, updated_at=?
                WHERE org_id=?
            """, (
                score, tier, json.dumps(opp_types),
                inputs['commercial_size'], inputs['premium_pos'], inputs['digital_maturity'],
                inputs['brand_overlap'], inputs['location'], inputs['marine_relevance'],
                inputs['lifestyle_rel'], inputs['traffic'], inputs['assortment'],
                inputs['likelihood'], inputs['strategic_imp'],
                fit['technical'], fit['lifestyle'], fit['originals'],
                fit['archive'], fit['corporate'], fit['teamwear'],
                fit['accessories'], fit['footwear'],
                now, now, oid
            ))
        else:
            import uuid
            db.execute("""
                INSERT INTO opportunities
                    (id, org_id, opportunity_score, score_tier, opportunity_types,
                     score_commercial_size, score_premium_pos, score_digital_maturity,
                     score_brand_overlap, score_location, score_marine_relevance,
                     score_lifestyle_rel, score_traffic, score_assortment,
                     score_likelihood, score_strategic_imp,
                     fit_technical, fit_lifestyle, fit_originals,
                     fit_archive, fit_corporate, fit_teamwear,
                     fit_accessories, fit_footwear,
                     calculated_at, created_at, updated_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, (
                f"atlas_OPP_{uuid.uuid4().hex[:8].upper()}",
                oid, score, tier, json.dumps(opp_types),
                inputs['commercial_size'], inputs['premium_pos'], inputs['digital_maturity'],
                inputs['brand_overlap'], inputs['location'], inputs['marine_relevance'],
                inputs['lifestyle_rel'], inputs['traffic'], inputs['assortment'],
                inputs['likelihood'], inputs['strategic_imp'],
                fit['technical'], fit['lifestyle'], fit['originals'],
                fit['archive'], fit['corporate'], fit['teamwear'],
                fit['accessories'], fit['footwear'],
                now, now, now
            ))
        updated += 1

    db.commit()
    db.close()
    print(f"Scoring complete: {updated} organisations scored")


def infer_opportunity_types(org, brands_stocked):
    t = org.get('outlet_type', '')
    types = []
    if t in ('MARINE_CHANDLER', 'OUTDOOR', 'ONLINE', 'DEPT_STORE', 'PREMIUM_FASHION'):
        types.append('WHOLESALE')
    if t in ('MARINA', 'MARINE_CHANDLER', 'YACHT_CLUB', 'SAILING_SCHOOL'):
        types.append('RACK')
    if t == 'DEPT_STORE':
        types.append('CONCESSION')
    if t in ('YACHT_CLUB', 'SAILING_SCHOOL', 'CHARTER', 'MARINA'):
        types.append('CLUB_SHOP')
    if t in ('CORPORATE', 'CHARTER', 'BOAT_BUILDER', 'BOAT_DEALER'):
        types.append('UNIFORM')
    if t == 'EVENT':
        types.append('EVENT')
    if t == 'ONLINE':
        types.append('DROP_SHIP')
    if not types:
        types.append('WHOLESALE')
    return types


if __name__ == '__main__':
    run_scoring()
