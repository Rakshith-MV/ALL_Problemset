"""Keep the database in step with data/papers/*.md.

The markdown files are the source of truth. Before handling a request the app
checks (at most once per SYNC_INTERVAL seconds) whether any file was added,
changed or removed, and if so re-imports. So adding a paper is: drop a .md file
into data/papers/ (or upload it on the Review screen) and reload the page.

Rules:
- A file that fails to parse is reported on the Review screen and skipped; the
  other papers still load, and the broken paper's questions keep their last
  good version.
- A question edited on the Review screen is never overwritten by the file
  (use "Reset to file version" on Review to take the file's version again).
- A question removed from its file, or a paper whose file is deleted, is
  hidden (status "draft", paper marked inactive) rather than deleted, so
  student attempts and mock results that refer to it stay intact.
- Topics a file uses that aren't in data/subjects.yaml are created
  automatically under the paper's subject, named from their id, and listed as warnings.
- Each paper is filed under the subject its `subject:` line names (see app/subjects.py);
  a subject that isn't in data/subjects.yaml is created and listed as a warning.
"""

import json
import sqlite3
import subprocess
import sys
import threading
import time
from pathlib import Path

import yaml

from . import db, mathrender, subjects

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ingest"))
from parse_latex_md import PaperFormatError, parse_paper_md  # noqa: E402


def _title_from_id(slug):
    return slug.replace("-", " ").replace("_", " ").capitalize()


def load_topics(conn, subjects_file):
    """Write the subjects and their topic trees from data/subjects.yaml."""
    for position, subj in enumerate(subjects.read_file(subjects_file)):
        conn.execute("INSERT INTO subject (id, name, description, aliases, position) VALUES (?, ?, ?, ?, ?) "
                     "ON CONFLICT(id) DO UPDATE SET name = excluded.name, description = excluded.description, "
                     "aliases = excluded.aliases, position = excluded.position",
                     (subj["id"], subj["name"], subj["description"], json.dumps(subj["aliases"]), position))
        for top in subj["topics"]:
            conn.execute("INSERT INTO topic (id, name, parent_id, exams, subject_id) VALUES (?, ?, NULL, '[]', ?) "
                         "ON CONFLICT(id) DO UPDATE SET name = excluded.name, parent_id = NULL, "
                         "subject_id = excluded.subject_id",
                         (top["id"], top["name"], subj["id"]))
            for child in top.get("children", []):
                cid = f"{top['id']}/{child['id']}"
                conn.execute("INSERT INTO topic (id, name, parent_id, exams, subject_id) VALUES (?, ?, ?, '[]', ?) "
                             "ON CONFLICT(id) DO UPDATE SET name = excluded.name, parent_id = excluded.parent_id, "
                             "subject_id = excluded.subject_id",
                             (cid, child["name"], top["id"], subj["id"]))


def _listed_topic_ids(subjects_file):
    return {i for subj in subjects.read_file(subjects_file) for top in subj["topics"]
            for i in [top["id"]] + [f"{top['id']}/{c['id']}" for c in top.get("children", [])]}


def ensure_topics(conn, topic_ids, subject_id=None):
    """Create any unknown topics (and their parents) in subject_id's tree. Returns the ids created."""
    known = {r["id"] for r in conn.execute("SELECT id FROM topic")}
    created = []
    for tid in topic_ids:
        parts = tid.split("/")
        if parts[0] not in known:
            conn.execute("INSERT INTO topic (id, name, parent_id, exams, subject_id) VALUES (?, ?, NULL, '[]', ?)",
                         (parts[0], _title_from_id(parts[0]), subject_id))
            known.add(parts[0])
            created.append(parts[0])
        if len(parts) > 1 and tid not in known:
            parent = conn.execute("SELECT subject_id FROM topic WHERE id = ?", (parts[0],)).fetchone()
            conn.execute("INSERT INTO topic (id, name, parent_id, exams, subject_id) VALUES (?, ?, ?, '[]', ?)",
                         (tid, _title_from_id(parts[-1]), parts[0], parent["subject_id"] if parent else subject_id))
            known.add(tid)
            created.append(tid)
    return created


def hide_problem(conn, problem, reason):
    if problem["status"] == "draft" and reason in (problem["review_notes"] or []):
        return False
    notes = [n for n in (problem["review_notes"] or []) if n != reason] + [reason]
    db.update(conn, "problem", problem["id"], {"status": "draft", "review_notes": notes})
    return True


def import_paper(conn, paper, problems, file_name):
    """Write one parsed paper. Returns per-file counts and warnings."""
    stats = {"inserted": 0, "refreshed": 0, "kept_edits": 0, "hidden": 0, "warnings": []}
    subject_id, new_subject = subjects.resolve(conn, paper.get("subject"))
    if new_subject:
        stats["warnings"].append(f"New subject created: {paper['subject']!r} (add it to data/subjects.yaml, "
                                 "or use the name or an alias of a listed subject)")
    used = sorted({t for p in problems for t in p["topic_ids"]})
    created = ensure_topics(conn, used, subject_id)
    if created:
        stats["warnings"].append("New topics created (add names in data/subjects.yaml if you like): "
                                 + ", ".join(created))

    db.insert(conn, "paper", {**paper, "subject_id": subject_id, "source_file": file_name, "active": 1},
              replace=True)
    in_file = set()
    for p in problems:
        in_file.add(p["id"])
        existing = conn.execute("SELECT edited FROM problem WHERE id = ?", (p["id"],)).fetchone()
        if existing is None:
            db.insert(conn, "problem", p)
            stats["inserted"] += 1
        elif existing["edited"]:
            stats["kept_edits"] += 1
        else:
            db.update(conn, "problem", p["id"], p)
            stats["refreshed"] += 1

    for old in db.query(conn, "problem", "WHERE paper_id = ?", (paper["id"],)):
        if old["id"] not in in_file and hide_problem(conn, old, f"No longer in {file_name}; hidden."):
            stats["hidden"] += 1
    return stats


def sync_all(conn, papers_dir, subjects_file, render_math=True):
    """Re-import every paper file. Returns a report for the Review screen."""
    papers_dir = Path(papers_dir)
    load_topics(conn, subjects_file)
    conn.commit()

    files, ok_ids, any_errors = [], {}, False
    for path in sorted(papers_dir.glob("*.md")):
        entry = {"file": path.name, "ok": False, "paper_id": None, "title": None,
                 "questions": 0, "error": None, "warnings": []}
        try:
            paper, problems = parse_paper_md(path.read_text(encoding="utf-8"))
            if paper["id"] in ok_ids:
                raise PaperFormatError(f"paper id {paper['id']!r} is already used by {ok_ids[paper['id']]}")
            stats = import_paper(conn, paper, problems, path.name)
            conn.commit()
            ok_ids[paper["id"]] = path.name
            entry.update(ok=True, paper_id=paper["id"], title=paper["title"],
                         questions=len(problems), **stats)
        except (PaperFormatError, yaml.YAMLError, UnicodeDecodeError, ValueError, KeyError) as e:
            conn.rollback()
            any_errors = True
            entry["error"] = f"{type(e).__name__}: {e}" if not isinstance(e, PaperFormatError) else str(e)
        files.append(entry)

    # Papers whose file has gone. Skipped while any file is broken, because a
    # broken file may be the one that used to define the paper.
    if not any_errors:
        for paper in db.query(conn, "paper", "WHERE active = 1"):
            if paper["id"] not in ok_ids:
                db.update(conn, "paper", paper["id"], {"active": 0})
                for p in db.query(conn, "problem", "WHERE paper_id = ?", (paper["id"],)):
                    hide_problem(conn, p, "Its paper file was removed; hidden.")

    # Auto-created topics that no question uses any more (e.g. after retagging a paper) are dropped;
    # the ones listed in topics.yaml always stay.
    used = {tid for p in db.query(conn, "problem") for t in p["topic_ids"] for tid in (t, t.split("/")[0])}
    listed = _listed_topic_ids(subjects_file)
    for row in conn.execute("SELECT id FROM topic ORDER BY parent_id IS NULL").fetchall():   # children before parents
        if row["id"] not in used and row["id"] not in listed:
            conn.execute("DELETE FROM user_topic_stats WHERE topic_id = ?", (row["id"],))
            conn.execute("DELETE FROM topic WHERE id = ?", (row["id"],))

    exams_by_topic = {}
    for p in db.query(conn, "problem", "WHERE paper_id IN (SELECT id FROM paper WHERE active = 1)"):
        for t in p["topic_ids"]:
            for tid in (t, t.split("/")[0]):
                exams_by_topic.setdefault(tid, set()).add(p["source"]["exam"])
    conn.execute("UPDATE topic SET exams = '[]'")
    for tid, exams in exams_by_topic.items():
        db.update(conn, "topic", tid, {"exams": sorted(exams)})
    conn.commit()

    # Typeset the maths ahead of time (app/mathrender.py). Optional: a failure only means the
    # browser typesets those formulas itself.
    try:
        math = mathrender.render_missing(conn) if render_math else "switched off"
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as e:
        conn.rollback()
        math = f"not pre-rendered: {e}"
    return {"files": files, "synced_at": time.time(), "math": math}


def reset_problem_to_file(conn, problem_id, papers_dir):
    """Drop Review-screen edits for one question and take the file's version."""
    problem = db.get(conn, "problem", problem_id)
    paper = db.get(conn, "paper", problem["paper_id"]) if problem else None
    if not paper or not paper.get("source_file"):
        return False
    path = Path(papers_dir) / paper["source_file"]
    _, problems = parse_paper_md(path.read_text(encoding="utf-8"))
    fresh = next((p for p in problems if p["id"] == problem_id), None)
    if fresh is None:
        return False
    db.update(conn, "problem", problem_id, {**fresh, "edited": 0,
                                            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")})
    conn.commit()
    return True


def export_web(src_path, out_path):
    """Write the questions that are live (published, in an active paper) to a fresh papers
    database for the website. Review notes and the raw extractions stay behind, every question is
    marked edited so a later import can't overwrite it, and only the topics in use are kept.
    On the site the file is named data/papers.db. Returns the counts."""
    out_path = Path(out_path)
    if out_path.exists():
        out_path.unlink()
    out = sqlite3.connect(out_path)
    out.row_factory = sqlite3.Row
    out.executescript(db.papers_schema(""))
    out.execute("ATTACH DATABASE ? AS src", (str(src_path),))

    def shared(table, override):
        have = {r["name"] for r in out.execute(f"PRAGMA main.table_info({table})")}
        cols = [r["name"] for r in out.execute(f"PRAGMA src.table_info({table})") if r["name"] in have]
        return ", ".join(c for c in cols), ", ".join(override.get(c, c) for c in cols)

    cols, values = shared("problem", {"raw_source": "NULL", "review_notes": "'[]'", "edited": "1"})
    out.execute(f"INSERT INTO problem ({cols}) SELECT {values} FROM src.problem WHERE status = 'published' "
                "AND paper_id IN (SELECT id FROM src.paper WHERE active = 1)")
    cols, values = shared("paper", {"source_file": "NULL", "active": "1"})
    out.execute(f"INSERT INTO paper ({cols}) SELECT {values} FROM src.paper "
                "WHERE id IN (SELECT DISTINCT paper_id FROM main.problem)")

    exams, used = {}, set()
    for row in out.execute("SELECT topic_ids, source FROM problem"):
        exam = json.loads(row["source"] or "{}").get("exam")
        for t in json.loads(row["topic_ids"]):
            for tid in (t, t.split("/")[0]):
                used.add(tid)
                if exam:
                    exams.setdefault(tid, set()).add(exam)
    names = {r["id"]: (r["name"], r["parent_id"], r["subject_id"])
             for r in out.execute("SELECT id, name, parent_id, subject_id FROM src.topic")}
    for tid in sorted(used, key=lambda t: t.count("/")):
        if tid in names:
            name, parent, subject_id = names[tid]
            out.execute("INSERT INTO topic (id, name, parent_id, exams, subject_id) VALUES (?, ?, ?, ?, ?)",
                        (tid, name, parent, json.dumps(sorted(exams.get(tid, []))), subject_id))
    cols, values = shared("subject", {})
    out.execute(f"INSERT INTO subject ({cols}) SELECT {values} FROM src.subject")
    # The typeset maths (app/mathrender.py) travels with the questions, so the site needs no Node.
    if out.execute("SELECT 1 FROM src.sqlite_master WHERE type = 'table' AND name = 'math_html'").fetchone():
        out.execute("INSERT INTO math_html (key, html) SELECT key, html FROM src.math_html")
    counts = {
        "math": out.execute("SELECT COUNT(*) FROM math_html").fetchone()[0],
        "problems": out.execute("SELECT COUNT(*) FROM problem").fetchone()[0],
        "papers": out.execute("SELECT COUNT(*) FROM paper").fetchone()[0],
        "topics": out.execute("SELECT COUNT(*) FROM topic").fetchone()[0],
        "left_out": out.execute("SELECT COUNT(*) FROM src.problem").fetchone()[0]
                    - out.execute("SELECT COUNT(*) FROM problem").fetchone()[0],
    }
    out.commit()
    out.execute("DETACH DATABASE src")
    out.close()
    return counts


class PaperSync:
    """Re-imports data/papers when the set of files or their contents change."""

    def __init__(self, papers_dir, subjects_file, interval=1.0, render_math=True):
        self.papers_dir = Path(papers_dir)
        self.render_math = render_math
        self.subjects_file = Path(subjects_file)
        self.interval = interval
        self.lock = threading.Lock()
        self.signature = None
        self.last_check = 0.0
        self.report = {"files": [], "synced_at": None}

    def _signature(self):
        paths = sorted(self.papers_dir.glob("*.md")) + [self.subjects_file]
        sig = []
        for p in paths:
            try:
                st = p.stat()
                sig.append((p.name, st.st_mtime_ns, st.st_size))
            except FileNotFoundError:
                pass
        return tuple(sig)

    def maybe_sync(self, conn, force=False):
        # A site served from an exported papers.db (see export_web) has no paper files. Importing
        # "nothing" would mark every paper as removed and hide its questions, so don't.
        if not any(self.papers_dir.glob("*.md")):
            return False
        now = time.monotonic()
        if not force and now - self.last_check < self.interval:
            return False
        self.last_check = now
        sig = self._signature()
        if not force and sig == self.signature:
            return False
        with self.lock:
            sig = self._signature()
            if not force and sig == self.signature:
                return False
            self.report = sync_all(conn, self.papers_dir, self.subjects_file, self.render_math)
            self.signature = sig
        return True
