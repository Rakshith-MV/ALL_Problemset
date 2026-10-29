"""Reports: a logged-in student flags a problem with a question, and it waits on Review.

Three kinds: a mistake in the question itself (typo, missing condition, wrong figure or options),
an answer key that looks wrong, and topic tags that are wrong or missing (with the tags they would
suggest). A report doesn't hide the question; an admin reads it on Review > User reports or in the
question's editor, fixes the question there, and marks the report resolved or dismissed.

One open report per student, question and kind: sending another updates it. MAX_PER_DAY caps how
many a student can send, so the list stays usable.
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from . import db, queries
from .admin import admin_required
from .db import get_db
from .notes import _now

bp = Blueprint("reports", __name__)

KINDS = {
    "mistake": "Mistake in the question",
    "answer": "Wrong answer",
    "tags": "Wrong or missing tags",
}
KIND_HINTS = {
    "mistake": "A typo, a missing condition, a wrong figure or options…",
    "answer": "What you think the answer should be, and why.",
    "tags": "Which tags are wrong, or which topics it should have.",
}
STATUSES = ("open", "resolved", "dismissed")
MAX_MESSAGE = 2000
MAX_TAGS = 300
MAX_PER_DAY = 20


def state_for(conn, pid):
    """What the report form on Solve needs: the student's own open reports on this question."""
    if not current_user.is_authenticated:
        return {"loggedIn": False}
    rows = conn.execute("SELECT kind, created_at FROM problem_report WHERE user_id = ? AND problem_id = ? "
                        "AND status = 'open' ORDER BY id", (current_user.id, pid)).fetchall()
    return {"loggedIn": True, "open": [{"kind": r["kind"], "label": KINDS[r["kind"]], "created_at": r["created_at"]}
                                       for r in rows],
            "kinds": KINDS, "hints": KIND_HINTS, "maxMessage": MAX_MESSAGE, "maxTags": MAX_TAGS}


def open_count(conn):
    return conn.execute("SELECT COUNT(*) FROM problem_report WHERE status = 'open'").fetchone()[0]


def for_problem(conn, pid, status="open"):
    return _with_reporters(conn, conn.execute(
        "SELECT * FROM problem_report WHERE problem_id = ? AND status = ? ORDER BY id", (pid, status)).fetchall())


def _with_reporters(conn, rows):
    names, out = {}, []
    for r in rows:
        if r["user_id"] not in names:
            u = conn.execute("SELECT name, email FROM user WHERE id = ?", (r["user_id"],)).fetchone()
            names[r["user_id"]] = (u["name"] or u["email"]) if u else "deleted account"
        out.append({**dict(r), "reporter": names[r["user_id"]], "label": KINDS[r["kind"]]})
    return out


def clean(form):
    """The submitted form -> (kind, message, suggested_tags); ValueError with a message for the student."""
    kind = form.get("kind", "")
    if kind not in KINDS:
        raise ValueError("Choose what kind of problem you found.")
    message = (form.get("message") or "").replace("\r\n", "\n").strip()
    tags = " ".join((form.get("suggested_tags") or "").split()) if kind == "tags" else ""
    if len(message) > MAX_MESSAGE:
        raise ValueError(f"Keep the description under {MAX_MESSAGE} characters.")
    if len(tags) > MAX_TAGS:
        raise ValueError(f"Keep the suggested tags under {MAX_TAGS} characters.")
    if not message and not tags:
        raise ValueError("Describe the problem" + (" or suggest the tags" if kind == "tags" else "") + ".")
    return kind, message, tags


# ---------------------------------------------------------------- students: send a report (from Solve)

@bp.post("/problem/<pid>/report")
def submit(pid):
    back = url_for("main.solve", pid=pid) + "#report"
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login", next=back))
    conn = get_db()
    if queries.get_published_problem(conn, pid) is None:
        abort(404)
    try:
        kind, message, tags = clean(request.form)
    except ValueError as e:
        flash(str(e), "report-error")
        return redirect(back)
    uid, now = current_user.id, _now()
    existing = conn.execute("SELECT id FROM problem_report WHERE user_id = ? AND problem_id = ? AND kind = ? "
                            "AND status = 'open'", (uid, pid, kind)).fetchone()
    if existing:
        conn.execute("UPDATE problem_report SET message = ?, suggested_tags = ?, updated_at = ? WHERE id = ?",
                     (message, tags, now, existing["id"]))
        flash("Your report was updated. Thanks, it's waiting for review.", "report-ok")
    else:
        recent = conn.execute("SELECT COUNT(*) FROM problem_report WHERE user_id = ? "
                              "AND created_at >= datetime('now', '-1 day')", (uid,)).fetchone()[0]
        if recent >= MAX_PER_DAY:
            flash(f"You've sent {MAX_PER_DAY} reports in the last day; please try again tomorrow.", "report-error")
            return redirect(back)
        db.insert(conn, "problem_report", {"problem_id": pid, "user_id": uid, "kind": kind, "message": message,
                                           "suggested_tags": tags, "created_at": now, "updated_at": now})
        flash("Thanks, your report was sent for review.", "report-ok")
    conn.commit()
    return redirect(back)


# ---------------------------------------------------------------- Review: read and close reports

@bp.get("/review/reports")
@admin_required
def review_list():
    conn = get_db()
    status = request.args.get("status", "open")
    if status not in STATUSES:
        status = "open"
    kind = request.args.get("kind", "")
    sql, params = "WHERE status = ?", [status]
    if kind in KINDS:
        sql += " AND kind = ?"
        params.append(kind)
    rows = _with_reporters(conn, conn.execute(f"SELECT * FROM problem_report {sql} ORDER BY id DESC",
                                              params).fetchall())
    # Grouped by question, the question with the newest report first.
    groups, problems = {}, {}
    for r in rows:
        groups.setdefault(r["problem_id"], []).append(r)
        if r["problem_id"] not in problems:
            problems[r["problem_id"]] = db.get(conn, "problem", r["problem_id"])
    counts = dict(conn.execute("SELECT status, COUNT(*) FROM problem_report GROUP BY status").fetchall())
    return render_template("review_reports.html", groups=groups, problems=problems, status=status, kind=kind,
                           counts=counts, kinds=KINDS, names=queries.topic_names(conn))


@bp.post("/review/reports/<int:rid>")
@admin_required
def review_update(rid):
    conn = get_db()
    if conn.execute("SELECT 1 FROM problem_report WHERE id = ?", (rid,)).fetchone() is None:
        abort(404)
    status = {"resolve": "resolved", "dismiss": "dismissed", "reopen": "open"}.get(request.form.get("action"))
    if status is None:
        abort(400)
    now = _now()
    conn.execute("UPDATE problem_report SET status = ?, updated_at = ?, closed_at = ? WHERE id = ?",
                 (status, now, None if status == "open" else now, rid))
    conn.commit()
    flash({"resolved": "Marked resolved.", "dismissed": "Dismissed.", "open": "Reopened."}[status], "ok")
    nxt = request.form.get("next") or ""
    return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("reports.review_list"))
