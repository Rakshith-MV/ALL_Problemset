"""Subjects: the broad areas (Mathematics, Physics, ...) a student practises in.

data/subjects.yaml lists the subjects, each with its own two-level topic tree. Every
paper is filed under one subject, from the `subject:` line in its front matter (matched
against each subject's id, name and aliases). A visitor works in one subject at a time:
Browse, Mock exams, Profile, Bookmarks and the Notebook show only that subject's papers.

The choice is kept with the other settings (on the account when logged in, else in the
session; see app/settings.py). Until someone chooses, they see the first subject that has
published questions, and the pages say so with a link to the Subjects page.
"""

import re
from pathlib import Path

import yaml
from flask import Blueprint, g, redirect, render_template, request, url_for

from . import db
from .db import get_db

bp = Blueprint("subjects", __name__)

# A subjects file in the old format (a bare topic tree, no subjects) is filed under this one.
DEFAULT_SUBJECT = {"id": "mathematics", "name": "Mathematics", "description": "", "aliases": []}
SUBJECT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,60}$")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")[:60] or DEFAULT_SUBJECT["id"]


def read_file(path):
    """data/subjects.yaml -> [{id, name, description, aliases, topics}]. Also takes the old
    topics.yaml format, a bare topic tree, which becomes the default subject's tree."""
    path = Path(path)
    tree = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else []
    tree = tree or []
    if tree and not any("topics" in entry for entry in tree):
        return [{**DEFAULT_SUBJECT, "topics": tree}]
    return [{"id": str(s["id"]), "name": s.get("name") or str(s["id"]), "description": s.get("description") or "",
             "aliases": [str(a) for a in s.get("aliases") or []], "topics": s.get("topics") or []}
            for s in tree]


def resolve(conn, label):
    """A paper's `subject:` text -> (subject id, created). Matches a subject's id, name or
    alias, ignoring case; an unknown subject is created, named as written. No subject at all
    means the first subject listed."""
    rows = db.query(conn, "subject", "ORDER BY position, rowid")
    if not label or not str(label).strip():
        if rows:
            return rows[0]["id"], False
        label = DEFAULT_SUBJECT["name"]
    wanted = str(label).strip().casefold()
    for s in rows:
        if wanted in {s["id"].casefold(), s["name"].casefold(), *(a.casefold() for a in s["aliases"] or [])}:
            return s["id"], False
    sid = slug(label)
    if db.get(conn, "subject", sid):
        return sid, False
    position = (rows[-1]["position"] + 1) if rows else 0
    db.insert(conn, "subject", {"id": sid, "name": str(label).strip(), "description": "",
                                "aliases": [], "position": position})
    return sid, True


def all_subjects(conn):
    """Every subject, in file order, with how many questions are live in each and its top-level topics."""
    from .queries import HIDDEN_FILTER_TOPICS
    counts = dict(conn.execute(
        "SELECT paper.subject_id, COUNT(*) FROM problem JOIN paper ON paper.id = problem.paper_id "
        "WHERE problem.status = 'published' AND paper.active = 1 GROUP BY paper.subject_id").fetchall())
    papers = dict(conn.execute(
        "SELECT subject_id, COUNT(*) FROM paper WHERE active = 1 AND id IN "
        "(SELECT paper_id FROM problem WHERE status = 'published') GROUP BY subject_id").fetchall())
    exams = {}
    for row in conn.execute("SELECT DISTINCT subject_id, exam FROM paper WHERE active = 1 AND id IN "
                            "(SELECT paper_id FROM problem WHERE status = 'published') ORDER BY exam"):
        exams.setdefault(row["subject_id"], []).append(row["exam"])
    areas = {}
    for t in db.query(conn, "topic", "WHERE parent_id IS NULL ORDER BY rowid"):
        if t["id"] not in HIDDEN_FILTER_TOPICS:
            areas.setdefault(t["subject_id"], []).append(t["name"])
    return [{**s, "questions": counts.get(s["id"], 0), "papers": papers.get(s["id"], 0),
             "exams": exams.get(s["id"], []), "areas": areas.get(s["id"], [])}
            for s in db.query(conn, "subject", "ORDER BY position, rowid")]


def subject_of_paper(conn):
    """{paper_id: subject_id} for every paper."""
    return dict(conn.execute("SELECT id, subject_id FROM paper").fetchall())


def _default(subjects):
    return next((s for s in subjects if s["questions"]), subjects[0] if subjects else None)


def current():
    """The subject this visitor is working in (cached for the request): a subject row, plus
    `chosen` (False while they're only seeing the default)."""
    if "subject" not in g:
        from . import settings
        subjects = all_subjects(get_db())
        wanted = settings.current().get("subject")
        picked = next((s for s in subjects if s["id"] == wanted), None)
        g.subject = dict(picked, chosen=True) if picked else (dict(_default(subjects), chosen=False)
                                                             if subjects else None)
        g.subjects = subjects
    return g.subject


def current_id():
    s = current()
    return s["id"] if s else None


def choose(subject_id):
    """Make subject_id this visitor's subject. Returns False for an unknown subject."""
    from . import settings
    if not SUBJECT_ID_RE.match(subject_id or "") or not db.get(get_db(), "subject", subject_id):
        return False
    settings.save({**settings.current(), "subject": subject_id})
    g.pop("subject", None)
    return True


def follow_problem(problem):
    """Opening a question from another subject (a shared link, a bookmark) switches to that
    subject, so Previous/Next and the filters make sense around it."""
    sid = subject_of_paper(get_db()).get(problem.get("paper_id"))
    if sid and sid != current_id():
        choose(sid)


def template_context():
    s = current()
    return {"current_subject": s, "all_subjects": g.get("subjects", [])}


def _safe_next(url):
    return url if url and url.startswith("/") and not url.startswith("//") else None


@bp.route("/subjects", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if choose(request.form.get("subject", "")):
            return redirect(_safe_next(request.form.get("next")) or url_for("main.browse"))
        return render_template("subjects.html", error="Pick one of the subjects below.",
                               next=_safe_next(request.form.get("next"))), 400
    current()
    return render_template("subjects.html", error=None, next=_safe_next(request.args.get("next")))
