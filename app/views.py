"""All pages: Home, Browse, Solve, Mock (start, exam, results) and Review."""

import json
import re
import secrets
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlencode

from flask import (Blueprint, abort, current_app, flash, g, jsonify, make_response, redirect,
                   render_template, request, session, url_for)
from flask_login import current_user
from werkzeug.datastructures import MultiDict

from . import analytics, bookmarks, community, db, notes, queries, reports, scoring, settings, subjects
from .admin import admin_required
from .db import get_db
from .papers import PaperFormatError, parse_paper_md, reset_problem_to_file

bp = Blueprint("main", __name__)

PAGE_SIZE = 25                      # problems shown per page on the Problem bank, "View more" adds this many
MAX_ANSWER_TIME_SEC = 3 * 3600      # longer than this is a forgotten tab, not a real attempt
FILTERS = ("exam", "year", "topic", "type", "difficulty", "solved", "bookmarked", "part")
MULTI_FILTERS = ("exam", "year", "topic", "type", "difficulty")    # several values (Ctrl-click) are OR-ed
PAPER_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,80}$")


def current_user_id():
    return current_user.id if current_user.is_authenticated else None


def current_filters(args=None):
    args = request.args if args is None else args
    f = {k: args.get(k, "") for k in FILTERS}
    f.update({k: list(dict.fromkeys(v for v in args.getlist(k) if v)) for k in MULTI_FILTERS})
    f["part"] = "aptitude" if f["part"] == "aptitude" else ""      # "" = the subject questions
    return f


def filter_qs(f, nav=""):
    """Query string for links to problems: the filters, plus the saved list's token (see browse)."""
    return urlencode({**{k: v for k, v in f.items() if v}, **({"list": nav} if nav else {})}, doseq=True)


def parse_elapsed(form):
    """Seconds the question timer reported with an answer, or None if absent or implausible."""
    try:
        sec = float(form.get("elapsed", ""))
    except ValueError:
        return None
    return round(sec, 1) if 0 < sec <= MAX_ANSWER_TIME_SEC else None


def parse_response(problem, form):
    """Answer widget form fields -> the response format scoring.grade expects."""
    if problem["type"] == "NAT":
        raw = (form.get("value") or "").strip()
        try:
            return [float(raw)] if raw else None
        except ValueError:
            return None
    if problem["type"] == "SA":
        raw = (form.get("value") or "").strip()
        return [raw] if raw else None
    try:
        picked = sorted({int(x) for x in form.getlist("choice")})
    except ValueError:
        return None
    return picked or None


# ---------------------------------------------------------------- home

# Floating on the home page (static/js/home.js), a few at a time, picked at random.
QUOTES = [
    ("Judiciously chosen problems can be the best way of guiding the learner toward enlightenment.",
     "Ravi Vakil, The Rising Sea"),
    ("The only way to learn mathematics is to do mathematics.", "Paul Halmos"),
    ("It is impossible to overstate the importance of problems in mathematics.", "Howard Eves"),
    ("I do believe that problems are the heart of mathematics.", "Paul Halmos"),
    ("Don't just read it; fight it! Ask your own questions, look for your own examples.", "Paul Halmos"),
    ("Solving problems is a practical art, like swimming, or skiing, or playing the piano: "
     "you can learn it only by imitation and practice.", "George Pólya"),
    ("If you can't solve a problem, then there is an easier problem you can solve: find it.", "George Pólya"),
    ("A great discovery solves a great problem, but there is a grain of discovery in the solution "
     "of any problem.", "George Pólya, How to Solve It"),
    ("As long as a branch of science offers an abundance of problems, so long is it alive.", "David Hilbert"),
    ("We must know. We will know.", "David Hilbert"),
    ("There is no royal road to geometry.", "Euclid"),
    ("It is not knowledge, but the act of learning, not possession but the act of getting there, "
     "which grants the greatest enjoyment.", "Carl Friedrich Gauss"),
    ("Young man, in mathematics you don't understand things. You just get used to them.",
     "John von Neumann"),
    ("A mathematician is a machine for turning coffee into theorems.", "Alfréd Rényi"),
]


@bp.get("/")
def home():
    if request.args:                    # an old Problem bank link, from when it lived at /
        return redirect(url_for("main.browse", **request.args.to_dict(flat=False)))
    return render_template("home.html", quotes=QUOTES)


@bp.get("/how-it-works")
def how_it_works():
    from . import rating
    return render_template("how_it_works.html", min_answers=rating.MIN_ANSWERS)


# ---------------------------------------------------------------- browse + solve

@bp.get("/browse")
def browse():
    conn = get_db()
    f = current_filters()
    subject = subjects.current_id()
    if f["topic"] and not f["part"] and all(queries.is_aptitude_topic(conn, t, subject) for t in f["topic"]):
        f["part"] = "aptitude"          # e.g. a link from the profile to an aptitude topic
    items = queries.list_problems(conn, f, user_id=current_user_id(), cid=g.cid, subject=subject)
    names = queries.topic_names(conn)
    total = len(items)
    # Solving or bookmarking changes what these filters match, so Previous/Next walk the list as it
    # is now, saved, instead of working it out again on every problem.
    nav = queries.save_nav_list(conn, [p["id"] for p in items]) if f["solved"] or f["bookmarked"] else ""
    if request.args.get("fragment"):        # "View more": just the next page of cards
        start = max(request.args.get("offset", 0, type=int), 0)
        page = items[start:start + PAGE_SIZE]
        resp = make_response(render_template("_problem_cards.html", items=page, qs=filter_qs(f, nav), names=names))
        resp.headers["X-Remaining"] = str(max(total - start - len(page), 0))
        resp.headers["Cache-Control"] = "private, no-cache"     # revalidate: progress chips change
        resp.add_etag()
        return resp.make_conditional(request)
    # A problem opened from elsewhere (Bookmarks, Notebook, a redirect) still counts within this list.
    session["bank"] = filter_qs(f, nav)
    # Without JavaScript "View more" is a link that asks for a longer first page.
    shown =min(max(request.args.get("shown", PAGE_SIZE, type=int), PAGE_SIZE), max(total, PAGE_SIZE))
    filters = {k: v for k, v in f.items() if v}
    return render_template("browse.html", items=items[:shown], f=f, qs=filter_qs(f, nav), total=total,
                           remaining=max(total - shown, 0), page_size=PAGE_SIZE,
                           more_args={**filters, "shown": shown + PAGE_SIZE},
                           frag_args={**filters, "fragment": 1, "offset": shown},
                           fv=queries.filter_values(conn, aptitude=f["part"] == "aptitude", subject=subject),
                           names=names)


def problem_nav(conn, problem, args, user_id):
    """Where problem sits in the list that args (filters, and a saved list's token) describe:
    ({pos, count, prev, next}, query string for links that stay in that list). pos is -1 if it isn't there."""
    f = current_filters(args)
    if problem["aptitude"]:
        f["part"] = "aptitude"          # previous/next stay within the aptitude questions
    nav_id = args.get("list", "")
    ids = queries.nav_list(conn, nav_id)          # the list saved when the filter was applied
    if ids is None or problem["id"] not in ids:   # none, or expired: the filtered list as it is now
        nav_id = ""
        ids = [p["id"] for p in queries.list_problems(conn, f, user_id=user_id, cid=g.cid,
                                                      subject=subjects.current_id())]
    pos = ids.index(problem["id"]) if problem["id"] in ids else -1
    return ({"pos": pos, "count": len(ids),
             "prev": ids[pos - 1] if pos > 0 else None,
             "next": ids[pos + 1] if 0 <= pos < len(ids) - 1 else None}, filter_qs(f, nav_id))


@bp.route("/problem/<pid>", methods=["GET", "POST"])
def solve(pid):
    conn = get_db()
    problem = queries.get_published_problem(conn, pid)
    if problem is None:
        abort(404)
    subjects.follow_problem(problem)
    user_id = current_user_id()
    # Previous/next and "n of N" follow the filters in the link; a link without any (from Bookmarks,
    # the Notebook, a redirect) uses the problem bank's last filters, and failing that all problems.
    linked = any(request.args.get(k) for k in (*FILTERS, "list"))
    sources = [request.args if linked else MultiDict(parse_qsl(session.get("bank", ""))), MultiDict()]
    for args in sources:
        nav, qs = problem_nav(conn, problem, args, user_id)
        if nav["pos"] >= 0:
            break

    timer = settings.question_timer()       # None unless a logged-in student turned timing on
    solved = queries.attempt_summary(conn, user_id=user_id, cid=g.cid).get(pid, False)
    if solved:
        timer = None                        # already solved: no clock, nothing to time
    track = user_id is not None and not solved
    result, error, chosen, time_taken = None, None, [], None
    if user_id is not None and request.method == "GET":
        analytics.record_view(conn, user_id, pid)
        conn.commit()
    if solved and request.method == "GET" and not request.args.get("retry"):
        # Coming back to a solved question shows it solved, with the answer revealed;
        # "Try again" (?retry=1) brings the blank form back.
        done = queries.solving_response(conn, pid, user_id=user_id, cid=g.cid)
        chosen = done or []
        result = {"correct": True, "answer": problem["answer"]}
    if request.method == "POST":
        response = parse_response(problem, request.form)
        verdict = scoring.grade(problem, response)
        chosen = response or []
        if verdict is None:
            error = "Choose an answer before checking."
        else:
            time_taken = parse_elapsed(request.form) if track else None
            hint_used = int(track and request.form.get("hint_used") == "1")
            db.insert(conn, "attempt", {"client_id": g.cid, "user_id": user_id, "problem_id": pid,
                                        "response": response, "correct": int(verdict), "time_sec": time_taken,
                                        "hint_used": hint_used})
            if user_id is not None:
                analytics.record_attempt(conn, user_id, problem, verdict, time_taken, hint_used=bool(hint_used))
            conn.commit()
            result = {"correct": verdict, "answer": problem["answer"]}

    if user_id is not None:
        last = conn.execute("SELECT response, correct FROM attempt WHERE user_id = ? AND problem_id = ? "
                            "ORDER BY id DESC LIMIT 1", (user_id, pid)).fetchone()
    else:
        last = conn.execute("SELECT response, correct FROM attempt WHERE client_id = ? AND user_id IS NULL "
                            "AND problem_id = ? ORDER BY id DESC LIMIT 1", (g.cid, pid)).fetchone()
    paper = db.get(conn, "paper", problem["paper_id"]) if problem["paper_id"] else None
    return render_template(
        "solve.html", p=problem, paper=paper, nav=nav, qs=qs, result=result, error=error,
        timer=timer, track=track, time_taken=time_taken,
        chosen=chosen if problem["type"] not in ("NAT", "SA") else [],
        nat_value=(chosen[0] if chosen and problem["type"] in ("NAT", "SA") else None),
        last=({"response": json.loads(last["response"]), "correct": bool(last["correct"])}
              if last and result is None else None),
        names=queries.topic_names(conn), notebook=notes.notebook_state(conn, pid),
        bookmark=bookmarks.state_for(conn, pid), thread=community.thread_state(conn, pid),
        report=reports.state_for(conn, pid))


# ---------------------------------------------------------------- mocks

@bp.get("/mock")
def mock_home():
    conn = get_db()
    subject = subjects.current_id()
    history = queries.mock_history(conn, g.cid)
    blueprints = queries.blueprints_for(queries.load_blueprints(current_app.config["BLUEPRINT_DIR"]).values(),
                                        subject)
    return render_template("mock_home.html", papers=queries.papers_summary(conn, subject),
                           f={k: [] for k in MULTI_FILTERS},
                           fv=queries.filter_values(conn, aptitude=False, subject=subject),
                           custom_defaults={"count": 20, "minutes": 60},
                           blueprints=[{**b, "questions": sum(s["count"] for s in b["sections"])}
                                       for b in blueprints],
                           active=[m for m in history if not m["submitted"]],
                           done=[m for m in history if m["submitted"]])


def _whole_number(raw, default):
    try:
        return int(float(raw))
    except (TypeError, ValueError, OverflowError):
        return default


@bp.post("/mock/start")
def mock_start():
    conn = get_db()
    paper_id, blueprint_id = request.form.get("paper_id"), request.form.get("blueprint_id")
    try:
        if request.form.get("custom"):
            spec = queries.build_custom(conn, current_filters(request.form),
                                        _whole_number(request.form.get("count"), 20),
                                        _whole_number(request.form.get("minutes"), 60),
                                        subject=subjects.current_id())
        elif paper_id:
            spec = queries.build_replay(conn, paper_id)
        else:
            bp_ = queries.load_blueprints(current_app.config["BLUEPRINT_DIR"]).get(blueprint_id or "")
            if bp_ is None:
                raise LookupError("Blueprint not found")
            spec = queries.build_generated(conn, bp_, subject=subjects.current_id())
    except (LookupError, ValueError) as e:
        flash(str(e), "error")
        return redirect(url_for("main.mock_home"))
    mid = queries.create_mock(conn, g.cid, spec, user_id=current_user_id())
    return redirect(url_for("main.mock_session", mid=mid))


def _own_mock(mid):
    conn = get_db()
    mock = queries.get_mock(conn, mid, g.cid)
    if mock is None:
        abort(404)
    return conn, queries.expire_if_due(conn, mock)


@bp.get("/mock/<mid>")
def mock_session(mid):
    conn, mock = _own_mock(mid)
    if mock["submitted_at"] is not None:
        return redirect(url_for("main.mock_result", mid=mid))
    problems = queries.mock_problems(conn, mock)
    state = {
        "id": mock["id"], "deadline": mock["deadline"], "now": time.time(),
        "order": [pid for s in mock["sections"] for pid in s["problem_ids"] if pid in problems],
        "types": {pid: problems[pid]["type"] for pid in problems},
        "responses": mock["responses"], "times": mock["times"], "flags": mock["flags"],
        "saveUrl": url_for("main.mock_state", mid=mid),
        "submitUrl": url_for("main.mock_submit", mid=mid),
        "resultUrl": url_for("main.mock_result", mid=mid),
    }
    by_section = (mock["scoring_rules"] or {}).get("by_section") or {}
    limits = {s["id"]: by_section[s["id"]]["limit"] for s in mock["sections"] if (by_section.get(s["id"]) or {}).get("limit")}
    return render_template("mock_session.html", mock=mock, problems=problems, state=state, limits=limits,
                           rules_verified=bool((mock["scoring_rules"] or {}).get("verified")))


@bp.post("/mock/<mid>/state")
def mock_state(mid):
    conn, mock = _own_mock(mid)
    if mock["submitted_at"] is not None:
        return jsonify(error="This mock has already been submitted"), 409
    db.update(conn, "mock", mid, queries.clean_state(mock, request.get_json(silent=True) or {}))
    conn.commit()
    return jsonify(saved=True, now=time.time())


@bp.post("/mock/<mid>/submit")
def mock_submit(mid):
    conn, mock = _own_mock(mid)
    if mock["submitted_at"] is None:
        late = time.time() > mock["deadline"] + queries.SUBMIT_GRACE_SEC
        body = request.get_json(silent=True)
        if body and not late:
            state = queries.clean_state(mock, body)
            mock.update(state)
            db.update(conn, "mock", mid, state)
        queries.finish_mock(conn, mock, auto=late)
    url = url_for("main.mock_result", mid=mid)
    return jsonify(result_url=url) if request.is_json else redirect(url)


@bp.get("/mock/<mid>/result")
def mock_result(mid):
    conn, mock = _own_mock(mid)
    if mock["submitted_at"] is None:
        return redirect(url_for("main.mock_session", mid=mid))
    show = request.args.get("show", "all")
    questions = mock["result"]["questions"]
    shown = [q for q in questions if show == "all" or q["outcome"] == show]
    return render_template("results.html", mock=mock, r=mock["result"], show=show, shown=shown,
                           problems=queries.mock_problems(conn, mock), names=queries.topic_names(conn),
                           used=min(mock["submitted_at"] - mock["started_at"], mock["duration_min"] * 60))


# ---------------------------------------------------------------- review

@bp.route("/review/login", methods=["GET", "POST"])
def review_login():
    error = None
    if request.method == "POST":
        if secrets.compare_digest(request.form.get("token", ""), current_app.config["ADMIN_TOKEN"]):
            session["admin"] = True
            nxt = request.args.get("next") or url_for("main.review")
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("main.review"))
        error = "That token isn't right."
    return render_template("review_login.html", error=error)


@bp.post("/review/logout")
def review_logout():
    session.pop("admin", None)
    return redirect(url_for("main.browse"))


def _review_url(**params):
    keep = {k: request.args.get(k) or request.form.get("_" + k) for k in ("status", "paper")}
    keep.update(params)
    return url_for("main.review", **{k: v for k, v in keep.items() if v})


@bp.get("/review")
@admin_required
def review():
    return _render_review()


def _render_review(draft=None, errors=None, status_code=200):
    conn = get_db()
    status = request.args.get("status") or request.form.get("_status") or "needs_review"
    paper = request.args.get("paper") or request.form.get("_paper") or ""
    selected = request.args.get("id") or request.form.get("_id")
    rows = db.query(conn, "problem")
    items = sorted([p for p in rows if (status == "all" or p["status"] == status)
                    and (not paper or p["paper_id"] == paper)], key=queries.sort_key)
    counts = dict(conn.execute("SELECT status, COUNT(*) FROM problem GROUP BY status").fetchall())
    problem = db.get(conn, "problem", selected) if selected else None
    paper_row = db.get(conn, "paper", problem["paper_id"]) if problem and problem["paper_id"] else None
    return render_template(
        "review.html", items=items, counts=counts, status=status, paper=paper, selected=selected,
        problem=problem, paper_row=paper_row, draft=draft or problem, errors=errors or [],
        papers=db.query(conn, "paper", "WHERE active = 1 ORDER BY exam, year"),
        subject_names={s["id"]: s["name"] for s in db.query(conn, "subject")},
        # The topics offered for a question are its subject's (it can keep any it already has).
        topics=queries.topic_tree(conn, paper_row["subject_id"] if paper_row else None),
        names=queries.topic_names(conn),
        report=current_app.extensions["paper_sync"].report,
        user_reports=reports.for_problem(conn, problem["id"]) if problem else [],
        open_reports=reports.open_count(conn)), status_code


@bp.post("/review/<pid>")
@admin_required
def review_save(pid):
    conn = get_db()
    problem = db.get(conn, "problem", pid)
    if problem is None:
        abort(404)
    action = request.form.get("action", "save")

    if action == "reset":
        if reset_problem_to_file(conn, pid, current_app.config["PAPERS_DIR"]):
            flash("Reset to the version in the paper file.", "ok")
        else:
            flash("Couldn't find this question in its paper file.", "error")
        return redirect(_review_url(id=pid))

    form = request.form
    qtype = form.get("type", problem["type"])
    errors = []
    if qtype in ("MCQ", "MSQ"):
        options = [o.strip() for o in form.getlist("option")]
        answer = sorted({int(x) for x in form.getlist("correct") if x.isdigit()})
    elif qtype == "TF":
        options, answer = ["True", "False"], [int(form.get("tf", "0") == "1")]
    elif qtype == "SA":
        options = []
        extra = [line.strip() for line in form.get("sa_accept", "").splitlines()]
        answer = [form.get("sa_answer", "").strip()] + [a for a in extra if a]
        if not answer[0]:
            answer, errors = [], ["SA needs an answer"]
    else:
        options = []
        try:
            answer = [float(form.get("nat_answer", ""))]
        except ValueError:
            answer, errors = [], ["NAT needs one numeric answer"]
    try:
        tolerance = float(form["tolerance"]) if form.get("tolerance", "").strip() else None
    except ValueError:
        tolerance, errors = None, errors + ["tolerance must be a number"]
    difficulty = form.get("difficulty", "")
    status = {"publish": "published", "unpublish": "needs_review"}.get(action, problem["status"])

    changes = {
        "type": qtype, "statement_latex": form.get("statement_latex", "").replace("\r\n", "\n"),
        "options": options, "answer": answer, "tolerance": tolerance,
        "topic_ids": list(dict.fromkeys(t for t in form.getlist("topic") if t)),
        "difficulty": int(difficulty) if difficulty.isdigit() else None,
        "hint_latex": form.get("hint_latex", "").replace("\r\n", "\n").strip() or None,
        "solution_latex": form.get("solution_latex", "").replace("\r\n", "\n").strip() or None,
        "status": status,
    }
    merged = {**problem, **changes}
    known = {r["id"] for r in conn.execute("SELECT id FROM topic")}
    errors += queries.validate_problem(merged, known)
    if errors:
        return _render_review(draft=merged, errors=errors, status_code=422)

    db.update(conn, "problem", pid, {**changes, "edited": 1, "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")})
    conn.commit()
    flash({"publish": "Published.", "unpublish": "Unpublished."}.get(action, "Saved."), "ok")
    return redirect(_review_url(id=pid))


@bp.post("/review/upload")
@admin_required
def review_upload():
    upload = request.files.get("paper")
    if not upload or not upload.filename:
        flash("Choose a .md file to upload.", "error")
        return redirect(_review_url())
    if not upload.filename.lower().endswith(".md"):
        flash("Papers must be .md files in the paper format (see data/paper-template.md).", "error")
        return redirect(_review_url())
    try:
        text = upload.read().decode("utf-8-sig").replace("\r\n", "\n")
        paper, problems = parse_paper_md(text)
    except UnicodeDecodeError:
        flash("The file isn't UTF-8 text.", "error")
        return redirect(_review_url())
    except Exception as e:  # PaperFormatError, YAML errors: report them as-is
        flash(f"Not uploaded: {e}", "error")
        return redirect(_review_url())
    if not PAPER_ID_RE.match(str(paper["id"])):
        flash("Not uploaded: the paper id may only use lowercase letters, digits, '.', '-' and '_'.", "error")
        return redirect(_review_url())

    sync = current_app.extensions["paper_sync"]
    papers_dir = Path(current_app.config["PAPERS_DIR"])
    existing = next((f["file"] for f in sync.report["files"] if f["paper_id"] == paper["id"]), None)
    target = papers_dir / (existing or f"{paper['id']}.md")
    target.write_text(text, encoding="utf-8", newline="\n")
    sync.maybe_sync(get_db(), force=True)

    entry = next((f for f in sync.report["files"] if f["file"] == target.name), None)
    if entry and entry["ok"]:
        verb = "Updated" if existing else "Added"
        flash(f"{verb} {paper['title'] or paper['id']}: {entry['questions']} questions "
              f"({entry['inserted']} new, {entry['refreshed']} updated, {entry['kept_edits']} kept your edits).", "ok")
        for w in entry["warnings"]:
            flash(w, "warn")
    else:
        flash(f"Saved {target.name} but it didn't import: {entry['error'] if entry else 'unknown error'}", "error")
    return redirect(_review_url(paper=paper["id"]))


@bp.post("/review/sync")
@admin_required
def review_sync():
    current_app.extensions["paper_sync"].maybe_sync(get_db(), force=True)
    flash("Re-read data/papers.", "ok")
    return redirect(_review_url())


@bp.app_errorhandler(404)
def not_found(_e):
    return render_template("message.html", title="Not found",
                           message="That page or question doesn't exist, or isn't published yet."), 404
