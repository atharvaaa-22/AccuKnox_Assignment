import csv
import re
import sqlite3
import sys

CSV_FILE = "users.csv"
DB_FILE = "users.db"

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)
    conn.commit()


def read_csv(path):
    """Read and validate rows. Returns (valid_rows, skipped_count)."""
    valid, skipped = [], 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {"name", "email"} <= set(reader.fieldnames):
            raise ValueError("CSV must have 'name' and 'email' columns in the header row.")

        for line_no, row in enumerate(reader, start=2):  # line 1 is the header
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()

            if not name or not EMAIL_PATTERN.match(email):
                print(f"Skipping line {line_no}: invalid data -> {row}")
                skipped += 1
                continue
            valid.append((name, email))
    return valid, skipped


def insert_users(conn, users):
    """Insert users, ignoring duplicate emails. Returns number of new rows."""
    before = conn.total_changes
    conn.executemany(
        "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", users
    )
    conn.commit()
    return conn.total_changes - before


def display_users(conn):
    rows = conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    print(f"\n{'ID':<4} {'Name':<25} {'Email':<35}")
    print("-" * 65)
    for id_, name, email in rows:
        print(f"{id_:<4} {name:<25} {email:<35}")
    print(f"\nTotal users in database: {len(rows)}")


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else CSV_FILE

    try:
        users, skipped = read_csv(csv_path)
    except FileNotFoundError:
        print(f"Error: file '{csv_path}' not found.")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    with sqlite3.connect(DB_FILE) as conn:
        init_db(conn)
        added = insert_users(conn, users)
        duplicates = len(users) - added
        print(f"\nRead {len(users) + skipped} rows: {added} inserted, "
              f"{duplicates} duplicates ignored, {skipped} invalid skipped.")
        display_users(conn)


if __name__ == "__main__":
    main()