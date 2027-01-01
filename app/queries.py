"""Read/write helpers shared by the views: problem lists, mocks, review validation."""

import copy
import hashlib
import json
import random
import secrets
import time
from pathlib import Path

import yaml

from . import analytics, cache, db, rating, scoring

SUBMIT_GRACE_SEC = 30          # network slack after a mock's deadline
NAV_LIST_DAYS = 7              # a saved problem bank list (see save_nav_list) is kept this long
TYPES = ("MCQ", "MSQ", "NAT", "TF", "SA")
STATUSES = ("draft", "needs_review", "published")


def sort_key(p):
    src = p.get("source") or {}
    return (p["paper_id"] or "", src.get("section") or "", src.get("number") or 0)


def _published_rows(conn, subject=None):
    def build():
        if subject is None:
            return db.query(conn, "problem",
                            "WHERE status = 'published' AND paper_id IN (SELECT id FROM paper WHERE active = 1) "
                            "ORDER BY id")
        return db.query(conn, "problem",
                        "WHERE status = 'published' AND paper_id IN "
                        "(SELECT id FROM paper WHERE active = 1 AND subject_id = ?) ORDER BY id", (subject,))
    return cache.memo(conn, f"published:{subject}", build)


def published(conn, subject=None):
    """Live questions: published, in an active paper; only subject's papers when given.
    Cached until the papers change (app/cache.py); each call gets its own dicts."""
    return rating.apply(conn, [dict(p) for p in _published_rows(conn, subject)])

 
# Branches the GATE papers tag their questions with (gate/2022/mathematics, ...). The questions keep
# them, but they are exam bookkeeping rather than subjects, so the Topic drop-downs leave them out.
HIDDEN_FILTER_TOPICS = {"gate"}


def _topic_tree(conn, subject):
    rows = db.query(conn, "topic", "ORDER BY rowid")
    if subject is not None:
        rows = [t for t in rows if t["subject_id"] == subject]
    tops = [dict(t, children=[]) for t in rows if t["parent_id"] is None]
    by_id = {t["id"]: t for t in tops}
    for t in rows:
        if t["parent_id"] and t["parent_id"] in by_id:
            by_id[t["parent_id"]]["children"].append(t)
    return tops


def topic_tree(conn, subject=None):
    """Top-level topics with their children; only subject's tree when given."""
    return copy.deepcopy(cache.memo(conn, f"topic_tree:{subject}", lambda: _topic_tree(conn, subject)))


def topic_names(conn):
    return dict(cache.memo(conn, "topic_names", lambda: {t["id"]: t["name"] for t in db.query(conn, "topic")}))


_blueprints = {}       # blueprint folder -> (files' names and modified times, parsed blueprints)


def load_blueprints(blueprint_dir):
    """{blueprint id: blueprint}, parsed again only when a file in the folder changes. Shared between
    requests, so callers must not modify it."""
    paths = sorted(Path(blueprint_dir).glob("*.yaml"))
    stamp = tuple((p.name, p.stat().st_mtime_ns) for p in paths)
    hit = _blueprints.get(str(blueprint_dir))
    if hit and hit[0] == stamp:
        return hit[1]
    out = {}
    for path in paths:
        bp = yaml.safe_load(path.read_text(encoding="utf-8"))
        out[bp["id"]] = bp
    _blueprints[str(blueprint_dir)] = (stamp, out)
    return out


def papers_summary(conn, subject=None):
    pub = {}
    for p in published(conn, subject):
        pub[p["paper_id"]] = pub.get(p["paper_id"], 0) + 1
    counts = {r["paper_id"]: r for r in conn.execute(
        "SELECT paper_id, SUM(status != 'draft') AS total, SUM(status = 'published' AND aptitude = 1) AS aptitude "
        "FROM problem GROUP BY paper_id")}
    out = []
    for paper in db.query(conn, "paper", "WHERE active = 1 ORDER BY exam, year"):
        if subject is not None and paper["subject_id"] != subject:
            continue
        c = counts.get(paper["id"])
        total, aptitude = (c["total"], c["aptitude"]) if c else (0, 0)
        out.append({**paper, "published": pub.get(paper["id"], 0), "total": total, "aptitude": aptitude,
                    "rules_verified": bool((paper["scoring_rules"] or {}).get("verified"))})
    return out


def prune_topics(tree, used):
    """The topic tree cut down to the topic ids in `used` (and the branches holding them)."""
    out = []
    for top in tree:
        kids = [c for c in top["children"] if c["id"] in used]
        if top["id"] in used or kids:
            out.append({**top, "children": kids})
    return out


def filter_values(conn, aptitude=None, subject=None):
    """Choices for the filter drop-downs. aptitude=False/True limits them to the subject /
    aptitude questions (so the two never share a drop-down); None means all. subject limits
    them to one subject's questions: its own topic tree, plus any other topic its questions use."""
    return dict(cache.memo(conn, f"filter_values:{aptitude}:{subject}",
                           lambda: _filter_values(conn, aptitude, subject)))


def _filter_values(conn, aptitude, subject):
    allp = _published_rows(conn, subject)
    probs = allp if aptitude is None else [p for p in allp if bool(p["aptitude"]) == aptitude]
    used = {t for p in probs for t in p["topic_ids"]} | {t.split("/")[0] for p in probs for t in p["topic_ids"]}
    topics = [t for t in topic_tree(conn) if t["id"] not in HIDDEN_FILTER_TOPICS]
    if subject is not None:
        own = [t for t in topics if t["subject_id"] == subject]
        borrowed = prune_topics([t for t in topics if t["subject_id"] != subject], used)
        topics = own + borrowed
    if aptitude is not None:
        topics = prune_topics(topics, used)
    return {
        "exams": sorted({p["source"]["exam"] for p in probs}),
        "years": sorted({p["source"]["year"] for p in probs}),
        "types": sorted({p["type"] for p in probs}),
        "difficulties": [1, 2, 3],
        "topics": topics,
        "has_aptitude": any(p["aptitude"] for p in allp),
    }


def attempt_summary(conn, *, user_id=None, cid=None):
    """{problem_id: True if ever solved, False if attempted but never solved}.

    Logged-in users are scoped to their own attempts (user_id); anonymous
    visitors to their browser's attempts made before any login (client_id,
    user_id IS NULL) -- so signing in never shows a previous anonymous session's
    history as this account's own.
    """
    if user_id is not None:
        rows = conn.execute("SELECT problem_id, MAX(correct) AS ok FROM attempt WHERE user_id = ? "
                            "GROUP BY problem_id", (user_id,)).fetchall()
    else:
        rows = conn.execute("SELECT problem_id, MAX(correct) AS ok FROM attempt WHERE client_id = ? "
                            "AND user_id IS NULL GROUP BY problem_id", (cid,)).fetchall()
    return {r["problem_id"]: bool(r["ok"]) for r in rows}


def solving_response(conn, problem_id, *, user_id=None, cid=None):
    """The response of the latest correct attempt at a problem (same scoping as attempt_summary)."""
    if user_id is not None:
        row = conn.execute("SELECT response FROM attempt WHERE user_id = ? AND problem_id = ? AND correct = 1 "
                           "ORDER BY id DESC LIMIT 1", (user_id, problem_id)).fetchone()
    else:
        row = conn.execute("SELECT response FROM attempt WHERE client_id = ? AND user_id IS NULL "
                           "AND problem_id = ? AND correct = 1 ORDER BY id DESC LIMIT 1", (cid, problem_id)).fetchone()
    return json.loads(row["response"]) if row else None


def bookmarked_ids(conn, user_id):
    if user_id is None:
        return set()
    return {r["problem_id"] for r in conn.execute("SELECT problem_id FROM bookmark WHERE user_id = ?", (user_id,))}


def matches_topic(problem, topic):
    return any(t == topic or t.startswith(topic + "/") for t in problem["topic_ids"])


def is_aptitude_topic(conn, topic, subject=None):
    """True when every published question under `topic` is an aptitude question."""
    flags = {bool(p["aptitude"]) for p in published(conn, subject) if matches_topic(p, topic)}
    return flags == {True}


def filter_set(value):
    """A filter value -> the set of accepted strings; empty means no restriction.
    Takes one value or a list of them (several picked at once match any of them)."""
    values = value if isinstance(value, (list, tuple, set)) else [value]
    return {str(v) for v in values if v not in (None, "")}


def list_problems(conn, f, *, user_id=None, cid=None, subject=None):
    """f: dict of filters (exam, year, topic, type, difficulty, paper, solved, bookmarked, part).
    exam, year, topic, type, difficulty and paper may each be a list: a problem matches any of them.
    subject, when given, keeps to that subject's papers.

    part is "aptitude" for the aptitude questions; anything else lists the subject questions
    only, so aptitude never shows up among them."""
    status = attempt_summary(conn, user_id=user_id, cid=cid)
    marked = bookmarked_ids(conn, user_id)
    aptitude = f.get("part") == "aptitude"
    exams, years, papers, types, levels, topics = (
        filter_set(f.get(k)) for k in ("exam", "year", "paper", "type", "difficulty", "topic"))
    out = []
    shown = rating.shown_levels(conn)
    rows = cache.memo(conn, f"published_sorted:{subject}",
                      lambda: sorted(_published_rows(conn, subject), key=sort_key))
    for p in rows:
        if bool(p["aptitude"]) != aptitude:
            continue
        src = p["source"] or {}
        if exams and src.get("exam") not in exams:
            continue
        if years and str(src.get("year")) not in years:
            continue
        if papers and p["paper_id"] not in papers:
            continue
        if types and p["type"] not in types:
            continue
        difficulty = shown.get(p["id"], p["difficulty"])
        if levels and str(difficulty) not in levels:
            continue
        if topics and not any(matches_topic(p, t) for t in topics):
            continue
        st = status.get(p["id"])
        solved = f.get("solved")
        if solved == "solved" and st is not True:
            continue
        if solved == "unsolved" and st is True:
            continue
        if solved == "attempted" and st is not False:
            continue
        if solved == "new" and st is not None:
            continue
        if f.get("bookmarked") and p["id"] not in marked:
            continue
        out.append({**p, "difficulty": difficulty, "seed_difficulty": p["difficulty"],
                    "solved": st, "bookmarked": p["id"] in marked})
    return out


def save_nav_list(conn, ids):
    """Keep a filtered list's problem ids for Previous/Next and return its token. The token is a
    hash of the list, so loading the same list again reuses its row; old lists are dropped."""
    data = json.dumps(ids)
    token = hashlib.sha256(data.encode()).hexdigest()[:16]
    added = conn.execute("INSERT OR IGNORE INTO nav_list (id, problem_ids) VALUES (?, ?)",
                         (token, data)).rowcount
    if added:
        conn.execute("DELETE FROM nav_list WHERE created_at < datetime('now', ?)", (f"-{NAV_LIST_DAYS} days",))
    conn.commit()
    return token


def nav_list(conn, token):
    """The problem ids saved under token, or None once it has expired (or never existed)."""
    row = db.get(conn, "nav_list", token) if token else None
    return row["problem_ids"] if row else None


def get_published_problem(conn, problem_id):
    p = db.get(conn, "problem", problem_id)
    if not p or p["status"] != "published":
        return None
    paper = db.get(conn, "paper", p["paper_id"]) if p["paper_id"] else None
    if paper and not paper["active"]:
        return None
    return rating.apply(conn, [p])[0]


# ---------------------------------------------------------------- mocks

def weighted_sample(rng, candidates, k, weights):
    pool, chosen = list(candidates), []
    while pool and len(chosen) < k:
        w = [weights.get(p["topic_ids"][0].split("/")[0] if p["topic_ids"] else "", 1) for p in pool]
        chosen.append(pool.pop(rng.choices(range(len(pool)), weights=w)[0]))
    return chosen


def build_replay(conn, paper_id):
    paper = db.get(conn, "paper", paper_id)
    if not paper or not paper["active"]:
        raise LookupError("Paper not found")
    probs = [p for p in published(conn) if p["paper_id"] == paper_id]
    if not probs:
        raise ValueError("No published questions in this paper yet")
    total = conn.execute("SELECT COUNT(*) FROM problem WHERE paper_id = ? AND status != 'draft'",
                         (paper_id,)).fetchone()[0]
    sections = []
    for sid, info in (paper["sections"] or {}).items():
        ids = [p["id"] for p in sorted(probs, key=sort_key) if p["source"]["section"] == sid]
        if ids:
            sections.append({"id": sid, "name": info.get("name", sid), "problem_ids": ids})
    return {"kind": "replay", "paper_id": paper_id, "blueprint_id": None, "title": paper["title"],
            "sections": sections, "duration_min": paper["duration_min"] or 180,
            "scoring_rules": paper["scoring_rules"], "held_back": total - len(probs)}


def blueprints_for(blueprints, subject):
    """The blueprints offered in a subject: those that name it, and those that name none
    (which draw from whichever subject they're started in)."""
    return [b for b in blueprints if b.get("subject") in (None, subject)]


def build_generated(conn, blueprint, seed=None, subject=None):
    """A mock drawn from the blueprint's subject (or from `subject` if it names none)."""
    rng = random.Random(seed)
    subject = blueprint.get("subject") or subject
    # Aptitude questions only appear in a replay of a whole paper, never in a generated mock.
    pool = [p for p in published(conn, subject) if not p["aptitude"]
            and (not blueprint.get("exams") or p["source"]["exam"] in blueprint["exams"])]
    used, sections, short = set(), [], 0
    for sec in blueprint["sections"]:
        cands = [p for p in pool if p["id"] not in used
                 and (sec.get("type", "any") == "any" or p["type"] == sec["type"])]
        picked = weighted_sample(rng, cands, sec["count"], blueprint.get("topic_weights") or {})
        short += sec["count"] - len(picked)
        used.update(p["id"] for p in picked)
        if picked:
            sections.append({"id": sec["id"], "name": sec["name"], "problem_ids": [p["id"] for p in picked]})
    if not sections:
        raise ValueError("No published questions match this blueprint yet")
    return {"kind": "generated", "paper_id": None, "blueprint_id": blueprint["id"], "title": blueprint["title"],
            "sections": sections, "duration_min": blueprint["duration_min"],
            "scoring_rules": blueprint.get("scoring_rules"), "held_back": short}


CUSTOM_MAX_QUESTIONS, CUSTOM_MAX_MINUTES = 100, 300


def build_custom(conn, f, count, minutes, seed=None, subject=None):
    """A mock drawn at random from published questions matching filters `f` in `subject`."""
    pool = list_problems(conn, {k: f.get(k) for k in ("exam", "year", "topic", "type", "difficulty")},
                         subject=subject)
    count = min(max(int(count), 1), CUSTOM_MAX_QUESTIONS)
    minutes = min(max(int(minutes), 1), CUSTOM_MAX_MINUTES)
    if not pool:
        raise ValueError("No published questions match those choices yet. Try fewer filters.")
    picked = random.Random(seed).sample(pool, min(count, len(pool)))
    names = topic_names(conn)
    topics = [names.get(t, t) for t in filter_set(f.get("topic"))]
    title = "Custom mock - " + (", ".join(topics) if topics else "all topics")
    return {"kind": "generated", "paper_id": None, "blueprint_id": "custom", "title": title[:120],
            "sections": [{"id": "Q", "name": "Mixed", "problem_ids": [p["id"] for p in picked]}],
            "duration_min": minutes,
            "scoring_rules": {"verified": True, "note": "Practice scoring - +1 per correct answer, no negative marking.",
                              "by_section": {"Q": {"correct": 1, "wrong": 0, "blank": 0}}},
            "held_back": count - len(picked)}


def create_mock(conn, cid, spec, user_id=None):
    now = time.time()
    mock = {**spec, "id": secrets.token_urlsafe(8), "client_id": cid, "user_id": user_id,
            "problem_ids": [i for s in spec["sections"] for i in s["problem_ids"]],
            "started_at": now, "deadline": now + spec["duration_min"] * 60,
            "responses": {}, "times": {}, "flags": {}}
    db.insert(conn, "mock", mock)
    conn.commit()
    return mock["id"]


def mock_problems(conn, mock):
    ids = mock["problem_ids"]
    if not ids:
        return {}
    rows = rating.apply(conn, db.query(conn, "problem", f"WHERE id IN ({','.join('?' * len(ids))})", ids))
    return {p["id"]: p for p in rows}


def get_mock(conn, mock_id, cid):
    mock = db.get(conn, "mock", mock_id)
    if not mock or mock["client_id"] != cid:
        return None
    return mock


def finish_mock(conn, mock, auto=False):
    probs = mock_problems(conn, mock)
    sections = [{**s, "problem_ids": [i for i in s["problem_ids"] if i in probs]} for s in mock["sections"]]
    result = scoring.score_mock(probs, sections, mock["responses"], mock["times"], mock["scoring_rules"])
    now = time.time()
    db.update(conn, "mock", mock["id"], {"submitted_at": now, "auto_submitted": int(auto), "result": result})
    if mock.get("user_id"):
        analytics.record_mock_result(conn, mock["user_id"], result, probs)
    conn.commit()
    mock.update(submitted_at=now, auto_submitted=int(auto), result=result)
    return mock


def expire_if_due(conn, mock):
    if mock["submitted_at"] is None and time.time() > mock["deadline"] + SUBMIT_GRACE_SEC:
        finish_mock(conn, mock, auto=True)
    return mock


def clean_state(mock, state):
    """Keep only responses/times/flags for questions that belong to this mock."""
    allowed = set(mock["problem_ids"])
    out = {}
    for key in ("responses", "times", "flags"):
        value = state.get(key) or {}
        out[key] = {pid: v for pid, v in value.items() if pid in allowed} if isinstance(value, dict) else {}
    return out


def mock_history(conn, cid):
    out = []
    for m in db.query(conn, "mock", "WHERE client_id = ? ORDER BY started_at DESC", (cid,)):
        m = expire_if_due(conn, m)
        total = (m["result"] or {}).get("total")
        out.append({**m, "submitted": m["submitted_at"] is not None,
                    "score": total["score"] if total else None, "max": total["max"] if total else None})
    return out


# ---------------------------------------------------------------- review

def validate_problem(p, known_topics):
    errors = []
    if p["type"] not in TYPES:
        errors.append(f"unknown type {p['type']}")
    if p["status"] not in STATUSES:
        errors.append(f"unknown status {p['status']}")
    if not p["statement_latex"].strip():
        errors.append("statement is empty")
    n = len(p["options"])
    if p["type"] in ("MCQ", "MSQ"):
        if n < 2:
            errors.append("needs at least two options")
        if any(not str(o).strip() for o in p["options"]):
            errors.append("an option is empty")
        if not p["answer"] or any(int(a) != a or not 0 <= a < n for a in p["answer"]):
            errors.append("tick the correct option")
        elif p["type"] == "MCQ" and len(p["answer"]) != 1:
            errors.append("MCQ needs exactly one correct option")
    if p["type"] == "TF" and p["answer"] not in ([0], [1]):
        errors.append("TF answer must be True or False")
    if p["type"] == "NAT" and len(p["answer"]) != 1:
        errors.append("NAT needs one numeric answer")
    if p["type"] == "SA" and (not p["answer"] or any(not str(a).strip() for a in p["answer"])):
        errors.append("SA needs an answer (and no blank accepted answers)")
    if p["difficulty"] is not None and p["difficulty"] not in (1, 2, 3):
        errors.append("difficulty must be 1, 2 or 3")
    unknown = [t for t in p["topic_ids"] if t not in known_topics]
    if unknown:
        errors.append(f"unknown topics: {', '.join(unknown)}")
    return errors
