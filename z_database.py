from contextlib import contextmanager
import sqlite3

DATABASE = "app.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT,
    selected_events TEXT
  CHECK (selected_events IS NULL OR json_valid(selected_events)));
);

CREATE TABLE IF NOT EXISTS sessions (
    token      TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS event_pins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL REFERENCES events(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

@contextmanager
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # this is what makes rows be Row objects
    conn.execute("PRAGMA foreign_keys = ON")  # must be set per connection
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with get_db() as db:
        db.executescript(SCHEMA)
        add_column_if_missing(db, "users", "password_hash", "TEXT")


def add_column_if_missing(conn, table, column, decl):
    cols = [row["name"] for row in conn.execute(f"PRAGMA table_info({table})")]
    if column not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")


DEFAULT_EVENTS = ["eat", "drink", "pee", "poop", "sleep", 
                  "drug", "exercise", "play", "study", 
                  "drive"]

def seed_events(names=DEFAULT_EVENTS):
    with get_db() as conn:
        conn.executemany(
            "INSERT OR IGNORE INTO events (name) VALUES (?)",
            [(n,) for n in names],
        )


if __name__ == "__main__":
    init_db()
    seed_events()