"""SQLite storage: papers, topics, problems (data/papers.db), practice attempts, mock sessions, notebooks,
bookmarks and the community threads.

JSON columns hold lists/dicts; rows come back as plain dicts with those columns
decoded. One connection per request lives on flask.g (see get_db).
"""

import json
import os
import re
import shutil
import sqlite3
from pathlib import Path

from flask import current_app, g

# The questions live in their own file (data/papers.db: papers, topics, problems and their review
# state) so it can be copied around without touching the students' data in data/app.db (accounts,
# attempts, notebooks, bookmarks, threads). SQLite can't enforce a foreign key across two files, so
# the user tables name a problem or topic by id only. "@" is replaced by the schema prefix.
PAPERS_SCHEMA = """
CREATE TABLE IF NOT EXISTS @subject (
    id TEXT PRIMARY KEY,         -- "mathematics", "physics", ... (see data/subjects.yaml)
    name TEXT NOT NULL,
    description TEXT,
    aliases TEXT,                -- JSON list: other names a paper's `subject:` line may use
    position INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS @paper (
    id TEXT PRIMARY KEY,
    exam TEXT NOT NULL,
    year INTEGER NOT NULL,
    subject TEXT,                -- as written in the file
    subject_id TEXT,             -- the subject it is filed under (see app/subjects.py)
    title TEXT NOT NULL,
    duration_min INTEGER,
    scoring_rules TEXT,          -- JSON
    sections TEXT,               -- JSON {id: {name, type}}
    notation TEXT,
    answer_source TEXT,
    source_note TEXT,
    source_file TEXT,
    active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS @topic (
    id TEXT PRIMARY KEY,         -- "linear-algebra" or "linear-algebra/eigenvalues"
    name TEXT NOT NULL,
    parent_id TEXT REFERENCES topic(id),
    exams TEXT,                  -- JSON list
    subject_id TEXT              -- the subject whose tree it belongs to
);
CREATE TABLE IF NOT EXISTS @problem (
    id TEXT PRIMARY KEY,
    paper_id TEXT REFERENCES paper(id),
    type TEXT NOT NULL CHECK (type IN ('MCQ', 'MSQ', 'NAT', 'TF', 'SA')),
    statement_latex TEXT NOT NULL,
    options TEXT NOT NULL,       -- JSON list
    answer TEXT NOT NULL,        -- JSON list (option indices; [value] for NAT; [shown answer, accepted...] for SA)
    tolerance REAL,
    marks REAL,
    negative_marks REAL,
    topic_ids TEXT NOT NULL,     -- JSON list
    difficulty INTEGER,
    source TEXT,                 -- JSON {exam, year, section, number}
    status TEXT NOT NULL CHECK (status IN ('draft', 'needs_review', 'published')),
    review_notes TEXT,           -- JSON list
    solution_latex TEXT,
    hint_latex TEXT,
    raw_source TEXT,
    edited INTEGER NOT NULL DEFAULT 0,
    aptitude INTEGER NOT NULL DEFAULT 0,   -- 1 for general-aptitude questions (GATE GA), kept apart from the subject
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS @problem_status ON problem(status);
-- Typeset maths, pre-rendered with KaTeX when the papers are synced (see app/mathrender.py), so the
-- browser doesn't have to typeset the questions itself. Keyed by a hash of the TeX and display mode.
CREATE TABLE IF NOT EXISTS @math_html (
    key TEXT PRIMARY KEY,
    html TEXT NOT NULL
);
-- version goes up whenever a paper, topic, question or rendered formula changes; the in-memory caches
-- in app/cache.py rebuild when it does. Bumped by the triggers below, so every writer is covered.
CREATE TABLE IF NOT EXISTS @meta (
    key TEXT PRIMARY KEY,
    value INTEGER NOT NULL
);
INSERT OR IGNORE INTO @meta (key, value) VALUES ('version', 0);
"""

# Created after the tables (and after _allow_short_answers, which rebuilds problem and would drop them).
PAPERS_TRIGGERS = "".join(
    f"CREATE TRIGGER IF NOT EXISTS @{table}_{event.lower()}_bumps_version AFTER {event} ON {table} "
    "BEGIN UPDATE meta SET value = value + 1 WHERE key = 'version'; END;\n"
    for table in ("paper", "topic", "problem", "math_html") for event in ("INSERT", "UPDATE", "DELETE"))

APP_SCHEMA = """
CREATE TABLE IF NOT EXISTS user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT,          -- null if signed up via Google only
    google_sub TEXT UNIQUE,      -- null if signed up via password only
    name TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS user_topic_stats (
    user_id INTEGER NOT NULL REFERENCES user(id),
    topic_id TEXT NOT NULL,
    attempted INTEGER NOT NULL DEFAULT 0,
    correct INTEGER NOT NULL DEFAULT 0,
    weighted_correct REAL NOT NULL DEFAULT 0,   -- difficulty-weighted, for mastery_score
    weighted_total REAL NOT NULL DEFAULT 0,
    total_time_sec REAL NOT NULL DEFAULT 0,
    recent_attempted REAL NOT NULL DEFAULT 0,   -- decayed recent window, for trend
    recent_correct REAL NOT NULL DEFAULT 0,
    timed_attempts INTEGER NOT NULL DEFAULT 0,  -- attempts with a recorded time (raw totals; the average
                                                -- time per problem comes from the answers, analytics.problem_times)
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, topic_id)
);
CREATE TABLE IF NOT EXISTS attempt (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT NOT NULL,
    user_id INTEGER REFERENCES user(id),
    problem_id TEXT NOT NULL,
    response TEXT NOT NULL,      -- JSON
    correct INTEGER NOT NULL,
    time_sec REAL,               -- seconds on the question (tab visible), logged-in students' first solves
    hint_used INTEGER NOT NULL DEFAULT 0,   -- 1 if the student opened the hint before answering
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS attempt_client ON attempt(client_id, problem_id);
-- Logged-in students only: how often each opened each question. With `attempt` this shows who looked
-- and gave up, which a wrong answer never records. Feeds the per-problem difficulty data.
CREATE TABLE IF NOT EXISTS problem_view (
    user_id INTEGER NOT NULL REFERENCES user(id),
    problem_id TEXT NOT NULL,
    views INTEGER NOT NULL DEFAULT 1,
    first_viewed_at TEXT NOT NULL DEFAULT (datetime('now')),
    last_viewed_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, problem_id)
);
-- Live difficulty (app/rating.py). Student-derived, so it lives here and survives papers.db uploads.
CREATE TABLE IF NOT EXISTS rating_answer (      -- each student's first answer per question, counted once
    user_id INTEGER NOT NULL,
    problem_id TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, problem_id)
);
CREATE TABLE IF NOT EXISTS user_rating (
    user_id INTEGER PRIMARY KEY,
    theta REAL NOT NULL DEFAULT 0,               -- strength, same scale as problem_rating.b
    answers INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS problem_rating (
    problem_id TEXT PRIMARY KEY,
    b REAL NOT NULL,                             -- measured difficulty
    answers INTEGER NOT NULL DEFAULT 0,          -- first answers counted
    level INTEGER,                               -- shown 1/2/3 once answers >= MIN_ANSWERS; NULL = use the seed
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS mock (
    id TEXT PRIMARY KEY,
    client_id TEXT NOT NULL,
    user_id INTEGER REFERENCES user(id),
    kind TEXT NOT NULL CHECK (kind IN ('replay', 'generated')),
    paper_id TEXT,
    blueprint_id TEXT,
    title TEXT NOT NULL,
    problem_ids TEXT NOT NULL,   -- JSON list, in exam order
    sections TEXT NOT NULL,      -- JSON [{id, name, problem_ids}]
    duration_min INTEGER NOT NULL,
    scoring_rules TEXT,          -- JSON, frozen at start
    started_at REAL NOT NULL,    -- unix seconds
    deadline REAL NOT NULL,
    submitted_at REAL,
    auto_submitted INTEGER NOT NULL DEFAULT 0,
    held_back INTEGER NOT NULL DEFAULT 0,
    responses TEXT NOT NULL DEFAULT '{}',
    times TEXT NOT NULL DEFAULT '{}',
    flags TEXT NOT NULL DEFAULT '{}',
    result TEXT
);
CREATE TABLE IF NOT EXISTS note_page (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES user(id),
    problem_id TEXT NOT NULL,
    position INTEGER NOT NULL DEFAULT 0,
    title TEXT NOT NULL DEFAULT '',
    body TEXT NOT NULL DEFAULT '',          -- text with $maths$, as in the paper files
    sketch TEXT NOT NULL DEFAULT '{}',      -- JSON {h, strokes: [{c, w, p: [x, y, ...]}]}
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS note_page_user ON note_page(user_id, problem_id, position);
CREATE TABLE IF NOT EXISTS note_image (
    id TEXT PRIMARY KEY,                    -- random hex; the file is NOTES_DIR/<user_id>/<id>.<ext>
    page_id INTEGER NOT NULL REFERENCES note_page(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES user(id),
    ext TEXT NOT NULL,
    bytes INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS note_image_page ON note_image(page_id);
CREATE TABLE IF NOT EXISTS bookmark (
    user_id INTEGER NOT NULL REFERENCES user(id),
    problem_id TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',          -- optional one-line reminder, see app/bookmarks.py
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, problem_id)
);
-- A student's report of a problem with a question, handled on Review (see app/reports.py).
CREATE TABLE IF NOT EXISTS problem_report (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    problem_id TEXT NOT NULL,
    user_id INTEGER NOT NULL REFERENCES user(id),
    kind TEXT NOT NULL CHECK (kind IN ('mistake', 'answer', 'tags')),
    message TEXT NOT NULL DEFAULT '',
    suggested_tags TEXT NOT NULL DEFAULT '',        -- free text, for kind 'tags'
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved', 'dismissed')),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    closed_at TEXT
);
CREATE INDEX IF NOT EXISTS problem_report_open ON problem_report(status, problem_id);
CREATE TABLE IF NOT EXISTS thread_post (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    problem_id TEXT NOT NULL,
    user_id INTEGER NOT NULL REFERENCES user(id),
    parent_id INTEGER REFERENCES thread_post(id),   -- null for an answer; the answer, for a comment on it
    body TEXT NOT NULL,                             -- text with $maths$, see app/community.py
    deleted INTEGER NOT NULL DEFAULT 0,             -- kept as a placeholder while comments hang off it
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS thread_post_problem ON thread_post(problem_id, parent_id);
CREATE INDEX IF NOT EXISTS thread_post_parent ON thread_post(parent_id);
-- Notifications (app/community.py) are worked out from thread_post; this only remembers when each
-- student last opened them, so newer comments count as unread.
CREATE TABLE IF NOT EXISTS notification_seen (
    user_id INTEGER PRIMARY KEY REFERENCES user(id),
    seen_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS thread_vote (
    post_id INTEGER NOT NULL REFERENCES thread_post(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES user(id),
    value INTEGER NOT NULL CHECK (value IN (-1, 1)),
    PRIMARY KEY (post_id, user_id)
);
-- The problem bank's list as it was when a progress or bookmark filter was applied, so Previous/Next
-- keep walking it while solving changes what the filter would match now (see queries.save_nav_list).
-- Site traffic for Review > Site stats (app/sitestats.py). One row per visit: a browser's run of page
-- loads with no 30-minute gap. No IP address is kept; the referrer is only its host.
CREATE TABLE IF NOT EXISTS visit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT NOT NULL,                        -- the session cookie's cid
    user_id INTEGER,                                -- set once the visitor is logged in
    started_at TEXT NOT NULL DEFAULT (datetime('now')),
    last_seen_at TEXT NOT NULL DEFAULT (datetime('now')),
    pages INTEGER NOT NULL DEFAULT 0,
    active_sec REAL NOT NULL DEFAULT 0,             -- tab visible and in use, from the page heartbeat
    entry_page TEXT,                                -- route of the first page, e.g. /problem/<pid>
    referrer TEXT,                                  -- external host that sent the visitor, if any
    device TEXT                                     -- mobile / tablet / desktop
);
CREATE INDEX IF NOT EXISTS visit_client ON visit(client_id, last_seen_at);
CREATE INDEX IF NOT EXISTS visit_started ON visit(started_at);
CREATE TABLE IF NOT EXISTS page_daily (             -- page loads per route and IST day
    day TEXT NOT NULL,
    page TEXT NOT NULL,
    views INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, page)
);
CREATE TABLE IF NOT EXISTS nav_list (
    id TEXT PRIMARY KEY,                            -- hash of problem_ids: the same list shares a row
    problem_ids TEXT NOT NULL,                      -- JSON list, in the bank's order
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

JSON_COLUMNS = {
    "subject": ("aliases",),
    "paper": ("scoring_rules", "sections"),
    "topic": ("exams",),
    "problem": ("options", "answer", "topic_ids", "source", "review_notes"),
    "user": ("settings",),
    "attempt": ("response",),
    "problem_view": (),
    "mock": ("problem_ids", "sections", "scoring_rules", "responses", "times", "flags", "result"),
    "note_page": ("sketch",),
    "note_image": (),
    "bookmark": (),
    "thread_post": (),
    "problem_report": (),
    "thread_vote": (),
    "nav_list": ("problem_ids",),
}

PAPERS_TABLES = ("paper", "topic", "problem")

# Columns added after the first release, so an older database keeps working: (file, table, column, decl).
MIGRATIONS = [
    ("papers", "problem", "hint_latex", "TEXT"),
    ("papers", "paper", "source_file", "TEXT"),
    ("papers", "paper", "active", "INTEGER NOT NULL DEFAULT 1"),
    ("papers", "problem", "aptitude", "INTEGER NOT NULL DEFAULT 0"),
    ("papers", "paper", "subject_id", "TEXT"),
    ("papers", "topic", "subject_id", "TEXT"),
    ("main", "attempt", "time_sec", "REAL"),
    ("main", "attempt", "user_id", "INTEGER"),
    ("main", "attempt", "hint_used", "INTEGER NOT NULL DEFAULT 0"),
    ("main", "mock", "user_id", "INTEGER"),
    ("main", "user", "settings", "TEXT"),               # JSON, see app/settings.py
    ("main", "note_page", "from_problem_id", "TEXT"),   # where a running note was started, see app/notes.py
]

# User tables that once declared REFERENCES problem(id) / topic(id), now impossible across two files.
CROSS_FILE_TABLES = ("attempt", "note_page", "bookmark", "thread_post", "user_topic_stats")


def papers_schema(prefix=""):
    return (PAPERS_SCHEMA + PAPERS_TRIGGERS).replace("@", prefix)


def default_papers_path(path):
    """Where the questions live when the config doesn't say: papers.db beside app.db."""
    return Path(path).with_name("papers.db")


def _split_legacy(conn):
    """One-off: an app.db from before the split still holds paper/topic/problem. Copy them into
    papers.db, rebuild the user tables without the cross-file foreign keys, drop the old copies."""
    conn.execute("BEGIN")
    for table in PAPERS_TABLES:
        new = {r["name"] for r in conn.execute(f"PRAGMA papers.table_info({table})")}
        cols = ", ".join(r["name"] for r in conn.execute(f"PRAGMA main.table_info({table})") if r["name"] in new)
        conn.execute(f"INSERT OR IGNORE INTO papers.{table} ({cols}) SELECT {cols} FROM main.{table}")
    for table in CROSS_FILE_TABLES:
        row = conn.execute("SELECT sql FROM main.sqlite_master WHERE type = 'table' AND name = ?", (table,)).fetchone()
        if not row or not re.search(r"REFERENCES\s+(problem|topic)\b", row["sql"], re.I):
            continue
        sql = re.sub(r"\s+REFERENCES\s+(?:problem|topic)\s*\(\s*id\s*\)", "", row["sql"], flags=re.I)
        sql = re.sub(r"^\s*CREATE TABLE\s+\"?\w+\"?", f"CREATE TABLE {table}__new", sql, count=1, flags=re.I)
        conn.execute(f"DROP TABLE IF EXISTS main.{table}__new")
        conn.execute(sql)
        conn.execute(f"INSERT INTO main.{table}__new SELECT * FROM main.{table}")
        conn.execute(f"DROP TABLE main.{table}")
        conn.execute(f"ALTER TABLE main.{table}__new RENAME TO {table}")
    for table in ("problem", "topic", "paper"):
        conn.execute(f"DROP TABLE main.{table}")
    conn.commit()


def _allow_short_answers(conn):
    """One-off: a papers.db made before the SA type has a CHECK on problem.type that refuses it.
    SQLite can't change a CHECK in place, so build the table again and copy the rows across."""
    row = conn.execute("SELECT sql FROM papers.sqlite_master WHERE type = 'table' AND name = 'problem'").fetchone()
    if not row or "'SA'" in row["sql"]:
        return
    create = re.search(r"CREATE TABLE IF NOT EXISTS @problem \(.*?\n\);", PAPERS_SCHEMA, re.S).group(0)
    conn.execute("BEGIN")
    conn.execute(create.replace("IF NOT EXISTS @problem", "papers.problem__new"))
    old = {r["name"] for r in conn.execute("PRAGMA papers.table_info(problem)")}
    cols = ", ".join(r["name"] for r in conn.execute("PRAGMA papers.table_info(problem__new)") if r["name"] in old)
    conn.execute(f"INSERT INTO papers.problem__new ({cols}) SELECT {cols} FROM papers.problem")
    conn.execute("DROP TABLE papers.problem")
    conn.execute("ALTER TABLE papers.problem__new RENAME TO problem")
    conn.execute("CREATE INDEX IF NOT EXISTS papers.problem_status ON problem(status)")
    conn.commit()


# Database files whose schema and migrations this process has already run, so a request's
# connection doesn't redo them. Keyed by the files' identity: a deleted or replaced file
# (e.g. a freshly uploaded papers.db) is set up again.
_ready = set()


def _identity(path, papers_path):
    try:
        return tuple((str(p), os.stat(p).st_ino) for p in (path, papers_path))
    except FileNotFoundError:
        return None


def connect(path, papers_path=None):
    path = Path(path)
    papers_path = Path(papers_path) if papers_path else default_papers_path(path)
    for p in (path, papers_path):
        p.parent.mkdir(parents=True, exist_ok=True)
    known = _identity(path, papers_path)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("ATTACH DATABASE ? AS papers", (str(papers_path),))
    if known and known in _ready:
        conn.execute("PRAGMA foreign_keys = ON")
        return conn                                     # schema and migrations already done this process
    conn.execute("PRAGMA foreign_keys = OFF")          # off while tables are created, moved and rebuilt
    legacy = conn.execute("SELECT 1 FROM main.sqlite_master WHERE type = 'table' AND name = 'problem'").fetchone()
    if legacy:
        backup = path.with_name(path.name + ".before-papers-split")
        if not backup.exists():
            shutil.copy2(path, backup)
    conn.executescript(PAPERS_SCHEMA.replace("@", "papers."))
    _allow_short_answers(conn)
    conn.executescript(PAPERS_TRIGGERS.replace("@", "papers."))
    if legacy:
        _split_legacy(conn)
    conn.executescript(APP_SCHEMA)
    for schema, table, column, decl in MIGRATIONS:
        cols = {r["name"] for r in conn.execute(f"PRAGMA {schema}.table_info({table})")}
        if column not in cols:
            conn.execute(f"ALTER TABLE {schema}.{table} ADD COLUMN {column} {decl}")
    if "timed_attempts" not in {r["name"] for r in conn.execute("PRAGMA table_info(user_topic_stats)")}:
        # Before this column, every time on record came from a mock, where each answer was timed.
        conn.execute("ALTER TABLE user_topic_stats ADD COLUMN timed_attempts INTEGER NOT NULL DEFAULT 0")
        conn.execute("UPDATE user_topic_stats SET timed_attempts = attempted WHERE total_time_sec > 0")
    # A papers.db from before subjects (e.g. one exported for the website, with no paper files to
    # re-import) has every paper and topic unfiled: put them all under Mathematics, the only
    # subject there was.
    if conn.execute("SELECT 1 FROM papers.paper WHERE subject_id IS NULL UNION ALL "
                    "SELECT 1 FROM papers.topic WHERE subject_id IS NULL LIMIT 1").fetchone():
        conn.execute("INSERT OR IGNORE INTO papers.subject (id, name, description, aliases, position) "
                     "VALUES ('mathematics', 'Mathematics', '', '[]', 0)")
        conn.execute("UPDATE papers.paper SET subject_id = 'mathematics' WHERE subject_id IS NULL")
        conn.execute("UPDATE papers.topic SET subject_id = 'mathematics' WHERE subject_id IS NULL")
    # Indexed on columns added above, so it must run after the migration loop.
    conn.execute("CREATE INDEX IF NOT EXISTS attempt_user ON attempt(user_id, problem_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS mock_user ON mock(user_id)")
    conn.commit()
    conn.execute("PRAGMA foreign_keys = ON")
    _ready.add(_identity(path, papers_path))
    return conn


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"], current_app.config.get("PAPERS_DATABASE"))
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def decode(table, row):
    if row is None:
        return None
    d = dict(row)
    for col in JSON_COLUMNS[table]:
        if d.get(col) is not None:
            d[col] = json.loads(d[col])
    return d


def encode(table, values):
    out = dict(values)
    for col in JSON_COLUMNS[table]:
        if col in out and out[col] is not None:
            out[col] = json.dumps(out[col], ensure_ascii=False, separators=(",", ":"))
    return out


def insert(conn, table, values, replace=False):
    values = encode(table, values)
    cols = ", ".join(values)
    marks = ", ".join(f":{c}" for c in values)
    verb = "INSERT OR REPLACE" if replace else "INSERT"
    return conn.execute(f"{verb} INTO {table} ({cols}) VALUES ({marks})", values).lastrowid


def update(conn, table, row_id, values):
    values = encode(table, values)
    sets = ", ".join(f"{c} = :{c}" for c in values)
    conn.execute(f"UPDATE {table} SET {sets} WHERE id = :_id", {**values, "_id": row_id})


def get(conn, table, row_id):
    return decode(table, conn.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone())


def query(conn, table, sql="", params=()):
    return [decode(table, r) for r in conn.execute(f"SELECT * FROM {table} {sql}", params).fetchall()]
