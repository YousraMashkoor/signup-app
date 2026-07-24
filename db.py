# A tiny SQLite database for the SQL-injection demo.
# Run this file once to create app.db and seed a couple of users:
#     python db.py
import sqlite3

DB_PATH = "app.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript(
        """
        DROP TABLE IF EXISTS users;
        CREATE TABLE users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            email    TEXT,
            password TEXT,
            age      INTEGER
        );
        """
    )
    # Seed data — note the admin account we'll try to break into.
    conn.executemany(
        "INSERT INTO users (username, email, password, age) VALUES (?, ?, ?, ?)",
        [
            ("admin", "admin@example.com", "supersecret", 42),
            ("alice", "alice@example.com", "password1", 30),
        ],
    )
    conn.commit()
    conn.close()
    print(f"Created {DB_PATH} with seed users (admin, alice).")


if __name__ == "__main__":
    init_db()
