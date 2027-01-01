"""Community thread under each problem: answers, votes and comments.

A thread opens only to logged-in students who have solved the problem (a correct
practice answer or a correct answer in a finished mock), so it can't spoil a
problem nobody has worked through yet. Anyone it is open to can post an answer,
vote answers up or down, and comment on an answer. Authors can edit or delete
their own posts; a Review admin (session["admin"]) can read any thread and delete
any post. Bodies use the same $maths$ text as the paper files.
"""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required

from . import db, queries
from .db import get_db
from .notes import _now

bp = Blueprint("community", __name__, url_prefix="/community")

MAX_ANSWER = 10000
MAX_COMMENT = 1000


def has_solved(conn, user_id, pid):
    if conn.execute("SELECT 1 FROM attempt WHERE user_id = ? AND problem_id = ? AND correct = 1 LIMIT 1",
                    (user_id, pid)).fetchone():
        return True
    for mock in db.query(conn, "mock", "WHERE user_id = ? AND result IS NOT NULL", (user_id,)):
        if any(q["problem_id"] == pid and q["outcome"] == "correct" for q in mock["result"]["questions"]):
            return True
    return False


def access(conn, pid):
    """"open" (can read and post), "admin" (can read and moderate, not post),
    "locked" (logged in, not solved yet) or "login"."""
    if current_user.is_authenticated and has_solved(conn, current_user.id, pid):
        return "open"
    if session.get("admin"):
        return "admin"
    return "locked" if current_user.is_authenticated else "login"


def author_name(row):
    return row["name"] or f"Student {row['user_id']}"


def thread_state(conn, pid):
    """What solve.html's community section needs."""
    count = conn.execute("SELECT COUNT(*) FROM thread_post WHERE problem_id = ? AND parent_id IS NULL "
                         "AND deleted = 0", (pid,)).fetchone()[0]
    state = {"access": access(conn, pid), "count": count, "answers": [],
             "max_answer": MAX_ANSWER, "max_comment": MAX_COMMENT}
    if state["access"] not in ("open", "admin"):
        return state

    me = current_user.id if current_user.is_authenticated else None
    rows = conn.execute(
        "SELECT p.*, u.name, COALESCE((SELECT SUM(value) FROM thread_vote v WHERE v.post_id = p.id), 0) AS score, "
        "(SELECT value FROM thread_vote v WHERE v.post_id = p.id AND v.user_id = ?) AS my_vote "
        "FROM thread_post p JOIN user u ON u.id = p.user_id WHERE p.problem_id = ? ORDER BY p.id",
        (me, pid)).fetchall()
    answers, comments = {}, {}
    for r in rows:
        post = {"id": r["id"], "body": r["body"], "author": author_name(r), "mine": r["user_id"] == me,
                "deleted": bool(r["deleted"]), "created_at": r["created_at"],
                "edited": r["updated_at"] != r["created_at"], "score": r["score"], "my_vote": r["my_vote"] or 0}
        if r["parent_id"] is None:
            answers[r["id"]] = {**post, "comments": []}
        elif not r["deleted"]:
            comments.setdefault(r["parent_id"], []).append(post)
    for aid, cs in comments.items():
        if aid in answers:
            answers[aid]["comments"] = cs
    # A deleted answer stays only as a placeholder for the comments under it.
    shown = [a for a in answers.values() if not a["deleted"] or a["comments"]]
    shown.sort(key=lambda a: (a["deleted"], -a["score"], a["id"]))
    state["answers"] = shown
    return state


# ---------------------------------------------------------------- posting

def _done(pid, anchor="community", **json):
    if request.accept_mimetypes.best == "application/json":
        return jsonify(**json)
    return redirect(url_for("main.solve", pid=pid) + "#" + anchor)


def _fail(pid, message, status=400):
    if request.accept_mimetypes.best == "application/json":
        return jsonify(error=message), status
    flash(message, "error")
    return redirect(url_for("main.solve", pid=pid) + "#community")


def _clean(raw, limit, what):
    body = (raw or "").replace("\r\n", "\n").strip()
    if not body:
        raise ValueError(f"Write something before posting your {what}.")
    if len(body) > limit:
        raise ValueError(f"A {what} holds at most {limit} characters.")
    return body


def _post_or_404(conn, post_id):
    row = conn.execute("SELECT * FROM thread_post WHERE id = ?", (post_id,)).fetchone()
    if row is None or row["deleted"]:
        abort(404)
    return row


def _require_open(conn, pid):
    if queries.get_published_problem(conn, pid) is None:
        abort(404)
    if access(conn, pid) != "open":
        abort(403)


@bp.post("/<pid>/answers")
def answer(pid):
    conn = get_db()
    _require_open(conn, pid)
    try:
        body = _clean(request.form.get("body"), MAX_ANSWER, "answer")
    except ValueError as e:
        return _fail(pid, str(e))
    now = _now()
    post_id = db.insert(conn, "thread_post", {"problem_id": pid, "user_id": current_user.id, "parent_id": None,
                                              "body": body, "created_at": now, "updated_at": now})
    conn.commit()
    return _done(pid, f"post-{post_id}", id=post_id)


@bp.post("/post/<int:post_id>/comments")
def comment(post_id):
    conn = get_db()
    parent = _post_or_404(conn, post_id)
    if parent["parent_id"] is not None:
        abort(400)          # comments hang off answers only
    pid = parent["problem_id"]
    _require_open(conn, pid)
    try:
        body = _clean(request.form.get("body"), MAX_COMMENT, "comment")
    except ValueError as e:
        return _fail(pid, str(e))
    now = _now()
    cid = db.insert(conn, "thread_post", {"problem_id": pid, "user_id": current_user.id, "parent_id": post_id,
                                          "body": body, "created_at": now, "updated_at": now})
    conn.commit()
    return _done(pid, f"post-{cid}", id=cid)


@bp.post("/post/<int:post_id>/vote")
def vote(post_id):
    """value=1 or -1 votes; voting the same way again (or value=0) takes the vote back."""
    conn = get_db()
    post = _post_or_404(conn, post_id)
    pid = post["problem_id"]
    _require_open(conn, pid)
    if post["parent_id"] is not None:
        abort(400)          # votes are on answers
    if post["user_id"] == current_user.id:
        return _fail(pid, "You can't vote on your own answer.", 403)
    try:
        value = int(request.form.get("value", "0"))
    except ValueError:
        value = 0
    if value not in (-1, 0, 1):
        abort(400)
    uid = current_user.id
    current = conn.execute("SELECT value FROM thread_vote WHERE post_id = ? AND user_id = ?",
                           (post_id, uid)).fetchone()
    if value == 0 or (current and current["value"] == value):
        conn.execute("DELETE FROM thread_vote WHERE post_id = ? AND user_id = ?", (post_id, uid))
        value = 0
    else:
        conn.execute("INSERT INTO thread_vote (post_id, user_id, value) VALUES (?, ?, ?) "
                     "ON CONFLICT (post_id, user_id) DO UPDATE SET value = excluded.value", (post_id, uid, value))
    conn.commit()
    score = conn.execute("SELECT COALESCE(SUM(value), 0) FROM thread_vote WHERE post_id = ?", (post_id,)).fetchone()[0]
    return _done(pid, f"post-{post_id}", score=score, my_vote=value)


@bp.post("/post/<int:post_id>/edit")
def edit(post_id):
    conn = get_db()
    post = _post_or_404(conn, post_id)
    pid = post["problem_id"]
    _require_open(conn, pid)
    if post["user_id"] != current_user.id:
        abort(403)
    is_answer = post["parent_id"] is None
    try:
        body = _clean(request.form.get("body"), MAX_ANSWER if is_answer else MAX_COMMENT,
                      "answer" if is_answer else "comment")
    except ValueError as e:
        return _fail(pid, str(e))
    if body != post["body"]:
        conn.execute("UPDATE thread_post SET body = ?, updated_at = ? WHERE id = ?", (body, _now(), post_id))
        conn.commit()
    return _done(pid, f"post-{post_id}", id=post_id)


@bp.post("/post/<int:post_id>/delete")
def delete(post_id):
    """The author, or a Review admin, removes a post. Comments and votes on a deleted answer
    stay in the table; the answer shows as a placeholder while it still has comments."""
    conn = get_db()
    post = _post_or_404(conn, post_id)
    pid = post["problem_id"]
    mine = current_user.is_authenticated and post["user_id"] == current_user.id
    if not (mine or session.get("admin")):
        abort(403)
    conn.execute("UPDATE thread_post SET deleted = 1, body = '', updated_at = ? WHERE id = ?", (_now(), post_id))
    conn.commit()
    return _done(pid, "community", deleted=True)


# ---------------------------------------------------------------- notifications

NOTIFY_LIMIT = 50
_FOR_ME = ("FROM thread_post c JOIN thread_post a ON a.id = c.parent_id JOIN user u ON u.id = c.user_id "
           "WHERE a.deleted = 0 AND c.deleted = 0 AND c.user_id != :me "
           "AND (a.user_id = :me OR EXISTS (SELECT 1 FROM thread_post m WHERE m.parent_id = a.id "
           "AND m.user_id = :me AND m.deleted = 0 AND m.id < c.id))")


def _seen_at(conn, user_id):
    row = conn.execute("SELECT seen_at FROM notification_seen WHERE user_id = ?", (user_id,)).fetchone()
    return row["seen_at"] if row else ""


def unread_count(conn, user_id):
    return conn.execute(f"SELECT COUNT(*) {_FOR_ME} AND c.created_at > :seen",
                        {"me": user_id, "seen": _seen_at(conn, user_id)}).fetchone()[0]


def notifications(conn, user_id):
    from . import source_label
    seen = _seen_at(conn, user_id)
    rows = conn.execute(
        f"SELECT c.id, c.problem_id, c.body, c.created_at, c.user_id, u.name, a.body AS answer_body, "
        f"a.user_id = :me AS on_mine {_FOR_ME} ORDER BY c.created_at DESC, c.id DESC LIMIT :limit",
        {"me": user_id, "limit": NOTIFY_LIMIT}).fetchall()
    out = []
    for r in rows:
        problem = db.get(conn, "problem", r["problem_id"])
        if problem is None:
            continue
        out.append({"who": author_name(r), "problem": source_label(problem), "snippet": snippet(r["body"]),
                    "answer": snippet(r["answer_body"]), "created_at": r["created_at"],
                    "on_mine": bool(r["on_mine"]), "unread": r["created_at"] > seen,
                    "url": url_for("main.solve", pid=r["problem_id"]) + f"#post-{r['id']}"})
    return out


def mark_seen(conn, user_id):
    conn.execute("INSERT INTO notification_seen (user_id, seen_at) VALUES (?, ?) "
                 "ON CONFLICT(user_id) DO UPDATE SET seen_at = excluded.seen_at", (user_id, _now()))


@bp.get("/notifications")
@login_required
def notifications_page():
    conn = get_db()
    items = notifications(conn, current_user.id)
    mark_seen(conn, current_user.id)
    conn.commit()
    return render_template("notifications.html", items=items)


def header_state():
    """For base.html: the unread count on the header's bell (logged-in students only)."""
    if not current_user.is_authenticated:
        return {}
    try:
        return {"unread_notifications": unread_count(get_db(), current_user.id)}
    except Exception:
        return {}


SNIPPET = 160


def snippet(body):
    """The start of a post for a list, cut so it never ends inside a $maths$ span."""
    from .mathrender import MATH_RE
    text = " ".join(body.split())
    if len(text) <= SNIPPET:
        return text
    cut = SNIPPET
    for m in MATH_RE.finditer(text):
        if m.start() < cut < m.end():
            cut = m.start()
            break
    return text[:cut].rstrip() + " …"


def my_posts(conn, user_id):
    """The profile's list of a student's own answers and comments, newest first."""
    from . import source_label
    rows = conn.execute(
        "SELECT p.*, COALESCE((SELECT SUM(value) FROM thread_vote v WHERE v.post_id = p.id), 0) AS score, "
        "(SELECT COUNT(*) FROM thread_post c WHERE c.parent_id = p.id AND c.deleted = 0) AS replies "
        "FROM thread_post p WHERE p.user_id = ? AND p.deleted = 0 ORDER BY p.created_at DESC, p.id DESC",
        (user_id,)).fetchall()
    posts = []
    for r in rows:
        problem = db.get(conn, "problem", r["problem_id"])
        if problem is None:
            continue
        posts.append({"id": r["id"], "kind": "answer" if r["parent_id"] is None else "comment",
                      "problem": source_label(problem), "snippet": snippet(r["body"]),
                      "url": url_for("main.solve", pid=r["problem_id"]) + f"#post-{r['id']}",
                      "score": r["score"], "replies": r["replies"], "created_at": r["created_at"],
                      "edited": r["updated_at"] != r["created_at"]})
    return posts
