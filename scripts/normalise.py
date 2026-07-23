#!/usr/bin/env python3
"""Normalise outlet_type and positioning values to schema canonical forms."""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')

TYPE_MAP = {
    # Department stores
    'LUXURY_DEPARTMENT_STORE':        'DEPT_STORE',
    'PREMIUM_DEPARTMENT_STORE':       'DEPT_STORE',
    'DEPARTMENT_STORE':               'DEPT_STORE',
    # Fashion
    'LUXURY_FASHION':                 'PREMIUM_FASHION',
    'PREMIUM_MULTI_BRAND':            'PREMIUM_FASHION',
    'INDEPENDENT_MENSWEAR':           'PREMIUM_FASHION',
    'PREMIUM_MENSWEAR':               'PREMIUM_FASHION',
    'LIFESTYLE_FASHION':              'PREMIUM_FASHION',
    'MASS_MARKET_FASHION':            'ONLINE',
    # Marine
    'MARINE_RETAILER':                'MARINE_CHANDLER',
    'MARINE_MANUFACTURER_RETAILER':   'MARINE_CHANDLER',
    'MARINE_MANUFACTURER':            'MARINE_CHANDLER',
    'MARINE':                         'MARINE_CHANDLER',
    # Lifestyle / outdoor
    'LIFESTYLE':                      'OUTDOOR',
    'LIFESTYLE_OUTDOOR':              'OUTDOOR',
    'OUTDOOR_LIFESTYLE':              'OUTDOOR',
    'SURF_WATERSPORTS':               'OUTDOOR',
    # Online
    'ONLINE_PURE_PLAYER':             'ONLINE',
    'ONLINE_RETAILER':                'ONLINE',
    'ECOMMERCE':                      'ONLINE',
    'MARKETPLACE':                    'ONLINE',
    # Chandler variants
    'CHANDLER':                       'MARINE_CHANDLER',
    'CHANDLERY':                      'MARINE_CHANDLER',
    # Yacht club variants
    'SAILING_CLUB':                   'YACHT_CLUB',
    'YACHT_CLUB_SAILING_CLUB':        'YACHT_CLUB',
    # Boat variants
    'DEALER':                         'BOAT_DEALER',
    'BROKER':                         'BOAT_BROKER',
    'BUILDER':                        'BOAT_BUILDER',
    # Sailing school variants
    'RYA_CENTRE':                     'SAILING_SCHOOL',
    'WATERSPORTS_CENTRE':             'SAILING_SCHOOL',
    'TRAINING_CENTRE':                'SAILING_SCHOOL',
    # Hospitality
    'MARINA_CAFE':                    'HOSPITALITY',
    'HOTEL':                          'HOSPITALITY',
    'RESTAURANT':                     'HOSPITALITY',
}

POSITIONING_MAP = {
    'ULTRA_LUXURY':  'LUXURY',
    'ULTRA LUXURY':  'LUXURY',
    'HIGH_END':      'LUXURY',
    'HIGH END':      'LUXURY',
    'AFFORDABLE':    'VALUE',
    'BUDGET':        'VALUE',
    'MID_MARKET':    'MID',
    'MID-MARKET':    'MID',
    'MID MARKET':    'MID',
    'ASPIRATIONAL':  'PREMIUM',
}

def run():
    db = sqlite3.connect(DB_PATH)

    # Normalise outlet_type
    for raw, canonical in TYPE_MAP.items():
        db.execute("UPDATE organisations SET outlet_type=? WHERE UPPER(outlet_type)=UPPER(?)", (canonical, raw))

    # Normalise positioning in commercial
    for raw, canonical in POSITIONING_MAP.items():
        db.execute("UPDATE commercial SET positioning=? WHERE UPPER(positioning)=UPPER(?)", (canonical, raw))

    db.commit()

    # Report remaining non-standard types
    rows = db.execute("""
        SELECT outlet_type, COUNT(*) n FROM organisations
        WHERE outlet_type NOT IN (
            'MARINE_CHANDLER','MARINA','YACHT_CLUB','DEPT_STORE','PREMIUM_FASHION',
            'OUTDOOR','BOAT_DEALER','BOAT_BUILDER','BOAT_BROKER','CHARTER',
            'SAILING_SCHOOL','ONLINE','EVENT','HOSPITALITY','CORPORATE','OTHER'
        )
        GROUP BY outlet_type ORDER BY n DESC
    """).fetchall()
    if rows:
        print("Non-standard outlet_types still present:")
        for r in rows:
            print(f"  {r[0]}: {r[1]}")
    else:
        print("All outlet types normalised.")

    db.close()

if __name__ == '__main__':
    run()
