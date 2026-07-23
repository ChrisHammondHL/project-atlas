"""
Ingest Tier 1 contacts from sources/contacts_tier1.json into the contacts table.
Run from the project-atlas root directory.
"""

import json
import sqlite3
import uuid
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "db", "atlas.db")
JSON_PATH = os.path.join(BASE_DIR, "sources", "contacts_tier1.json")


def generate_contact_id():
    return "atlas_CON_" + uuid.uuid4().hex[:8].upper()


def load_contacts(path):
    with open(path, "r") as f:
        return json.load(f)


def ingest(contacts, db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    inserted = 0
    skipped = 0
    orgs_with_contacts = set()

    for c in contacts:
        org_id = c["org_id"]

        # Check if a contact for this org already exists
        existing = cur.execute(
            "SELECT id FROM contacts WHERE org_id = ?", (org_id,)
        ).fetchone()

        if existing:
            print(f"  SKIP  {c['org_name']} — contact already exists ({existing['id']})")
            skipped += 1
            orgs_with_contacts.add(org_id)
            continue

        contact_id = generate_contact_id()

        cur.execute(
            """
            INSERT INTO contacts (id, org_id, role, first_name, last_name, email, phone, linkedin_url, verified, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                contact_id,
                org_id,
                c.get("role"),
                c.get("first_name"),
                c.get("last_name"),
                c.get("email"),
                c.get("phone"),
                c.get("linkedin_url"),
                c.get("verified", 0),
                c.get("source", "web_research"),
            ),
        )
        inserted += 1
        orgs_with_contacts.add(org_id)
        print(f"  INSERT {contact_id}  {c['org_name']}  [{c['role']}]")

    conn.commit()
    conn.close()
    return inserted, skipped, orgs_with_contacts


def report(inserted, skipped, orgs_with_contacts, all_contacts):
    print()
    print("=" * 60)
    print(f"Contacts inserted : {inserted}")
    print(f"Contacts skipped  : {skipped} (already existed)")
    print(f"Tier 1 orgs with contact records: {len(orgs_with_contacts)}")
    print()

    # Group by unique org for summary (dedup chain contacts)
    seen_orgs = set()
    unique_orgs = []
    for c in all_contacts:
        if c["org_id"] not in seen_orgs:
            seen_orgs.add(c["org_id"])
            unique_orgs.append(c)

    print("Orgs covered:")
    for c in unique_orgs:
        marker = "*" if c["org_id"] in orgs_with_contacts else " "
        print(f"  {marker} {c['org_name']}  ({c['org_id']})")


if __name__ == "__main__":
    print(f"Database : {DB_PATH}")
    print(f"Source   : {JSON_PATH}")
    print()

    contacts = load_contacts(JSON_PATH)
    print(f"Loaded {len(contacts)} contact records from JSON.")
    print()

    inserted, skipped, orgs_with_contacts = ingest(contacts, DB_PATH)
    report(inserted, skipped, orgs_with_contacts, contacts)
