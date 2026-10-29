"""In-memory caches of the question data (published questions, topics, filter choices, typeset maths).

That data only changes when papers are synced or a question is edited on Review, but every page used
to load and decode all of it again. Each entry here is tagged with papers.meta's version, which
triggers in db.py bump on any change to a paper, topic, question or rendered formula, so a cached
value is rebuilt on the first request after a change, whichever code path made it (and in every
worker process). Checking costs one tiny query.
"""

import threading

_lock = threading.Lock()
_entries = {}          # (papers database file, name) -> (version, value)


def _state(conn):
    file = next((r["file"] for r in conn.execute("PRAGMA database_list") if r["name"] == "papers"), "")
    try:
        row = conn.execute("SELECT value FROM papers.meta WHERE key = 'version'").fetchone()
    except Exception:          # a database from before the version table: never cache
        row = None
    return file, (row[0] if row else None)


def memo(conn, name, build):
    """build()'s value, reused until the papers change. Values are shared between requests,
    so callers must not modify them (or must copy first)."""
    file, version = _state(conn)
    key = (file, name)
    hit = _entries.get(key)
    if hit is not None and version is not None and hit[0] == version:
        return hit[1]
    value = build()
    # Inside an open transaction the version may belong to changes that are then rolled back.
    if version is not None and not conn.in_transaction:
        with _lock:
            _entries[key] = (version, value)
    return value


def clear():
    with _lock:
        _entries.clear()
