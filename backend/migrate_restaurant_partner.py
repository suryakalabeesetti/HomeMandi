"""One-off, idempotent migration: adds the Restaurant Partner Portal's new columns
to existing (already-populated) tables. Safe to run multiple times - every
statement is guarded by a PRAGMA table_info() check first. New tables
(menu_price_history, restaurant_offers, restaurant_reviews, admin_audit_logs)
are created separately by Base.metadata.create_all() on app startup and need
no migration here.

Run once: `python migrate_restaurant_partner.py` from the backend/ directory.
"""
import sqlite3

DB_PATH = "homemandi.db"

# table -> [(column_name, column_ddl), ...]
COLUMNS = {
    "restaurants": [
        ("postal_code", "VARCHAR(20)"),
        ("business_contact_phone", "VARCHAR(20)"),
        ("logo_image", "TEXT"),
        ("fssai_number", "VARCHAR(50)"),
        ("business_registration_number", "VARCHAR(100)"),
        ("id_proof_document", "TEXT"),
        ("bank_account_holder", "VARCHAR(150)"),
        ("bank_account_number", "VARCHAR(50)"),
        ("bank_ifsc", "VARCHAR(20)"),
        ("rejection_reason", "TEXT"),
        ("prep_capacity_per_hour", "INTEGER"),
        ("weekly_working_days", "VARCHAR(50) DEFAULT 'mon,tue,wed,thu,fri,sat,sun'"),
        ("accepting_orders", "BOOLEAN DEFAULT 1"),
        ("holiday_closed_until", "DATE"),
        ("onboarding_completed", "BOOLEAN DEFAULT 0"),
        ("commission_acknowledged", "BOOLEAN DEFAULT 0"),
        ("thali_policy_acknowledged", "BOOLEAN DEFAULT 0"),
    ],
    "menu_items": [
        ("prep_time_minutes", "INTEGER"),
    ],
    "menu_categories": [
        ("is_active", "BOOLEAN DEFAULT 1"),
    ],
    "support_requests": [
        ("restaurant_id", "INTEGER"),
        ("category", "VARCHAR(50)"),
        ("admin_response", "TEXT"),
        ("responded_at", "DATETIME"),
    ],
    "orders": [
        ("offer_id", "INTEGER"),
        ("restaurant_archived", "BOOLEAN DEFAULT 0"),
    ],
}


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    added = []

    for table, columns in COLUMNS.items():
        cur.execute(f"PRAGMA table_info({table})")
        existing_cols = {row[1] for row in cur.fetchall()}
        if not existing_cols:
            print(f"  skip {table}: table does not exist yet (will be created by create_all)")
            continue
        for col_name, col_ddl in columns:
            if col_name in existing_cols:
                continue
            cur.execute(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_ddl}")
            added.append(f"{table}.{col_name}")

    # Backfill: pre-seeded, already-approved demo restaurants should be fully onboarded
    # and open for business immediately - a real applicant still goes through onboarding.
    cur.execute(
        "UPDATE restaurants SET onboarding_completed = 1, commission_acknowledged = 1, "
        "thali_policy_acknowledged = 1, accepting_orders = 1 WHERE status = 'approved' "
        "AND (onboarding_completed = 0 OR onboarding_completed IS NULL)"
    )

    conn.commit()
    conn.close()

    if added:
        print(f"Added {len(added)} column(s):")
        for col in added:
            print(f"  - {col}")
    else:
        print("No new columns to add - already up to date.")


if __name__ == "__main__":
    main()
