"""Live question difficulty, measured from how students actually do (an Elo / item-response model).

Every logged-in student has a strength `theta` and every question a difficulty `b`, both on one scale
across all exams. The chance a student answers a question right is predicted as

    P = c + (1 - c) * sigmoid(theta - b)

where c is the guessing floor (1/options for MCQ, 1/2 for True/False, 0 for MSQ/NAT/SA, which can't
be guessed). After each answer both numbers move by how surprising the result was: a strong student
getting a question right says little, a weak student getting it right makes it easier, a strong
student getting it wrong makes it harder. Answers from students we know little about count for less.

The difficulty students *see* (1 easy, 2 medium, 3 hard) is deliberately rigid:
- it stays at the paper file's rating (the seed) until MIN_ANSWERS students have answered it, and
- after that it only changes when `b` is clearly past a cut-off (by HYSTERESIS), so a question near a
  boundary doesn't flip back and forth.

Only each student's first answer to a question counts (practice or mock, whichever came first).
Answers given after opening the hint, and wrong answers given suspiciously fast, count half.

Ratings live in app.db (they come from students), so uploading a new papers.db never wipes them.
`flask ratings` rebuilds them from scratch from the answer history.
"""

import json
import math
from datetime import datetime, timezone

MIN_ANSWERS = 15            # first answers a question needs before its shown difficulty may change
SEED_B = {1: -1.0, 2: 0.0, 3: 1.0}
DEFAULT_B = 0.0             # questions with no seed rating start as medium
CUT_LOW, CUT_HIGH = -0.5, 0.5   # b below CUT_LOW is easy, above CUT_HIGH hard, otherwise medium
HYSTERESIS = 0.15           # how far past a cut-off b must be before the shown level moves
K_START, K_MIN, K_DECAY = 0.4, 0.05, 0.05   # step size: K_START / (1 + K_DECAY * answers so far), floored
TRUST_HALF = 10             # a student with this many counted answers moves questions at half weight
TRUST_MIN = 0.2             # ...and a brand-new student still at this weight
HINT_WEIGHT = 0.5
RUSH_WEIGHT = 0.5
RUSH_FRACTION = 0.25        # a wrong answer inside this share of the question's time budget looks like a guess


def guess_floor(problem):
    if problem.get("type") == "MCQ":
        n = len(problem.get("options") or [])
        return 1 / n if n >= 2 else 0.0
    if problem.get("type") == "TF":
        return 0.5
    return 0.0


def _seed(problem):
    """The paper file's rating, even on a dict that already carries the shown level (see apply)."""
    return problem.get("seed_difficulty", problem.get("difficulty"))


def seed_b(difficulty):
    return SEED_B.get(difficulty, DEFAULT_B)


def predict(theta, b, c=0.0):
    return c + (1 - c) / (1 + math.exp(-(theta - b)))


def _step(n):
    return max(K_MIN, K_START / (1 + K_DECAY * n))


def _trust(n):
    return max(TRUST_MIN, n / (n + TRUST_HALF))


def level_for(b, current):
    """The shown 1/2/3 level for difficulty b, starting from the level shown now (hysteresis)."""
    def plain(x):
        return 1 if x < CUT_LOW else 3 if x > CUT_HIGH else 2
    if current not in (1, 2, 3):
        return plain(b)
    if current == 1:
        return 1 if b < CUT_LOW + HYSTERESIS else plain(b - HYSTERESIS)
    if current == 3:
        return 3 if b > CUT_HIGH - HYSTERESIS else plain(b + HYSTERESIS)
    if b < CUT_LOW - HYSTERESIS:
        return 1
    if b > CUT_HIGH + HYSTERESIS:
        return 3
    return 2


def answer_weight(correct, time_sec, hint_used, budget):
    w = 1.0
    if hint_used:
        w *= HINT_WEIGHT
    if not correct and time_sec and budget and time_sec < RUSH_FRACTION * budget:
        w *= RUSH_WEIGHT
    return w


def update(theta, b, correct, c, k_student, k_question, trust, weight):
    """One answer -> (new theta, new b). The gradient of the log-likelihood of the guessing model,
    which reduces to (correct - P) when c = 0."""
    p = predict(theta, b, c)
    p = min(max(p, 1e-6), 1 - 1e-6)
    g = (int(correct) - p) * (p - c) / (p * (1 - c))
    return theta + weight * k_student * g, b - weight * trust * k_question * g


def _student(conn, user_id):
    row = conn.execute("SELECT theta, answers FROM user_rating WHERE user_id = ?", (user_id,)).fetchone()
    return (row["theta"], row["answers"]) if row else (0.0, 0)


def _question(conn, problem):
    row = conn.execute("SELECT b, answers, level FROM problem_rating WHERE problem_id = ?",
                       (problem["id"],)).fetchone()
    return (row["b"], row["answers"], row["level"]) if row else (seed_b(_seed(problem)), 0, None)


def record(conn, user_id, problem, correct, time_sec=None, hint_used=False, budget=None):
    """Count one answer. Only the student's first answer to the question counts; later ones are ignored.
    Returns True if it was counted. The caller commits."""
    if user_id is None or correct is None:
        return False
    first = conn.execute("INSERT OR IGNORE INTO rating_answer (user_id, problem_id) VALUES (?, ?)",
                         (user_id, problem["id"])).rowcount
    if not first:
        return False
    theta, n_s = _student(conn, user_id)
    b, n_q, level = _question(conn, problem)
    theta, b = update(theta, b, correct, guess_floor(problem), _step(n_s), _step(n_q), _trust(n_s),
                      answer_weight(correct, time_sec, hint_used, budget))
    n_q += 1
    if n_q >= MIN_ANSWERS:
        level = level_for(b, level if level is not None else _seed(problem))
    conn.execute(
        "INSERT INTO user_rating (user_id, theta, answers, updated_at) VALUES (?, ?, 1, datetime('now')) "
        "ON CONFLICT(user_id) DO UPDATE SET theta = excluded.theta, answers = answers + 1, "
        "updated_at = excluded.updated_at", (user_id, theta))
    conn.execute(
        "INSERT INTO problem_rating (problem_id, b, answers, level, updated_at) "
        "VALUES (?, ?, ?, ?, datetime('now')) ON CONFLICT(problem_id) DO UPDATE SET b = excluded.b, "
        "answers = excluded.answers, level = excluded.level, updated_at = excluded.updated_at",
        (problem["id"], b, n_q, level))
    return True


def shown_levels(conn):
    """{problem_id: level} for questions whose measured level replaces the paper file's rating."""
    return dict(conn.execute("SELECT problem_id, level FROM problem_rating WHERE level IS NOT NULL").fetchall())


def apply(conn, problems):
    """Put the shown difficulty on problem dicts (in place) and return them. Each dict keeps the paper
    file's rating as `seed_difficulty`."""
    levels = shown_levels(conn)
    for p in problems:
        p.setdefault("seed_difficulty", p.get("difficulty"))
        if p["id"] in levels:
            p["difficulty"] = levels[p["id"]]
    return problems


def strength(conn, user_id):
    """A student's strength (theta, answers counted), (0.0, 0) before any answer."""
    return _student(conn, user_id)


def question_info(conn, problem_id):
    row = conn.execute("SELECT b, answers, level FROM problem_rating WHERE problem_id = ?",
                       (problem_id,)).fetchone()
    return dict(row) if row else None


def _epoch(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp()


def rebuild(conn, budgets=None):
    """Recompute every rating from the answer history, oldest answer first. Returns counts."""
    from . import db
    budgets = budgets or {}
    events = []
    for a in conn.execute("SELECT id, user_id, problem_id, correct, time_sec, hint_used, created_at "
                          "FROM attempt WHERE user_id IS NOT NULL"):
        events.append((_epoch(a["created_at"]), 0, a["id"], a["user_id"], a["problem_id"],
                       bool(a["correct"]), a["time_sec"], bool(a["hint_used"])))
    for m in conn.execute("SELECT user_id, result, submitted_at FROM mock "
                          "WHERE user_id IS NOT NULL AND result IS NOT NULL"):
        result = json.loads(m["result"]) if isinstance(m["result"], str) else m["result"]
        for i, q in enumerate(result.get("questions", [])):
            if q.get("outcome") in ("correct", "wrong", "partial"):
                events.append((m["submitted_at"] or 0, 1, i, m["user_id"], q["problem_id"],
                               q["outcome"] == "correct", q.get("time_sec"), False))
    events.sort(key=lambda e: e[:3])
    conn.execute("DELETE FROM rating_answer")
    conn.execute("DELETE FROM user_rating")
    conn.execute("DELETE FROM problem_rating")
    problems = {}
    counted = 0
    for _t, _kind, _i, user_id, pid, correct, time_sec, hint in events:
        if pid not in problems:
            problems[pid] = db.get(conn, "problem", pid)
        p = problems[pid]
        if p is None:
            continue
        counted += record(conn, user_id, p, correct, time_sec, hint, budgets.get(p["paper_id"]))
    conn.commit()
    changed = conn.execute("SELECT COUNT(*) FROM problem_rating WHERE level IS NOT NULL").fetchone()[0]
    return {"answers": counted, "students": conn.execute("SELECT COUNT(*) FROM user_rating").fetchone()[0],
            "questions": conn.execute("SELECT COUNT(*) FROM problem_rating").fetchone()[0],
            "measured": changed}
