#!/usr/bin/env python3
"""Initialise the Project Atlas SQLite database."""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'atlas.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), '..', 'db', 'schema.sql')

def init():
    db = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH) as f:
        db.executescript(f.read())
    db.commit()

    # Seed canonical brands
    brands = [
        ('Henri Lloyd',    'MARINE',           0, 0, 'PREMIUM'),
        ('Musto',          'MARINE',           1, 0, 'PREMIUM'),
        ('Gill',           'MARINE',           1, 0, 'MID'),
        ('Zhik',           'MARINE',           1, 0, 'PREMIUM'),
        ('Helly Hansen',   'MARINE',           1, 1, 'PREMIUM'),
        ('Rooster',        'MARINE',           1, 0, 'MID'),
        ('Magic Marine',   'MARINE',           1, 0, 'MID'),
        ('Dubarry',        'LIFESTYLE',        0, 1, 'PREMIUM'),
        ('Barbour',        'LIFESTYLE',        0, 1, 'PREMIUM'),
        ('Patagonia',      'OUTDOOR',          0, 1, 'PREMIUM'),
        ('Arc\'teryx',     'OUTDOOR',          0, 0, 'LUXURY'),
        ('Fjällräven',     'OUTDOOR',          0, 1, 'PREMIUM'),
        ('Rab',            'OUTDOOR',          0, 0, 'MID'),
        ('Cotopaxi',       'OUTDOOR',          0, 0, 'MID'),
        ('YETI',           'ACCESSORIES',      0, 1, 'PREMIUM'),
        ('Stanley',        'ACCESSORIES',      0, 1, 'MID'),
        ('Craghoppers',    'OUTDOOR',          0, 1, 'MID'),
        ('Regatta',        'OUTDOOR',          0, 0, 'VALUE'),
        ('North Face',     'OUTDOOR',          0, 1, 'PREMIUM'),
        ('Columbia',       'OUTDOOR',          0, 1, 'MID'),
        ('Salomon',        'OUTDOOR',          0, 0, 'PREMIUM'),
        ('Osprey',         'ACCESSORIES',      0, 0, 'PREMIUM'),
        ('Lululemon',      'LIFESTYLE',        0, 0, 'PREMIUM'),
        ('Stone Island',   'PREMIUM_FASHION',  0, 1, 'LUXURY'),
        ('CP Company',     'PREMIUM_FASHION',  0, 1, 'LUXURY'),
        ('Sunspel',        'PREMIUM_FASHION',  0, 1, 'PREMIUM'),
        ('Orlebar Brown',  'LIFESTYLE',        0, 1, 'LUXURY'),
        ('Quicksilver',    'MARINE',           0, 0, 'MID'),
        ('Slam',           'MARINE',           1, 0, 'PREMIUM'),
        ('Guy Cotten',     'MARINE',           1, 0, 'MID'),
    ]
    db.executemany(
        "INSERT OR IGNORE INTO brands(id,name,category,is_direct_competitor,is_complementary,price_tier) VALUES(lower(hex(randomblob(6))),?,?,?,?,?)",
        brands
    )

    # Seed UK regions
    regions = [
        ('South Coast',       'England', None, 1, 'HIGH'),
        ('South West',        'England', None, 1, 'HIGH'),
        ('South East',        'England', None, 1, 'HIGH'),
        ('East Anglia',       'England', None, 1, 'HIGH'),
        ('North West',        'England', None, 1, 'MEDIUM'),
        ('North East',        'England', None, 1, 'MEDIUM'),
        ('Yorkshire',         'England', None, 1, 'MEDIUM'),
        ('East Midlands',     'England', None, 0, 'LOW'),
        ('West Midlands',     'England', None, 0, 'LOW'),
        ('London',            'England', None, 0, 'MEDIUM'),
        ('Scotland',          'Scotland', None, 1, 'HIGH'),
        ('Wales',             'Wales',   None, 1, 'MEDIUM'),
        ('Northern Ireland',  'Northern Ireland', None, 1, 'MEDIUM'),
    ]
    db.executemany(
        "INSERT OR IGNORE INTO regions(id,name,country,parent_region,is_coastal,sailing_significance) VALUES(lower(hex(randomblob(6))),?,?,?,?,?)",
        regions
    )

    db.commit()
    db.close()
    print(f"Database initialised at {os.path.abspath(DB_PATH)}")

if __name__ == '__main__':
    init()
