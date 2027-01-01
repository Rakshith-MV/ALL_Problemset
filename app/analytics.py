"""Per-user, per-topic practice insights.

Kept as running sums in `user_topic_stats`, updated incrementally right after
each graded attempt or finished mock (see record_attempt/record_mock_result),
so the profile page is a cheap read rather than a recompute. recompute_user_stats
rebuilds the same rows from scratch from `attempt`/`mock` history, for backfill
and as a check that the incremental path hasn't drifted.
"""

import json
import math

from . import cache, db, rating, scoring

DIFFICULTY_WEIGHT = {1: 1, 2: 1.5, 3: 2}
RECENT_WINDOW = 20      # attempts; older ones are decayed out, not dropped outright
RECENT_DECAY = 0.9
TREND_THRESHOLD = 0.05  # +/- 5 points of accuracy to call it improving/declining
MIN_RECENT_FOR_TREND = 5
MIN_ATTEMPTS_FOR_WEAK = 3
WEAK_CEILING = 0.75     # "weak" only when even the optimistic end of a topic's accuracy range is below this
PRIOR_WEIGHT = 3.0      # pseudo-answers (difficulty-weighted) of the student's own average blended into each topic
RUSH_FRACTION = 0.25    # a wrong answer inside this share of the time budget looks like a guess or slip
SLOW_FACTOR = 1.5       # a right answer over this multiple of the budget looks shaky
MIN_PACE_SAMPLE = 3     # timed wrong (or right) answers needed before a pace note is worth showing
MIN_ADVICE_QUESTIONS = 8
BLANK_SHARE_HIGH = 0.15


def wilson(correct, n, z=1.96):
    """95% Wilson score interval for a success rate -> (low, high); (0, 1) when n == 0.
    Unlike raw accuracy it shows how little 1 right out of 3 proves."""
    if n <= 0:
        return 0.0, 1.0
    p = correct / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def _weight(difficulty):
    return DIFFICULTY_WEIGHT.get(difficulty, 1)


def _upsert(conn, user_id, topic_id, correct, time_sec, weight):
    row = conn.execute(
        "SELECT recent_attempted, recent_correct FROM user_topic_stats WHERE user_id = ? AND topic_id = ?",
        (user_id, topic_id)).fetchone()
    recent_attempted, recent_correct = (row["recent_attempted"], row["recent_correct"]) if row else (0.0, 0.0)
    if recent_attempted >= RECENT_WINDOW:
        recent_attempted *= RECENT_DECAY
        recent_correct *= RECENT_DECAY
    recent_attempted += 1
    recent_correct += int(correct)

    conn.execute("""
        INSERT INTO user_topic_stats
            (user_id, topic_id, attempted, correct, weighted_correct, weighted_total,
             total_time_sec, timed_attempts, recent_attempted, recent_correct, updated_at)
        VALUES (:user_id, :topic_id, 1, :correct, :weighted_correct, :weight,
                :time_sec, :timed, :recent_attempted, :recent_correct, datetime('now'))
        ON CONFLICT(user_id, topic_id) DO UPDATE SET
            attempted = attempted + 1,
            correct = correct + :correct,
            weighted_correct = weighted_correct + :weighted_correct,
            weighted_total = weighted_total + :weight,
            total_time_sec = total_time_sec + :time_sec,
            timed_attempts = timed_attempts + :timed,
            recent_attempted = :recent_attempted,
            recent_correct = :recent_correct,
            updated_at = datetime('now')
    """, {"user_id": user_id, "topic_id": topic_id, "correct": int(correct),
          "weighted_correct": weight if correct else 0, "weight": weight, "time_sec": time_sec,
          "timed": int(time_sec > 0),
          "recent_attempted": recent_attempted, "recent_correct": recent_correct})


def record_attempt(conn, user_id, problem, correct, time_sec=0, hint_used=False, rate=True):
    """Call right after a graded `attempt` row is inserted for a logged-in user.
    time_sec is 0 or None when the answer wasn't timed; those don't count towards average time.
    Also feeds the live difficulty ratings (app/rating.py) unless rate is False."""
    if correct is None:
        return
    if rate:
        rating.record(conn, user_id, problem, correct, time_sec, hint_used,
                      _time_budgets(conn).get(problem.get("paper_id")))
    time_sec = time_sec or 0
    weight = _weight(problem.get("difficulty"))
    for topic_id in problem.get("topic_ids") or ["untagged"]:
        _upsert(conn, user_id, topic_id, correct, time_sec, weight)


def record_view(conn, user_id, problem_id):
    """A logged-in student opened a question's Solve page."""
    conn.execute(
        "INSERT INTO problem_view (user_id, problem_id) VALUES (?, ?) "
        "ON CONFLICT(user_id, problem_id) DO UPDATE SET views = views + 1, last_viewed_at = datetime('now')",
        (user_id, problem_id))


def record_mock_result(conn, user_id, mock_result, problems, rate=True):
    """Call right after a mock is scored for a logged-in user.

    mock_result: the dict returned by scoring.score_mock (has 'questions', each
    with problem_id/outcome/time_sec). problems: {problem_id: problem dict}.
    """
    for q in mock_result["questions"]:
        if q["outcome"] == "blank":
            continue
        problem = problems.get(q["problem_id"])
        if not problem:
            continue
        record_attempt(conn, user_id, problem, q["outcome"] == "correct", q["time_sec"], rate=rate)


def recompute_user_stats(conn, user_id):
    """Full rebuild from scratch, for backfill/repair and testing against the incremental path."""
    conn.execute("DELETE FROM user_topic_stats WHERE user_id = ?", (user_id,))
    rows = conn.execute(
        "SELECT a.problem_id, a.correct, a.time_sec, a.created_at FROM attempt a "
        "WHERE a.user_id = ? ORDER BY a.id", (user_id,)).fetchall()
    for row in rows:
        problem = db.get(conn, "problem", row["problem_id"])
        if problem:
            record_attempt(conn, user_id, problem, bool(row["correct"]), row["time_sec"], rate=False)
    for mock in db.query(conn, "mock", "WHERE user_id = ? AND result IS NOT NULL ORDER BY started_at", (user_id,)):
        probs = db.query(conn, "problem", f"WHERE id IN ({','.join('?' * len(mock['problem_ids']))})",
                         mock["problem_ids"]) if mock["problem_ids"] else []
        record_mock_result(conn, user_id, mock["result"], {p["id"]: p for p in probs}, rate=False)
    conn.commit()


def _trend(row):
    if row["attempted"] == 0 or row["recent_attempted"] < MIN_RECENT_FOR_TREND:
        return "not enough data", None
    overall = row["correct"] / row["attempted"]
    recent = row["recent_correct"] / row["recent_attempted"]
    delta = recent - overall
    if delta >= TREND_THRESHOLD:
        return "improving", delta
    if delta <= -TREND_THRESHOLD:
        return "declining", delta
    return "steady", delta


def problem_times(answers):
    """Each timed problem once, with the longest of its timed answers, so a quick retry of a problem
    already worked out doesn't pull an average down. answers: oldest first (answer_history).
    -> [{problem_id, time_sec, at}], in the order the problems were first timed."""
    out = {}
    for a in answers:
        if a["time_sec"] > 0:
            t = out.setdefault(a["problem_id"], {"problem_id": a["problem_id"], "time_sec": 0, "at": a["at"]})
            t["time_sec"] = max(t["time_sec"], a["time_sec"])
    return list(out.values())


def _problem_index(conn):
    """{problem id: the problem columns the analytics read}: one query, without the statement and
    options, instead of loading every problem whole."""
    rows = conn.execute("SELECT id, paper_id, topic_ids, aptitude, type, source, marks, negative_marks "
                        "FROM problem").fetchall()
    return {r["id"]: db.decode("problem", r) for r in rows}


def _topic_times(conn, user_id, history=None):
    """{topic_id: [seconds per timed problem]}, by problem_times."""
    history = answer_history(conn, user_id) if history is None else history
    timed = problem_times(history)
    topics = {}
    if timed:
        topics = {r["id"]: json.loads(r["topic_ids"]) if r["topic_ids"] else None
                  for r in conn.execute("SELECT id, topic_ids FROM problem")}
    out = {}
    for t in timed:
        for topic_id in topics.get(t["problem_id"]) or ["untagged"]:
            out.setdefault(topic_id, []).append(t["time_sec"])
    return out


def _topic_subjects(conn):
    return {t["id"]: t["subject_id"] for t in db.query(conn, "topic")}


def _in_subject(conn, problems, subject):
    """problems ({id: problem}) cut down to those in subject's papers; all of them when subject is None."""
    if subject is None:
        return problems
    papers = {r["id"] for r in conn.execute("SELECT id FROM paper WHERE subject_id = ?", (subject,))}
    return {pid: p for pid, p in problems.items() if p["paper_id"] in papers}


def topic_insights(conn, user_id, subject=None, history=None):
    """[{topic_id, name, accuracy, accuracy_low, accuracy_high, attempted, correct, avg_time_sec, trend,
    trend_delta, mastery_score, mastery_adjusted}, ...]

    accuracy_low/high: the 95% range the true accuracy plausibly lies in. mastery_score is the raw
    difficulty-weighted figure; mastery_adjusted blends in the student's own average so a topic with
    a couple of answers doesn't read as 0% or 100%. avg_time_sec is per problem (problem_times).
    subject, when given, keeps to the topics in that subject's tree. history: the student's
    answer_history, when the caller already has it."""
    names = {t["id"]: t["name"] for t in db.query(conn, "topic")}
    in_subject = _topic_subjects(conn)
    rows = conn.execute("SELECT * FROM user_topic_stats WHERE user_id = ? ORDER BY topic_id", (user_id,)).fetchall()
    total_w = sum(r["weighted_total"] for r in rows)
    prior = sum(r["weighted_correct"] for r in rows) / total_w if total_w else 0.5
    times = _topic_times(conn, user_id, history)
    out = []
    for row in rows:
        if subject is not None and in_subject.get(row["topic_id"]) != subject:
            continue
        trend, delta = _trend(row)
        low, high = wilson(row["correct"], row["attempted"])
        out.append({
            "topic_id": row["topic_id"],
            "name": names.get(row["topic_id"], row["topic_id"]),
            "attempted": row["attempted"],
            "correct": row["correct"],
            "accuracy": row["correct"] / row["attempted"] if row["attempted"] else None,
            "accuracy_low": low,
            "accuracy_high": high,
            "avg_time_sec": _mean(times.get(row["topic_id"], [])),
            "mastery_score": 100 * row["weighted_correct"] / row["weighted_total"] if row["weighted_total"] else None,
            "mastery_adjusted": 100 * (row["weighted_correct"] + PRIOR_WEIGHT * prior)
                                / (row["weighted_total"] + PRIOR_WEIGHT),
            "trend": trend,
            "trend_delta": delta,
        })
    return out


def practice_time(conn, user_id):
    """(average seconds, number of timed problems) over a student's practice answers, each problem
    counted once with its longest timed answer (see problem_times)."""
    avg, n = conn.execute("SELECT AVG(t), COUNT(t) FROM (SELECT MAX(time_sec) AS t FROM attempt "
                          "WHERE user_id = ? AND time_sec > 0 GROUP BY problem_id)", (user_id,)).fetchone()
    return avg, n


def recommendations(conn, user_id, limit=5, subject=None, insights=None):
    """-> (weak_topics, untouched_topics). weak_topics ranked worst-first among topics
    with enough signal; untouched_topics are leaf topics the user has never attempted.
    subject, when given, keeps to the topics in that subject's tree. insights:
    topic_insights(conn, user_id, subject), when the caller already has it."""
    if insights is None:
        insights = topic_insights(conn, user_id, subject)
    seen = {t["topic_id"] for t in insights}

    weak = [t for t in insights if t["attempted"] >= MIN_ATTEMPTS_FOR_WEAK and t["accuracy"] is not None
            and t["accuracy_high"] < WEAK_CEILING]
    weak.sort(key=lambda t: (1 - t["accuracy"]) * math.log1p(t["attempted"]), reverse=True)

    all_topics = db.query(conn, "topic")
    names = {t["id"]: t["name"] for t in all_topics}
    leaf_ids = {t["id"] for t in all_topics if t["parent_id"] is not None
                and (subject is None or t["subject_id"] == subject)}
    untouched = [{"topic_id": tid, "name": names[tid]} for tid in leaf_ids if tid not in seen]
    untouched.sort(key=lambda t: t["name"])

    return weak[:limit], untouched[:limit]


# ---------------------------------------------------------------- per-subject progress (Profile)

DEFAULT_BUDGET_SEC = 180   # time per question when a paper has no duration
MIN_COMPARE = 3            # fewer than this in the "latest" group is too little to compare
TREND_BUCKETS = 8          # points on the progress charts
APTITUDE_SUBJECT = "aptitude"


def answer_history(conn, user_id):
    """Every graded answer a student has given, oldest first: practice attempts and the
    answered questions of finished mocks. [{problem_id, correct, time_sec, at}], at in unix seconds."""
    out = [{"problem_id": r["problem_id"], "correct": bool(r["correct"]), "time_sec": r["time_sec"] or 0,
            "at": float(r["at"])}
           for r in conn.execute("SELECT problem_id, correct, time_sec, CAST(strftime('%s', created_at) AS REAL) AS at "
                                 "FROM attempt WHERE user_id = ? ORDER BY id", (user_id,))]
    for mock in db.query(conn, "mock", "WHERE user_id = ? AND result IS NOT NULL", (user_id,)):
        for q in mock["result"]["questions"]:
            if q["outcome"] != "blank":
                out.append({"problem_id": q["problem_id"], "correct": q["outcome"] == "correct",
                            "time_sec": q.get("time_sec") or 0, "at": mock["submitted_at"]})
    out.sort(key=lambda a: a["at"])      # stable, so answers at the same moment keep their order
    return out


NOT_SUBJECTS = {"gate"}


def subjects_of(problem):
    """The top-level subjects a problem counts towards (aptitude questions form their own)."""
    if problem.get("aptitude"):
        return [APTITUDE_SUBJECT]
    tops = [t.split("/")[0] for t in problem.get("topic_ids") or []]
    return list(dict.fromkeys(t for t in tops if t not in NOT_SUBJECTS)) or ["untagged"]


def _time_budgets(conn):
    """{paper_id: seconds per question}, from each paper's duration and its number of questions."""
    return dict(cache.memo(conn, "time_budgets", lambda: _build_time_budgets(conn)))


def _build_time_budgets(conn):
    counts = dict(conn.execute("SELECT paper_id, COUNT(*) FROM problem WHERE status = 'published' "
                               "GROUP BY paper_id").fetchall())
    return {p["id"]: p["duration_min"] * 60 / counts[p["id"]]
            for p in db.query(conn, "paper") if p["duration_min"] and counts.get(p["id"])}


def _mean(xs):
    return sum(xs) / len(xs) if xs else None


def compare_window(n):
    """How many of the latest answers to set against the overall figure: the last 10
    up to 100 answers, the last 20 up to 150, the last 30 beyond."""
    return 10 if n < 100 else 20 if n < 150 else 30


def _compare(values):
    """Overall mean vs the mean of the latest compare_window values (at most half of them,
    so the latest stay a minority) -> {overall, latest, n} or None if too few to compare."""
    k = min(compare_window(len(values)), len(values) // 2)
    if k < MIN_COMPARE:
        return None
    return {"overall": _mean(values), "latest": _mean(values[-k:]), "n": k}


def _buckets(values):
    """values (oldest first) -> up to TREND_BUCKETS consecutive group means, for the charts."""
    n = len(values)
    if n < 2 * MIN_COMPARE:
        return []
    k = min(TREND_BUCKETS, n // MIN_COMPARE)
    edges = [round(i * n / k) for i in range(k + 1)]
    return [{"mean": _mean(values[a:b]), "from": a + 1, "to": b} for a, b in zip(edges, edges[1:])]


def _pace_notes(timed, budgets):
    """Observations on how answers split by speed -> [{kind, text}], kind 'rush' or 'slow'."""
    wrong = [(a, b) for a, b in zip(timed, budgets) if not a["correct"]]
    right = [(a, b) for a, b in zip(timed, budgets) if a["correct"]]
    notes = []
    rushed = sum(a["time_sec"] < RUSH_FRACTION * b for a, b in wrong)
    if len(wrong) >= MIN_PACE_SAMPLE and rushed / len(wrong) >= 0.4:
        notes.append({"kind": "rush", "text": f"{rushed} of your {len(wrong)} timed wrong answers came in under "
                      f"{round(RUSH_FRACTION * 100)}% of the time budget: likely guesses or slips. Slow down and re-read."})
    slow = sum(a["time_sec"] > SLOW_FACTOR * b for a, b in right)
    if len(right) >= MIN_PACE_SAMPLE and slow / len(right) >= 0.4:
        notes.append({"kind": "slow", "text": f"{slow} of your {len(right)} timed right answers took over "
                      f"{SLOW_FACTOR:g}x the time budget: correct but slow. Drill these for speed."})
    return notes


def _summarise(answers, problems, budgets, total):
    correct = [1.0 if a["correct"] else 0.0 for a in answers]
    timed = [a for a in answers if a["time_sec"] > 0]
    # Times are per problem, the longest of its answers; the pace notes look at each answer.
    per_problem = problem_times(answers)
    times = [t["time_sec"] for t in per_problem]
    solved = len({a["problem_id"] for a in answers if a["correct"]})
    accuracy = _mean(correct)
    avg_time = _mean(times)

    def budget_of(a):
        return budgets.get(problems[a["problem_id"]]["paper_id"], DEFAULT_BUDGET_SEC)
    per_answer_budget = [budget_of(a) for a in timed]
    budget = _mean([budget_of(t) for t in per_problem])
    return {
        "total": total, "solved": solved, "answers": len(answers), "correct": int(sum(correct)),
        "accuracy": accuracy, "avg_time_sec": avg_time, "timed": len(times), "budget_sec": budget,
        # Ring fills, 0..1. Speed is full at or under the paper's time per question.
        "rings": {
            "solved": solved / total if total else 0,
            "accuracy": accuracy or 0,
            "speed": min(1.0, budget / avg_time) if avg_time else 0,
        },
        "pace_notes": _pace_notes(timed, per_answer_budget),
        "accuracy_change": _compare(correct),
        "time_change": _compare(times),
        "accuracy_series": _buckets(correct),
        "time_series": _buckets(times),
    }


def subject_progress(conn, user_id, subject=None, history=None):
    """-> (overall, [area, ...]) for the Profile page. Each has the three ring fills
    (problems solved, accuracy, speed against the paper's time per question), how the
    first answers compare with the latest, and grouped series for the progress charts.
    The areas are the top-level topics. subject, when given (a subject id, see
    app/subjects.py), keeps to the questions in that subject's papers. history: the
    student's answer_history, when the caller already has it."""
    from .queries import published    # queries imports this module
    problems = _in_subject(conn, _problem_index(conn), subject)
    pub = published(conn, subject)
    totals = {}
    for p in pub:
        for s in subjects_of(p):
            totals[s] = totals.get(s, 0) + 1
    budgets = _time_budgets(conn)
    history = [a for a in (answer_history(conn, user_id) if history is None else history)
               if a["problem_id"] in problems]

    by_subject = {}
    for a in history:
        for s in subjects_of(problems[a["problem_id"]]):
            by_subject.setdefault(s, []).append(a)
    names = {t["id"]: t["name"] for t in db.query(conn, "topic")}
    names[APTITUDE_SUBJECT] = "General aptitude"

    subjects = [{"id": s, "name": names.get(s, s.replace("-", " ").capitalize()),
                 **_summarise(answers, problems, budgets, totals.get(s, 0))}
                for s, answers in by_subject.items()]
    subjects.sort(key=lambda s: (-s["answers"], s["name"]))
    overall = _summarise(history, problems, budgets, len(pub)) if history else None
    return overall, subjects


def exam_progress(conn, user_id, subject=None, history=None):
    """-> [exam, ...] for the Profile page's By exam cards, scoped to `subject` when given."""
    from .queries import published
    problems = _in_subject(conn, _problem_index(conn), subject)
    exam_of = {p["id"]: p["exam"] for p in db.query(conn, "paper")}
    totals = {}
    for p in published(conn, subject):
        e = exam_of.get(p["paper_id"])
        if e:
            totals[e] = totals.get(e, 0) + 1
    budgets = _time_budgets(conn)
    by_exam = {}
    for a in (answer_history(conn, user_id) if history is None else history):
        p = problems.get(a["problem_id"])
        e = p and exam_of.get(p["paper_id"])
        if e:
            by_exam.setdefault(e, []).append(a)
    exams = [{"id": e, "name": e, **_summarise(answers, problems, budgets, totals.get(e, 0))}
             for e, answers in by_exam.items()]
    exams.sort(key=lambda s: (-s["answers"], s["name"]))
    return exams


# ---------------------------------------------------------------- attempt-or-skip advice (mocks)

def attempt_advice(conn, user_id, subject=None):
    """Per subject, over finished mocks with negative marking: is the student's accuracy above the
    break-even point, wrong_penalty / (right_marks + wrong_penalty)? Below it, answering loses marks on
    average; well above it, leaving questions blank gives marks away.
    -> [{id, name, attempted, correct, blank, accuracy, low, high, breakeven, verdict, message}],
    verdict 'skip' | 'attempt' | 'balanced'. Subjects without negative marking, or with few questions, are left out.
    subject, when given (a subject id, see app/subjects.py), keeps to the questions in that subject's papers."""
    problems = _in_subject(conn, _problem_index(conn), subject)
    names = {t["id"]: t["name"] for t in db.query(conn, "topic")}
    names[APTITUDE_SUBJECT] = "General aptitude"
    acc = {}
    for mock in db.query(conn, "mock", "WHERE user_id = ? AND result IS NOT NULL", (user_id,)):
        for q in mock["result"]["questions"]:
            p = problems.get(q["problem_id"])
            if not p:
                continue
            rule = scoring.rule_for({**p, "source": {**(p.get("source") or {}), "section": q.get("section")}},
                                    mock["scoring_rules"])
            penalty = -rule["wrong"]
            if penalty <= 0 or rule["correct"] <= 0:
                continue
            breakeven = penalty / (rule["correct"] + penalty)
            for s in subjects_of(p):
                a = acc.setdefault(s, {"correct": 0, "wrong": 0, "blank": 0, "be_sum": 0.0, "n": 0})
                a[q["outcome"]] += 1
                a["be_sum"] += breakeven
                a["n"] += 1

    def pct(x):
        return f"{round(x * 100)}%"

    out = []
    for s, a in acc.items():
        attempted = a["correct"] + a["wrong"]
        if a["n"] < MIN_ADVICE_QUESTIONS or attempted == 0:
            continue
        breakeven = a["be_sum"] / a["n"]
        accuracy = a["correct"] / attempted
        low, high = wilson(a["correct"], attempted)
        blank_share = a["blank"] / a["n"]
        if high < breakeven:
            verdict = "skip"
            msg = (f"Right {pct(accuracy)} of the time when you answer, below the {pct(breakeven)} break-even for this "
                   f"marking scheme, so guesses cost marks. Skip questions you aren't fairly sure of.")
        elif accuracy > breakeven + 0.05 and blank_share >= BLANK_SHARE_HIGH:
            verdict = "attempt"
            msg = (f"You left {pct(blank_share)} blank but are right {pct(accuracy)} when you answer (break-even is "
                   f"{pct(breakeven)}). Attempting more of these should raise your score.")
        else:
            verdict = "balanced"
            msg = (f"Right {pct(accuracy)} when answered, break-even {pct(breakeven)}, "
                   f"{pct(blank_share)} left blank: about right.")
        out.append({"id": s, "name": names.get(s, s.replace("-", " ").capitalize()),
                    "attempted": attempted, "correct": a["correct"], "blank": a["blank"],
                    "accuracy": accuracy, "low": low, "high": high, "breakeven": breakeven,
                    "verdict": verdict, "message": msg})
    order = {"skip": 0, "attempt": 1, "balanced": 2}
    out.sort(key=lambda r: (order[r["verdict"]], -r["attempted"], r["name"]))
    return out
