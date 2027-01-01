"""Site traffic and usage for Review > Site stats.

Tracking: every full page load (GET, HTML, 200) is counted by `track`, an after_request hook. Loads from one
browser (the session cookie's cid) with no gap over VISIT_GAP make one `visit` row. The page's heartbeat
(static/js/common.js) posts the seconds the tab was visible and in use to /visit/beat, which adds them to
the visit, so "time on site" counts reading and solving, not a tab left open overnight.

Not counted: the Review screens, anyone logged in to Review, bots (by user agent), and the fragments that
pages fetch for themselves. No IP address is stored; the referrer is kept as its host only.

The stats page also reads the tables the app keeps anyway (users, answers, mocks, threads, notes).
"""

import datetime
import json
import re
import statistics
from urllib.parse import urlsplit

from flask import Blueprint, g, render_template, request, session
from flask_login import current_user

from . import db
from .admin import admin_required
from .db import get_db

bp = Blueprint("sitestats", __name__)

VISIT_GAP = "-30 minutes"          # SQLite modifier: a longer pause starts a new visit
MAX_BEAT_SEC = 120                 # the page beats every minute; more than this in one beat isn't believed
RANGES = {"7": 7, "30": 30, "90": 90, "365": 365}
IST_SHIFT = "+330 minutes"         # SQLite modifier: UTC stamps -> India time, so days match the site's
BOT_RE = re.compile(r"bot|crawl|spider|slurp|fetch|scan|monitor|preview|curl|wget|python|httpx|go-http|java/|"
                    r"headless|lighthouse|facebookexternalhit|whatsapp|telegram", re.I)
TOP = 10
# Seconds spent in a finished mock. A mock left open is auto-submitted on the student's next visit, maybe
# days later, so the time stops at its deadline.
MOCK_SEC = "CASE WHEN submitted_at IS NOT NULL THEN MIN(submitted_at, deadline) - started_at END"
# Visits with a `person` column: a browser that has ever been logged in counts as that account (all its
# visits, before and after), so one student on a phone and a laptop is one person; a browser that never
# logged in is a person of its own. Prefix a query with it and read FROM pv. A browser shared by several
# accounts gives its anonymous visits to one of them.
PEOPLE = ("WITH link AS (SELECT client_id, MAX(user_id) AS linked FROM visit WHERE user_id IS NOT NULL "
          "GROUP BY client_id), "
          "pv AS (SELECT v.*, COALESCE(v.user_id, l.linked) AS uid, "
          "CASE WHEN COALESCE(v.user_id, l.linked) IS NULL THEN 'c' || v.client_id "
          "ELSE 'u' || COALESCE(v.user_id, l.linked) END AS person "
          "FROM visit v LEFT JOIN link l ON l.client_id = v.client_id) ")


# ---------------------------------------------------------------- tracking

def _counted():
    """Whether this request is a person's visit worth counting (not the admin, a bot or a Review page)."""
    if session.get("admin") or request.path.startswith("/review"):
        return False
    ua = request.headers.get("User-Agent", "")
    return bool(ua) and not BOT_RE.search(ua)


def _device(ua):
    if re.search(r"iPad|Tablet", ua) or ("Android" in ua and "Mobile" not in ua):
        return "tablet"
    return "mobile" if re.search(r"Mobi|iPhone|Android", ua) else "desktop"


def _referrer():
    host = (urlsplit(request.referrer or "").hostname or "").lower()
    host = host[4:] if host.startswith("www.") else host
    own = (request.host.split(":")[0]).lower()
    own = own[4:] if own.startswith("www.") else own
    return host if host and host != own else None


def _current_visit(conn):
    """This browser's visit if it's still going (seen within VISIT_GAP), else None."""
    return conn.execute("SELECT id FROM visit WHERE client_id = ? AND last_seen_at >= datetime('now', ?) "
                        "ORDER BY id DESC LIMIT 1", (g.cid, VISIT_GAP)).fetchone()


def _user_id():
    return current_user.id if current_user.is_authenticated else None


def track(response):
    """after_request: count a full page load."""
    try:
        if (request.method != "GET" or response.status_code != 200 or response.mimetype != "text/html"
                or request.headers.get("X-Requested-With") or request.url_rule is None
                or "cid" not in g or not _counted()):
            return response
        conn = get_db()
        page = request.url_rule.rule
        visit = _current_visit(conn)
        if visit:
            conn.execute("UPDATE visit SET pages = pages + 1, last_seen_at = datetime('now'), "
                         "user_id = COALESCE(?, user_id) WHERE id = ?", (_user_id(), visit["id"]))
        else:
            conn.execute("INSERT INTO visit (client_id, user_id, pages, entry_page, referrer, device) "
                         "VALUES (?, ?, 1, ?, ?, ?)",
                         (g.cid, _user_id(), page, _referrer(), _device(request.headers.get("User-Agent", ""))))
        conn.execute("INSERT INTO page_daily (day, page, views) VALUES (date('now', ?), ?, 1) "
                     "ON CONFLICT (day, page) DO UPDATE SET views = views + 1", (IST_SHIFT, page))
        conn.commit()
    except Exception:            # traffic counting must never break a page
        pass
    return response


@bp.post("/visit/beat")
def beat():
    """The page heartbeat: seconds of use since the last beat."""
    try:
        sec = min(max(float(request.form.get("s", 0)), 0), MAX_BEAT_SEC)
    except ValueError:
        return "", 400
    if sec and _counted():
        conn = get_db()
        visit = _current_visit(conn)
        if visit:
            conn.execute("UPDATE visit SET active_sec = active_sec + ?, last_seen_at = datetime('now'), "
                         "user_id = COALESCE(?, user_id) WHERE id = ?", (sec, _user_id(), visit["id"]))
            conn.commit()
    return "", 204


# ---------------------------------------------------------------- the numbers

def _one(conn, sql, params=()):
    return conn.execute(sql, params).fetchone()[0] or 0


def _ist_day(offset_days=0):
    now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
    return (now - datetime.timedelta(days=offset_days)).date()


def _midnight(conn, days_back):
    """UTC stamp of midnight IST `days_back` days before today."""
    return conn.execute("SELECT datetime(date('now', ?, ?), '-330 minutes')",
                        (IST_SHIFT, f"-{days_back} days")).fetchone()[0]


def _daily(conn, days, since):
    """One row per IST day of the range, days with nothing included, oldest first."""
    rows = {r["day"]: dict(r) for r in conn.execute(
        PEOPLE + "SELECT date(started_at, ?) AS day, COUNT(DISTINCT person) AS people, "
        "COUNT(DISTINCT client_id) AS visitors, COUNT(*) AS visits, "
        "SUM(pages) AS pages, SUM(active_sec) AS active_sec FROM pv WHERE started_at >= ? GROUP BY day",
        (IST_SHIFT, since))}
    answers = dict(conn.execute("SELECT date(created_at, ?) AS day, COUNT(*) FROM attempt WHERE created_at >= ? "
                                "GROUP BY day", (IST_SHIFT, since)).fetchall())
    signups = dict(conn.execute("SELECT date(created_at, ?) AS day, COUNT(*) FROM user WHERE created_at >= ? "
                                "GROUP BY day", (IST_SHIFT, since)).fetchall())
    out = []
    for i in range(days - 1, -1, -1):
        day = _ist_day(i).isoformat()
        r = rows.get(day, {})
        out.append({"day": day, "people": r.get("people", 0), "visitors": r.get("visitors", 0), "visits": r.get("visits", 0),
                    "pages": r.get("pages") or 0, "active_sec": r.get("active_sec") or 0,
                    "answers": answers.get(day, 0), "signups": signups.get(day, 0)})
    return out


def _hours(conn, since):
    counts = dict(conn.execute("SELECT CAST(strftime('%H', started_at, ?) AS INTEGER), COUNT(*) FROM visit "
                               "WHERE started_at >= ? GROUP BY 1", (IST_SHIFT, since)).fetchall())
    return [{"hour": h, "visits": counts.get(h, 0)} for h in range(24)]


def _active(conn):
    """Active people as of now, whatever period the page shows: today, the last 7 and 30 days (IST), and
    stickiness, the average day's people over the last 30 days as a share of the 30 days' people."""
    d1, d7, d30 = _midnight(conn, 0), _midnight(conn, 6), _midnight(conn, 29)
    r = conn.execute(PEOPLE + "SELECT COUNT(DISTINCT CASE WHEN started_at >= ? THEN person END) AS dau, "
                     "COUNT(DISTINCT CASE WHEN started_at >= ? THEN person END) AS wau, "
                     "COUNT(DISTINCT person) AS mau FROM pv WHERE started_at >= ?", (d1, d7, d30)).fetchone()
    person_days = _one(conn, PEOPLE + "SELECT COUNT(*) FROM (SELECT DISTINCT date(started_at, ?), person "
                                      "FROM pv WHERE started_at >= ?)", (IST_SHIFT, d30))
    # Before 30 days of tracking, average over the days tracked so far.
    first = conn.execute("SELECT MIN(date(started_at, ?)) FROM visit", (IST_SHIFT,)).fetchone()[0]
    tracked = min(30, (_ist_day() - datetime.date.fromisoformat(first)).days + 1) if first else 1
    avg = person_days / tracked
    return {"dau": r["dau"], "wau": r["wau"], "mau": r["mau"], "avg_daily": avg,
            "stickiness": avg / r["mau"] if r["mau"] else None}


def _device_mix(conn, since):
    """Logged-in people in the range: how many browsers each used, and which kinds of device."""
    users = conn.execute(PEOPLE + "SELECT uid, COUNT(DISTINCT client_id) AS browsers, "
                         "GROUP_CONCAT(DISTINCT device) AS kinds FROM pv "
                         "WHERE started_at >= ? AND uid IS NOT NULL GROUP BY uid", (since,)).fetchall()
    combos = {}
    for u in users:
        kinds = sorted((u["kinds"] or "unknown").split(","))
        label = f"{kinds[0]} only" if len(kinds) == 1 else " + ".join(kinds)
        combos[label] = combos.get(label, 0) + 1
    n = len(users)
    return {"users": n,
            "browsers_per_user": sum(u["browsers"] for u in users) / n if n else None,
            "multi_browser": sum(u["browsers"] > 1 for u in users),
            "multi_kind": sum("," in (u["kinds"] or "") for u in users),
            "combos": [{"combo": k, "people": v} for k, v in sorted(combos.items(), key=lambda kv: -kv[1])]}


def _problem_label(conn, pid):
    from . import source_label
    p = db.get(conn, "problem", pid)
    return source_label(p) if p else pid


def compute(conn, days):
    """Everything on the stats page, for the last `days` days (None: all time)."""
    if days:
        span = days
        since = _midnight(conn, days - 1)
        since_day = _ist_day(days - 1).isoformat()
    else:               # all time; the daily chart starts at the first tracked visit (at most a year back)
        first = conn.execute("SELECT MIN(date(started_at, ?)) FROM visit", (IST_SHIFT,)).fetchone()[0]
        span = min(365, (_ist_day() - datetime.date.fromisoformat(first)).days + 1) if first else 1
        since, since_day = "1970-01-01 00:00:00", "1970-01-01"
    since_unix = datetime.datetime.strptime(since, "%Y-%m-%d %H:%M:%S").replace(
        tzinfo=datetime.timezone.utc).timestamp()

    v = conn.execute("SELECT COUNT(DISTINCT client_id) AS visitors, COUNT(*) AS visits, COALESCE(SUM(pages), 0) "
                     "AS pages, COALESCE(SUM(active_sec), 0) AS active_sec, SUM(pages = 1) AS bounces, "
                     "COUNT(DISTINCT user_id) AS members FROM visit WHERE started_at >= ?", (since,)).fetchone()
    times = [r[0] for r in conn.execute("SELECT active_sec FROM visit WHERE started_at >= ? AND active_sec > 0",
                                        (since,))]
    returning = _one(conn, "SELECT COUNT(DISTINCT client_id) FROM visit WHERE started_at >= ? AND client_id IN "
                           "(SELECT client_id FROM visit WHERE started_at < ?)", (since, since))
    people = conn.execute(PEOPLE + "SELECT COUNT(DISTINCT person) AS people, "
                          "COUNT(DISTINCT CASE WHEN uid IS NULL THEN client_id END) AS anonymous "
                          "FROM pv WHERE started_at >= ?", (since,)).fetchone()
    traffic = {
        "people": people["people"], "anonymous": people["anonymous"],
        "visitors": v["visitors"], "visits": v["visits"], "pages": v["pages"], "active_sec": v["active_sec"],
        "members": v["members"], "returning": returning,
        "bounce": (v["bounces"] or 0) / v["visits"] if v["visits"] else None,
        "median_sec": statistics.median(times) if times else None,
        "pages_per_visit": v["pages"] / v["visits"] if v["visits"] else None,
        "live": _one(conn, "SELECT COUNT(DISTINCT client_id) FROM visit WHERE last_seen_at >= datetime('now', "
                           "'-5 minutes')"),
    }

    users = {
        "total": _one(conn, "SELECT COUNT(*) FROM user"),
        "new": _one(conn, "SELECT COUNT(*) FROM user WHERE created_at >= ?", (since,)),
        "google": _one(conn, "SELECT COUNT(*) FROM user WHERE google_sub IS NOT NULL"),
        "password": _one(conn, "SELECT COUNT(*) FROM user WHERE password_hash IS NOT NULL"),
    }
    a = conn.execute("SELECT COUNT(*) AS n, SUM(correct) AS correct, SUM(hint_used) AS hints, "
                     "COUNT(DISTINCT COALESCE(user_id, 'c' || client_id)) AS people, "
                     "COUNT(DISTINCT user_id) AS students, SUM(time_sec) AS solve_sec "
                     "FROM attempt WHERE created_at >= ?", (since,)).fetchone()
    m = conn.execute("SELECT COUNT(*) AS started, SUM(submitted_at IS NOT NULL) AS finished, "
                     "SUM(auto_submitted) AS auto, SUM(kind = 'generated') AS generated, "
                     f"SUM({MOCK_SEC}) AS sec "
                     "FROM mock WHERE started_at >= ?", (since_unix,)).fetchone()
    practice = {
        "answers": a["n"], "people": a["people"], "students": a["students"],
        "accuracy": (a["correct"] or 0) / a["n"] if a["n"] else None,
        "hint_rate": (a["hints"] or 0) / a["n"] if a["n"] else None,
        "solve_sec": a["solve_sec"] or 0,
        "mocks_started": m["started"], "mocks_finished": m["finished"] or 0, "mocks_auto": m["auto"] or 0,
        "mocks_generated": m["generated"] or 0, "mock_sec": m["sec"] or 0,
    }
    community = {
        "answers": _one(conn, "SELECT COUNT(*) FROM thread_post WHERE parent_id IS NULL AND NOT deleted "
                              "AND created_at >= ?", (since,)),
        "comments": _one(conn, "SELECT COUNT(*) FROM thread_post WHERE parent_id IS NOT NULL AND NOT deleted "
                               "AND created_at >= ?", (since,)),
        "posters": _one(conn, "SELECT COUNT(DISTINCT user_id) FROM thread_post WHERE created_at >= ?", (since,)),
        "votes": _one(conn, "SELECT COUNT(*) FROM thread_vote"),
        "reports": _one(conn, "SELECT COUNT(*) FROM problem_report WHERE created_at >= ?", (since,)),
        "note_pages": _one(conn, "SELECT COUNT(*) FROM note_page WHERE created_at >= ?", (since,)),
        "note_users": _one(conn, "SELECT COUNT(DISTINCT user_id) FROM note_page WHERE updated_at >= ?", (since,)),
        "bookmarks": _one(conn, "SELECT COUNT(*) FROM bookmark WHERE created_at >= ?", (since,)),
    }

    def rows(sql, params=()):
        return [dict(r) for r in conn.execute(sql, params)]

    pages = rows("SELECT page, SUM(views) AS views FROM page_daily WHERE day >= ? GROUP BY page "
                 "ORDER BY views DESC LIMIT ?", (since_day, TOP))
    entries = rows("SELECT entry_page AS page, COUNT(*) AS visits FROM visit WHERE started_at >= ? "
                   "GROUP BY entry_page ORDER BY visits DESC LIMIT ?", (since, TOP))
    referrers = rows("SELECT COALESCE(referrer, '') AS host, COUNT(*) AS visits FROM visit WHERE started_at >= ? "
                     "GROUP BY host ORDER BY visits DESC LIMIT ?", (since, TOP))
    devices = rows(PEOPLE + "SELECT device, COUNT(DISTINCT person) AS people, COUNT(DISTINCT client_id) AS "
                   "browsers, COUNT(*) AS visits FROM pv WHERE started_at >= ? GROUP BY device "
                   "ORDER BY people DESC, visits DESC", (since,))
    questions = rows("SELECT problem_id, COUNT(*) AS answers, AVG(correct) AS accuracy, "
                     "AVG(time_sec) AS avg_sec FROM attempt WHERE created_at >= ? GROUP BY problem_id "
                     "ORDER BY answers DESC LIMIT ?", (since, TOP))
    # Logged-in students who opened a question in the range and never answered it.
    given_up = rows("SELECT v.problem_id, COUNT(*) AS students FROM problem_view v WHERE v.last_viewed_at >= ? "
                    "AND NOT EXISTS (SELECT 1 FROM attempt t WHERE t.user_id = v.user_id "
                    "AND t.problem_id = v.problem_id) GROUP BY v.problem_id ORDER BY students DESC LIMIT ?",
                    (since, TOP))
    for r in questions + given_up:
        r["label"] = _problem_label(conn, r["problem_id"])
    papers = rows("SELECT p.id, p.title, COUNT(*) AS answers, AVG(t.correct) AS accuracy, "
                  "COUNT(DISTINCT t.user_id) AS students FROM attempt t "
                  "JOIN papers.problem q ON q.id = t.problem_id JOIN papers.paper p ON p.id = q.paper_id "
                  "WHERE t.created_at >= ? GROUP BY p.id ORDER BY answers DESC LIMIT ?", (since, TOP))
    students = rows("SELECT u.id, COALESCE(u.name, u.email) AS name, u.email, "
                    "COALESCE((SELECT SUM(active_sec) FROM visit v WHERE v.user_id = u.id AND v.started_at >= ?), 0) "
                    "AS active_sec, "
                    "(SELECT COUNT(*) FROM attempt t WHERE t.user_id = u.id AND t.created_at >= ?) AS answers, "
                    "COALESCE((SELECT SUM(time_sec) FROM attempt t WHERE t.user_id = u.id AND t.created_at >= ?), 0) "
                    "AS solve_sec, "
                    "(SELECT COUNT(*) FROM mock k WHERE k.user_id = u.id AND k.submitted_at >= ?) AS mocks, "
                    f"COALESCE((SELECT SUM({MOCK_SEC}) FROM mock k WHERE k.user_id = u.id AND k.started_at >= ?), 0) "
                    "AS mock_sec FROM user u ORDER BY solve_sec + mock_sec + active_sec DESC, answers DESC LIMIT ?",
                    (since, since, since, since_unix, since_unix, TOP * 2))
    students = [s for s in students if s["active_sec"] or s["answers"] or s["mocks"]][:TOP]
    tracked_from = conn.execute("SELECT MIN(started_at) FROM visit").fetchone()[0]

    return {"days": days, "span": span, "since": since, "traffic": traffic, "users": users,
            "practice": practice, "community": community, "daily": _daily(conn, span, since),
            "hours": _hours(conn, since), "pages": pages, "entries": entries, "referrers": referrers,
            "devices": devices, "device_mix": _device_mix(conn, since), "active": _active(conn),
            "questions": questions, "given_up": given_up, "papers": papers,
            "students": students, "tracked_from": tracked_from}


# ---------------------------------------------------------------- the page

@bp.get("/review/stats")
@admin_required
def page():
    key = request.args.get("range", "30")
    days = RANGES.get(key)
    if days is None:
        key = "all"
    stats = compute(get_db(), days)
    if request.args.get("format") == "json":
        return json.dumps(stats, default=str), 200, {"Content-Type": "application/json"}
    return render_template("review_stats.html", s=stats, range_key=key, ranges=list(RANGES) + ["all"])
