"""Bookmarks: flag a problem to come back to, with an optional short note.

One row per (user, problem). The note is a single reminder ("revisit after
compactness", "answer key looks wrong") capped at MAX_NOTE characters; longer
working belongs in the notebook. Bookmarks are private to the logged-in user.
"""

import functools

from flask import Blueprint, jsonify, render_template, request, url_for
from flask_login import current_user, login_required

from . import db, queries, subjects
from .db import get_db
from .notes import _now

bp = Blueprint("bookmarks", __name__, url_prefix="/bookmarks")

MAX_NOTE = 500


def api_login_required(view):
    """Like login_required, but answers 401 JSON instead of redirecting the fetch."""
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify(error="Log in to bookmark problems."), 401
        return view(*args, **kwargs)
    return wrapped


def clean_note(raw):
    if not isinstance(raw, str):
        raise ValueError("note must be text")
    note = raw.replace("\r\n", "\n").strip()
    if len(note) > MAX_NOTE:
        raise ValueError(f"A bookmark note holds at most {MAX_NOTE} characters; use the notebook for longer working.")
    return note


def state_for(conn, pid):
    """What static/js/bookmarks.js needs on the Solve page."""
    if not current_user.is_authenticated:
        return {"loggedIn": False}
    row = conn.execute("SELECT note FROM bookmark WHERE user_id = ? AND problem_id = ?",
                       (current_user.id, pid)).fetchone()
    return {"loggedIn": True, "bookmarked": row is not None, "note": row["note"] if row else "",
            "url": url_for("bookmarks.api", pid=pid), "maxNote": MAX_NOTE}


# ---------------------------------------------------------------- JSON API (used by bookmarks.js)

@bp.route("/api/<pid>", methods=["PUT", "DELETE"])
@api_login_required
def api(pid):
    """PUT bookmarks the problem (body {"note": "..."} is optional; leaving it out keeps any
    existing note). DELETE removes the bookmark and its note."""
    conn = get_db()
    uid = current_user.id
    if request.method == "DELETE":
        conn.execute("DELETE FROM bookmark WHERE user_id = ? AND problem_id = ?", (uid, pid))
        conn.commit()
        return jsonify(bookmarked=False, note="")

    body = request.get_json(silent=True)
    if body is not None and not isinstance(body, dict):
        return jsonify(error="Send the note as a JSON object."), 400
    body = body or {}
    existing = conn.execute("SELECT note FROM bookmark WHERE user_id = ? AND problem_id = ?",
                            (uid, pid)).fetchone()
    if existing is None and queries.get_published_problem(conn, pid) is None:
        return jsonify(error="That problem isn't available."), 404
    try:
        note = clean_note(body["note"]) if "note" in body else (existing["note"] if existing else "")
    except ValueError as e:
        return jsonify(error=str(e)), 400
    now = _now()
    conn.execute(
        "INSERT INTO bookmark (user_id, problem_id, note, created_at, updated_at) VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT (user_id, problem_id) DO UPDATE SET note = excluded.note, updated_at = excluded.updated_at",
        (uid, pid, note, now, now))
    conn.commit()
    return jsonify(bookmarked=True, note=note)


# ---------------------------------------------------------------- Bookmarks screen

@bp.get("")
@login_required
def index():
    conn = get_db()
    rows = conn.execute("SELECT problem_id, note, updated_at FROM bookmark WHERE user_id = ?",
                        (current_user.id,)).fetchall()
    # Only problems that can still be opened; a bookmark on a since-hidden problem stays
    # in the table (so it returns if the problem is republished) but isn't listed.
    # Only the current subject's: the others are listed when the student switches to their subject.
    filed, subject = subjects.subject_of_paper(conn), subjects.current_id()
    items, elsewhere = [], 0
    for r in rows:
        problem = queries.get_published_problem(conn, r["problem_id"])
        if problem and filed.get(problem["paper_id"]) != subject:
            elsewhere += 1
        elif problem:
            items.append({"problem": problem, "note": r["note"], "updated_at": r["updated_at"]})
    items.sort(key=lambda i: queries.sort_key(i["problem"]))
    return render_template("bookmarks.html", items=items, names=queries.topic_names(conn), max_note=MAX_NOTE,
                           elsewhere=elsewhere)
