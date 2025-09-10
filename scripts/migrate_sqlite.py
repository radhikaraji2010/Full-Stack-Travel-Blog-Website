import os
import sqlite3

from pathlib import Path

INSTANCE = Path(__file__).resolve().parents[1] / "instance"
DB_PATH = INSTANCE / "app.db"

# Columns to ensure exist on user table
COLUMNS = {
    "avatar_filename": "TEXT",
    "theme": "TEXT DEFAULT 'light' NOT NULL",
}

def column_exists(cursor, table, column):
    cursor.execute(f"PRAGMA table_info({table})")
    return any(row[1] == column for row in cursor.fetchall())


def main():
    if not DB_PATH.exists():
        print(f"No database found at {DB_PATH}. Nothing to migrate.")
        return

    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()

    for col, ddl in COLUMNS.items():
        if not column_exists(cur, "user", col):
            print(f"Adding column {col} to user table...")
            cur.execute(f"ALTER TABLE user ADD COLUMN {col} {ddl}")
        else:
            print(f"Column {col} already exists.")

    conn.commit()
    conn.close()
    print("Migration complete.")

if __name__ == "__main__":
    main()
