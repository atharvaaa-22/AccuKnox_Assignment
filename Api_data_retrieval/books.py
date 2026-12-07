import json
import sqlite3
import urllib.parse
import urllib.request

API_URL = "https://openlibrary.org/search.json"
DB_FILE = "books.db"


def fetch_books(query="python programming", limit=20):
    """Fetch books from the REST API and return a list of (title, author, year)."""
    params = urllib.parse.urlencode({
        "q": query,
        "limit": limit,
        "fields": "title,author_name,first_publish_year",
    })
    req = urllib.request.Request(f"{API_URL}?{params}",
                                 headers={"User-Agent": "book-fetcher/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.load(resp)

    books = []
    for doc in data.get("docs", []):
        title = doc.get("title")
        authors = doc.get("author_name") or ["Unknown"]
        year = doc.get("first_publish_year")
        if title:
            books.append((title, ", ".join(authors), year))
    return books


def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            title  TEXT NOT NULL,
            author TEXT NOT NULL,
            year   INTEGER,
            UNIQUE(title, author)
        )
    """)
    conn.commit()


def store_books(conn, books):
    """Insert books, skipping duplicates. Returns number of new rows."""
    before = conn.total_changes
    conn.executemany(
        "INSERT OR IGNORE INTO books (title, author, year) VALUES (?, ?, ?)",
        books,
    )
    conn.commit()
    return conn.total_changes - before


def display_books(conn):
    rows = conn.execute(
        "SELECT id, title, author, year FROM books ORDER BY year, title"
    ).fetchall()
    print(f"\n{'ID':<4} {'Title':<45} {'Author':<30} {'Year':<6}")
    print("-" * 88)
    for id_, title, author, year in rows:
        print(f"{id_:<4} {title[:44]:<45} {author[:29]:<30} {year or 'N/A':<6}")
    print(f"\nTotal books in database: {len(rows)}")


def main():
    try:
        books = fetch_books()
    except Exception as e:
        print(f"Error fetching data from API: {e}")
        books = []

    with sqlite3.connect(DB_FILE) as conn:
        init_db(conn)
        if books:
            added = store_books(conn, books)
            print(f"Fetched {len(books)} books, stored {added} new.")
        display_books(conn)


if __name__ == "__main__":
    main()