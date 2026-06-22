import sqlite3
from pathlib import Path

from .config import DB_PATH

_SCHEMA = """
CREATE TABLE IF NOT EXISTS schools (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL UNIQUE,
    school_type   TEXT NOT NULL CHECK(school_type IN ('ALLOPATHIC','OSTEOPATHIC')),
    location      TEXT,
    avg_gpa       REAL,
    avg_mcat      INTEGER,
    deadline      TEXT,
    status        TEXT NOT NULL DEFAULT 'RESEARCHING'
                  CHECK(status IN ('RESEARCHING','APPLIED','SECONDARY',
                                   'INTERVIEW','ACCEPTED','REJECTED','WAITLISTED')),
    notes         TEXT,
    created_at    TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS tasks (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    title         TEXT NOT NULL,
    category      TEXT NOT NULL CHECK(category IN ('PLAN','STUDY','EXECUTE','RESEARCH','APPLY')),
    description   TEXT,
    due_date      TEXT,
    completed     INTEGER NOT NULL DEFAULT 0,
    completed_at  TEXT,
    priority      TEXT DEFAULT 'MEDIUM' CHECK(priority IN ('LOW','MEDIUM','HIGH')),
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS reminders (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    title             TEXT NOT NULL,
    reminder_type     TEXT NOT NULL CHECK(reminder_type IN ('DEADLINE','RECURRING','ONE_TIME')),
    trigger_date      TEXT,
    recurrence        TEXT,
    recurrence_time   TEXT,
    last_shown        TEXT,
    active            INTEGER NOT NULL DEFAULT 1,
    related_school_id INTEGER REFERENCES schools(id),
    created_at        TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS mcat_sessions (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    session_date  TEXT NOT NULL DEFAULT (date('now')),
    topic         TEXT NOT NULL,
    section       TEXT CHECK(section IN ('B/B','C/P','P/S','CARS','FL','REVIEW')),
    duration_mins INTEGER,
    score         INTEGER,
    notes         TEXT,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS notes (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    title             TEXT NOT NULL,
    content           TEXT NOT NULL,
    tags              TEXT,
    related_school_id INTEGER REFERENCES schools(id),
    created_at        TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at        TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS conversation_history (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role       TEXT NOT NULL CHECK(role IN ('user','assistant')),
    content    TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def run_migrations(conn: sqlite3.Connection) -> None:
    conn.executescript(_SCHEMA)
    conn.commit()
