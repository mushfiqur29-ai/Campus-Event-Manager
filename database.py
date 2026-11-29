"""Creates the SQLite database and its tables. SQLite saves everything in one file."""
import sqlite3

CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS students (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT NOT NULL,
    email     TEXT NOT NULL UNIQUE,
    is_member INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS events (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT NOT NULL,
    kind       TEXT NOT NULL,
    event_date TEXT NOT NULL,
    capacity   INTEGER NOT NULL,
    base_fee   REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS registrations (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    INTEGER NOT NULL,
    event_id      INTEGER NOT NULL,
    fee_paid      REAL NOT NULL,
    registered_on TEXT NOT NULL,
    UNIQUE (student_id, event_id),
    FOREIGN KEY (student_id) REFERENCES students (id),
    FOREIGN KEY (event_id) REFERENCES events (id)
);
"""


def get_connection(db_path="campus_events.db"):
    """Open the database file (or ':memory:' for a temporary one used in tests)."""
    # check_same_thread=False lets the web server threads share this one connection
    connection = sqlite3.connect(db_path, check_same_thread=False)
    connection.row_factory = sqlite3.Row  # lets us read columns by name
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(CREATE_TABLES_SQL)
    return connection
