"""Notebook: a private scratch pad beside each problem, plus the Notebook screen.

A problem can have several pages. A page holds typed text (with $maths$, like the
paper files), a sketch stored as pen strokes, and pasted images. Text and strokes
live in SQLite (note_page). Images are resized in the browser before upload and
saved as files under NOTES_DIR/<user_id>/ with one note_image row each, so app.db
stays small. Every page belongs to one logged-in user and is never shown to anyone
else. Export is a print-friendly page; the browser's "Save as PDF" does the rest.

Running notes are pages that belong to no problem (problem_id is RUNNING): the key points and
results a student collects while solving, reachable beside every problem and on the Notebook
screen. Each remembers the problem it was started on; they download as LaTeX (app/latex_export.py).
"""

import calendar
import functools
import io
import json
import math
import re
import secrets
import threading
import time
from pathlib import Path
from urllib.parse import urlencode

from flask import Blueprint, Response, abort, current_app, jsonify, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from markupsafe import Markup

from . import db, latex_export, queries, settings, subjects
from .db import get_db

bp = Blueprint("notes", __name__, url_prefix="/notes")

MAX_PAGES_PER_PROBLEM = 20
RUNNING = ""                        # problem_id of the running notes
MAX_RUNNING_NOTES = 200
MAX_TITLE = 80
MAX_BODY = 100_000                  # characters of text per page
MAX_STROKES = 5_000
MAX_POINTS = 200_000                # numbers (x and y) across all strokes of a page
MAX_IMAGES_PER_PAGE = 20
MAX_IMAGE_BYTES = 1_500_000         # after the browser has resized it
USER_IMAGE_QUOTA = 200 * 1024 * 1024
SKETCH_WIDTH = 1000                 # logical canvas width; the height grows on request
SKETCH_STRIP_MIN, SKETCH_STRIP_MAX = 40, 200   # height range of one strip of a printed sketch (see sketch_svg)
SKETCH_MIN_H, SKETCH_MAX_H = 400, 6000
# Pen colours by name, so the canvas can follow the light/dark theme. These are
# the colours used on paper (the print view); the screen uses the theme's.
INKS = {"ink": "#1c1d1f", "blue": "#2f5bd3", "red": "#b3261e", "green": "#1d7a46"}
IMAGE_TYPES = {"webp": "image/webp", "png": "image/png", "jpg": "image/jpeg"}
IMAGE_ID_RE = re.compile(r"^[0-9a-f]{32}$")


def api_login_required(view):
    """Like login_required, but answers 401 JSON instead of redirecting the fetch."""
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify(error="Log in to use the notebook."), 401
        return view(*args, **kwargs)
    return wrapped


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())     # same clock as datetime('now')


def _image_path(user_id, image_id, ext):
    return Path(current_app.config["NOTES_DIR"]) / str(user_id) / f"{image_id}.{ext}"


def sniff_image(data):
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:3] == b"\xff\xd8\xff":
        return "jpg"
    return None


def _number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def clean_title(raw):
    if not isinstance(raw, str):
        raise ValueError("title must be text")
    return " ".join(raw.split())[:MAX_TITLE]


def clean_body(raw):
    if not isinstance(raw, str):
        raise ValueError("body must be text")
    if len(raw) > MAX_BODY:
        raise ValueError(f"A page holds at most {MAX_BODY:,} characters; start a new page.")
    return raw.replace("\r\n", "\n")


def clean_sketch(raw):
    """Validate a sketch from the browser; coordinates are kept to a tenth inside the canvas."""
    if not isinstance(raw, dict):
        raise ValueError("sketch must be an object")
    h = raw.get("h", SKETCH_MIN_H)
    if not _number(h):
        raise ValueError("sketch height must be a number")
    h = int(min(max(h, SKETCH_MIN_H), SKETCH_MAX_H))
    strokes = raw.get("strokes", [])
    if not isinstance(strokes, list) or len(strokes) > MAX_STROKES:
        raise ValueError("This sketch has too many strokes; start a new page.")
    out, total = [], 0
    for s in strokes:
        if not isinstance(s, dict):
            raise ValueError("each stroke must be an object")
        p, w = s.get("p"), s.get("w", 2)
        if not isinstance(p, list) or len(p) < 2 or len(p) % 2 or not all(_number(v) for v in p):
            raise ValueError("each stroke needs an even list of coordinates")
        if not _number(w):
            raise ValueError("stroke width must be a number")
        total += len(p)
        if total > MAX_POINTS:
            raise ValueError("This sketch is too large; start a new page.")
        limits = (SKETCH_WIDTH, h)
        out.append({
            "c": s.get("c") if s.get("c") in INKS else "ink",
            "w": round(min(max(w, 1), 40), 1),
            "p": [round(min(max(v, 0), limits[i % 2]), 1) for i, v in enumerate(p)],
        })
    return {"h": h, "strokes": out}


SIMPLIFY_TOLERANCE = 0.35


def simplify(p, tol=SIMPLIFY_TOLERANCE):
    """[x, y, x, y, ...] -> the same line with points it doesn't need dropped. Ends always kept."""
    n = len(p) // 2
    if n < 3:
        return list(p)
    keep = [False] * n
    keep[0] = keep[-1] = True
    tol2 = tol * tol
    stack = [(0, n - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay, bx, by = p[2 * a], p[2 * a + 1], p[2 * b], p[2 * b + 1]
        dx, dy = bx - ax, by - ay
        length2 = dx * dx + dy * dy
        worst, at = -1.0, -1
        for i in range(a + 1, b):
            x, y = p[2 * i] - ax, p[2 * i + 1] - ay
            d2 = (x * x + y * y) if length2 == 0 else (x * dy - y * dx) ** 2 / length2
            if d2 > worst:
                worst, at = d2, i
        if worst > tol2:
            keep[at] = True
            stack += [(a, at), (at, b)]
    return [v for i in range(n) if keep[i] for v in (p[2 * i], p[2 * i + 1])]


def pack_sketch(sketch):
    """A cleaned sketch (absolute "p") -> the stored form (simplified, steps in tenths as "d")."""
    out = []
    for s in sketch.get("strokes") or []:
        t = [round(v * 10) for v in simplify(s["p"])]
        d = t[:2] + [t[i] - t[i - 2] for i in range(2, len(t))]
        out.append({"c": s["c"], "w": s["w"], "d": d})
    return {**sketch, "strokes": out}


def unpack_sketch(sketch):
    """Stored sketch -> absolute "p" coordinates, as the browser and the print view use them."""
    strokes = (sketch or {}).get("strokes")
    if not strokes or all("d" not in s for s in strokes):
        return sketch or {}
    out = []
    for s in strokes:
        if "d" not in s:
            out.append(s)
            continue
        d, p = s["d"], []
        x, y = 0, 0
        for i in range(0, len(d), 2):
            x, y = x + d[i], y + d[i + 1]
            p += [x / 10, y / 10]
        out.append({"c": s["c"], "w": s["w"], "p": p})
    return {**sketch, "strokes": out}


def _stroke_path(pts):
    """SVG path data through the points: quadratic curves via the midpoints, relative steps."""
    t = [round(v * 10) for v in pts]

    def n(v):
        return f"{v / 10:g}"
    d = [f"M{n(t[0])} {n(t[1])}"]
    cx, cy = t[0], t[1]
    for i in range(2, len(t) - 2, 2):
        mx, my = (t[i] + t[i + 2]) // 2, (t[i + 1] + t[i + 3]) // 2
        d.append(f"q{n(t[i] - cx)} {n(t[i + 1] - cy)} {n(mx - cx)} {n(my - cy)}")
        cx, cy = mx, my
    if len(t) >= 4:
        d.append(f"l{n(t[-2] - cx)} {n(t[-1] - cy)}")
    return "".join(d)


def _sketch_cuts(spans, height):
    """Where to cut a printed sketch into strips: crossing fewest strokes, middle of widest band."""
    crossing = [0] * (height + 1)
    for lo, hi in spans:
        a, b = max(0, int(lo)), min(height, int(hi) + 1)
        if a < b:
            crossing[a] += 1
            crossing[b] -= 1
    for y in range(1, height + 1):
        crossing[y] += crossing[y - 1]
    cuts, top = [], 0
    while height - top > SKETCH_STRIP_MAX:
        lo, hi = top + SKETCH_STRIP_MIN, top + SKETCH_STRIP_MAX
        least = min(crossing[lo:hi + 1])
        best, run_start, best_len = lo, None, -1
        for y in range(lo, hi + 2):
            if y <= hi and crossing[y] == least:
                run_start = y if run_start is None else run_start
            elif run_start is not None:
                if y - run_start > best_len:
                    best, best_len = (run_start + y - 1) // 2, y - run_start
                run_start = None
        cuts.append(best)
        top = best
    return cuts


def sketch_svg(sketch):
    """A page's strokes as inline SVG strips for the print view, cropped to what was drawn."""
    sketch = unpack_sketch(sketch)
    strokes = sketch.get("strokes") or []
    if not strokes:
        return Markup("")
    bottom = max(max(s["p"][1::2]) + s["w"] for s in strokes)
    height = min((sketch.get("h") or SKETCH_MIN_H), int(bottom) + 20)
    paths = []
    for s in strokes:
        pts = s["p"]
        if len(pts) == 2:
            pts = pts + [pts[0] + 0.1, pts[1]]
        ys = pts[1::2]
        paths.append((min(ys) - s["w"], max(ys) + s["w"],
                      f'<path d="{_stroke_path(pts)}" stroke="{INKS[s["c"]]}" stroke-width="{s["w"]}"/>'))
    strips = []
    cuts = _sketch_cuts([(lo, hi) for lo, hi, _ in paths], height)
    for top, bottom in zip([0] + cuts, cuts + [height]):
        h = bottom - top
        inside = "".join(m for lo, hi, m in paths if hi >= top and lo <= top + h)
        strips.append(f'<svg viewBox="0 {top} {SKETCH_WIDTH} {h}" fill="none" stroke-linecap="round" '
                      f'stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">{inside}</svg>')
    return Markup('<div class="sketch-print">' + "".join(strips) + "</div>")


def _images(conn, page_id):
    rows = conn.execute("SELECT id, bytes FROM note_image WHERE page_id = ? ORDER BY created_at, rowid",
                        (page_id,)).fetchall()
    return [{"id": r["id"], "bytes": r["bytes"], "url": url_for("notes.image", image_id=r["id"])} for r in rows]


def source_of(conn, pid):
    """{id, label, url} of the problem a running note was started on, if it is still there."""
    from . import source_label      # app/__init__.py imports this module
    problem = db.get(conn, "problem", pid) if pid else None
    if problem is None:
        return None
    return {"id": pid, "label": source_label(problem), "url": url_for("main.solve", pid=pid)}


def page_json(conn, page):
    out = {"id": page["id"], "title": page["title"], "body": page["body"],
           "sketch": unpack_sketch(page["sketch"]), "updated_at": page["updated_at"],
           "images": _images(conn, page["id"])}
    if page["problem_id"] == RUNNING:
        out["from"] = source_of(conn, page.get("from_problem_id"))
    return out


def pages_for(conn, user_id, pid):
    rows = db.query(conn, "note_page", "WHERE user_id = ? AND problem_id = ? ORDER BY position, id",
                    (user_id, pid))
    return [page_json(conn, p) for p in rows]


def running_index(conn, user_id):
    """The running notes as stubs (id, title, updated_at), fetched lazily via GET /api/pages/<id>."""
    rows = conn.execute("SELECT id, title, updated_at FROM note_page WHERE user_id = ? AND problem_id = ? "
                        "ORDER BY position, id", (user_id, RUNNING)).fetchall()
    return [{"id": r["id"], "title": r["title"], "updated_at": r["updated_at"], "stub": True} for r in rows]


def notebook_state(conn, pid):
    """What static/js/notebook.js needs: on Solve, the problem's pages and the running notes;
    on the Notebook screen (pid None), the running notes only."""
    s = settings.current()
    prefs = {"open": s["notebook_open"], "mode": s["notebook_mode"], "runningMode": s["running_mode"]}
    if not current_user.is_authenticated:
        return {"loggedIn": False, "prefs": prefs}
    state = {
        "loggedIn": True,
        "prefs": prefs,
        "pid": pid,
        "running": {"pages": running_index(conn, current_user.id),
                    "createUrl": url_for("notes.create_running"), "limit": MAX_RUNNING_NOTES},
        "pageBase": url_for("notes.page_api", page_id=0)[:-1],
        "imageBase": url_for("notes.delete_image", image_id="x")[:-1],
        "limits": {"pages": MAX_PAGES_PER_PROBLEM, "imageBytes": MAX_IMAGE_BYTES,
                   "sketchWidth": SKETCH_WIDTH, "sketchMinH": SKETCH_MIN_H, "sketchMaxH": SKETCH_MAX_H},
    }
    if pid is not None:
        state["pages"] = pages_for(conn, current_user.id, pid)
        state["createUrl"] = url_for("notes.create_page", pid=pid)
    return state


def _own_page(page_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM note_page WHERE id = ? AND user_id = ?",
                       (page_id, current_user.id)).fetchone()
    if row is None:
        abort(404)
    return conn, db.decode("note_page", row)


def _delete_image_files(conn, where, params):
    for r in conn.execute(f"SELECT id, user_id, ext FROM note_image WHERE {where}", params).fetchall():
        _image_path(r["user_id"], r["id"], r["ext"]).unlink(missing_ok=True)


# ---------------------------------------------------------------- JSON API (used by notebook.js)

@bp.get("/api/running")
@api_login_required
def list_running():
    return jsonify(pages=pages_for(get_db(), current_user.id, RUNNING))


@bp.get("/api/<pid>")
@api_login_required
def list_pages(pid):
    return jsonify(pages=pages_for(get_db(), current_user.id, pid))


def _new_page(conn, pid, limit, too_many, default_title, extra=None):
    count, last = conn.execute("SELECT COUNT(*), MAX(position) FROM note_page WHERE user_id = ? AND problem_id = ?",
                               (current_user.id, pid)).fetchone()
    if count >= limit:
        return jsonify(error=too_many), 409
    body = request.get_json(silent=True) or {}
    try:
        title = clean_title(body.get("title", "")) or default_title.format(n=count + 1)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    page_id = db.insert(conn, "note_page", {
        "user_id": current_user.id, "problem_id": pid, "position": (last or 0) + 1, "title": title,
        "body": "", "sketch": {"h": 600, "strokes": []}, **(extra or {}),
    })
    conn.commit()
    return jsonify(page=page_json(conn, db.get(conn, "note_page", page_id))), 201


@bp.post("/api/<pid>/pages")
@api_login_required
def create_page(pid):
    conn = get_db()
    if queries.get_published_problem(conn, pid) is None:
        return jsonify(error="That problem isn't available."), 404
    return _new_page(conn, pid, MAX_PAGES_PER_PROBLEM,
                     f"A problem can have at most {MAX_PAGES_PER_PROBLEM} pages.", "Page {n}")


@bp.post("/api/running/pages")
@api_login_required
def create_running():
    """A running note; {"from": problem id} records the problem it was started on."""
    conn = get_db()
    body = request.get_json(silent=True) or {}
    src = body.get("from") if isinstance(body.get("from"), str) else None
    if src and queries.get_published_problem(conn, src) is None:
        src = None
    return _new_page(conn, RUNNING, MAX_RUNNING_NOTES,
                     f"You can keep at most {MAX_RUNNING_NOTES} running notes.", "Note {n}",
                     {"from_problem_id": src})


@bp.route("/api/pages/<int:page_id>", methods=["GET", "PATCH", "DELETE"])
@api_login_required
def page_api(page_id):
    conn, page = _own_page(page_id)
    if request.method == "GET":
        return jsonify(page=page_json(conn, page))
    if request.method == "DELETE":
        _delete_image_files(conn, "page_id = ?", (page_id,))
        conn.execute("DELETE FROM note_image WHERE page_id = ?", (page_id,))
        conn.execute("DELETE FROM note_page WHERE id = ?", (page_id,))
        conn.commit()
        return jsonify(deleted=True)

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error="Send the changes as a JSON object."), 400
    changes = {}
    try:
        if "title" in body:
            changes["title"] = clean_title(body["title"]) or page["title"]
        if "body" in body:
            changes["body"] = clean_body(body["body"])
        if "sketch" in body:
            changes["sketch"] = pack_sketch(clean_sketch(body["sketch"]))
    except ValueError as e:
        return jsonify(error=str(e)), 400
    if changes:
        changes["updated_at"] = _now()
        db.update(conn, "note_page", page_id, changes)
        conn.commit()
    return jsonify(saved=True, updated_at=changes.get("updated_at", page["updated_at"]))


@bp.post("/api/pages/<int:page_id>/images")
@api_login_required
def upload_image(page_id):
    conn, _page = _own_page(page_id)
    upload = request.files.get("image")
    if upload is None:
        return jsonify(error="No image in the upload."), 400
    data = upload.read(MAX_IMAGE_BYTES + 1)
    if len(data) > MAX_IMAGE_BYTES:
        return jsonify(error="That image is too large, even after resizing."), 413
    ext = sniff_image(data)
    if ext is None:
        return jsonify(error="Only PNG, JPEG and WebP images can be added."), 400
    if conn.execute("SELECT COUNT(*) FROM note_image WHERE page_id = ?", (page_id,)).fetchone()[0] >= MAX_IMAGES_PER_PAGE:
        return jsonify(error=f"A page can hold at most {MAX_IMAGES_PER_PAGE} images."), 409
    used = conn.execute("SELECT COALESCE(SUM(bytes), 0) FROM note_image WHERE user_id = ?",
                        (current_user.id,)).fetchone()[0]
    if used + len(data) > USER_IMAGE_QUOTA:
        return jsonify(error="Your notebook's image space is full; delete some images first."), 413

    image_id = secrets.token_hex(16)
    path = _image_path(current_user.id, image_id, ext)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    db.insert(conn, "note_image", {"id": image_id, "page_id": page_id, "user_id": current_user.id,
                                   "ext": ext, "bytes": len(data)})
    db.update(conn, "note_page", page_id, {"updated_at": _now()})
    conn.commit()
    return jsonify(image={"id": image_id, "bytes": len(data),
                          "url": url_for("notes.image", image_id=image_id)}), 201


@bp.delete("/api/images/<image_id>")
@api_login_required
def delete_image(image_id):
    conn = get_db()
    row = conn.execute("SELECT page_id FROM note_image WHERE id = ? AND user_id = ?",
                       (image_id, current_user.id)).fetchone()
    if row is None:
        abort(404)
    _delete_image_files(conn, "id = ?", (image_id,))
    conn.execute("DELETE FROM note_image WHERE id = ?", (image_id,))
    db.update(conn, "note_page", row["page_id"], {"updated_at": _now()})
    conn.commit()
    return jsonify(deleted=True)


@bp.get("/images/<image_id>")
@login_required
def image(image_id):
    if not IMAGE_ID_RE.match(image_id):
        abort(404)
    row = get_db().execute("SELECT user_id, ext FROM note_image WHERE id = ? AND user_id = ?",
                           (image_id, current_user.id)).fetchone()
    path = _image_path(row["user_id"], image_id, row["ext"]) if row else None
    if path is None or not path.is_file():
        abort(404)
    # Read into memory (images are small and never change) so no open file handle
    # stops a delete on Windows; the random id doubles as the ETag.
    resp = send_file(io.BytesIO(path.read_bytes()), mimetype=IMAGE_TYPES[row["ext"]],
                     etag=image_id, max_age=30 * 86400, conditional=True)
    resp.cache_control.public = False       # never let a shared cache keep someone's notes
    resp.cache_control.private = True
    return resp


# ---------------------------------------------------------------- Notebook screen and print view

RECENT_SHOWN = 20                   # recently attempted problems listed before "Show all"
MAX_PRINT = 300                     # problems in one print / download
FILTER_KEYS = ("exam", "year", "topic", "paper")
SOURCES = {"notes": "Problems with notes", "attempted": "Problems I've attempted", "both": "Notes or attempted",
           "running": "My running notes"}
SHOW = {"everything": "Questions and my notes", "questions": "Questions only", "notes": "My notes only"}


def current_filters():
    """{key: [values]}; several values for one key (Ctrl-click) match any of them."""
    return {k: list(dict.fromkeys(v for v in request.args.getlist(k) if v)) for k in FILTER_KEYS}


def matches(problem, f):
    src = problem.get("source") or {}
    return ((not f["exam"] or src.get("exam") in f["exam"])
            and (not f["year"] or str(src.get("year")) in f["year"])
            and (not f["paper"] or problem["paper_id"] in f["paper"])
            and (not f["topic"] or any(queries.matches_topic(problem, t) for t in f["topic"])))


def filter_options(conn, subject=None):
    fv = queries.filter_values(conn, subject=subject)
    fv["papers"] = [p for p in db.query(conn, "paper", "WHERE active = 1 ORDER BY exam, year, title")
                    if subject is None or p["subject_id"] == subject]
    return fv


def _utc_seconds(text):
    return calendar.timegm(time.strptime(text, "%Y-%m-%d %H:%M:%S"))


_history_cache = {}
_history_lock = threading.Lock()
HISTORY_CACHE_USERS = 256


def _history_version(conn, user_id):
    a = conn.execute("SELECT COUNT(*), MAX(id) FROM attempt WHERE user_id = ?", (user_id,)).fetchone()
    m = conn.execute("SELECT COUNT(*), MAX(submitted_at) FROM mock WHERE user_id = ? AND result IS NOT NULL",
                     (user_id,)).fetchone()
    return tuple(a) + tuple(m)


def attempt_history(conn, user_id):
    """Cached _attempt_history: rebuilt only when the student has answered something since."""
    file = next((r["file"] for r in conn.execute("PRAGMA database_list") if r["name"] == "main"), "")
    key, version = (file, user_id), _history_version(conn, user_id)
    hit = _history_cache.get(key)
    if hit is not None and hit[0] == version:
        return dict(hit[1])
    history = _attempt_history(conn, user_id)
    with _history_lock:
        if len(_history_cache) >= HISTORY_CACHE_USERS:
            _history_cache.pop(next(iter(_history_cache)))
        _history_cache[key] = (version, history)
    return dict(history)


def _attempt_history(conn, user_id):
    """{problem_id: {at, response, correct, where, tries, solved}} from practice checks and
    submitted mocks. at/response/correct/where describe the latest answer; at is unix time."""
    out = {}
    seq = iter(range(1, 10**9))     # breaks ties between answers in the same second

    def add(pid, at, response, correct, where):
        h = out.setdefault(pid, {"at": 0, "tries": 0, "solved": False})
        h["tries"] += 1
        h["solved"] = h["solved"] or correct
        if at >= h["at"]:
            h.update(at=at, seq=next(seq), response=response, correct=correct, where=where)

    for r in conn.execute("SELECT problem_id, response, correct, created_at FROM attempt "
                          "WHERE user_id = ? ORDER BY id", (user_id,)):
        add(r["problem_id"], _utc_seconds(r["created_at"]), json.loads(r["response"]), bool(r["correct"]), "Practice")
    for m in db.query(conn, "mock", "WHERE user_id = ? AND result IS NOT NULL ORDER BY submitted_at", (user_id,)):
        for q in m["result"]["questions"]:
            if q["outcome"] != "blank":
                add(q["problem_id"], m["submitted_at"] or m["started_at"], q["response"],
                    q["outcome"] == "correct", "Mock")
    return out


def _pages_by_problem(conn, user_id):
    out = {}
    for p in db.query(conn, "note_page", "WHERE user_id = ? ORDER BY position, id", (user_id,)):
        out.setdefault(p["problem_id"], []).append(p)
    return out


def _page_summaries(conn, user_id):
    """{problem_id: [page summaries]} without loading or decoding full stroke JSON."""
    out = {}
    for r in conn.execute(
            "SELECT problem_id, body, updated_at, "
            "COALESCE(json_array_length(sketch, '$.strokes'), 0) > 0 AS inked "
            "FROM note_page WHERE user_id = ? ORDER BY position, id", (user_id,)):
        out.setdefault(r["problem_id"], []).append(
            {"body": r["body"] or "", "updated_at": r["updated_at"], "sketch": {"strokes": [1]} if r["inked"] else {}})
    return out


def _problems(conn, ids, subject=None):
    """{id: problem} for those ids that exist, a query per few hundred instead of one per problem;
    only those in subject's papers when given."""
    ids = list(dict.fromkeys(ids))
    found = {}
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        for p in db.query(conn, "problem", f"WHERE id IN ({','.join('?' * len(chunk))})", chunk):
            found[p["id"]] = p
    out = {pid: found[pid] for pid in ids if pid in found}
    if subject is not None:
        filed = subjects.subject_of_paper(conn)
        out = {pid: p for pid, p in out.items() if filed.get(p["paper_id"]) == subject}
    return out


@bp.get("")
@login_required
def index():
    conn = get_db()
    uid = current_user.id
    f = current_filters()
    pages_by = _page_summaries(conn, uid)
    history = attempt_history(conn, uid)
    subject = subjects.current_id()
    problems = _problems(conn, set(pages_by) | set(history), subject)
    images = {r["problem_id"]: (r["n"], r["bytes"]) for r in conn.execute(
        "SELECT p.problem_id, COUNT(*) AS n, SUM(i.bytes) AS bytes FROM note_image i "
        "JOIN note_page p ON p.id = i.page_id WHERE i.user_id = ? GROUP BY p.problem_id", (uid,))}
    papers = {p["id"]: p for p in db.query(conn, "paper")}

    groups = {}
    for pid in sorted((pid for pid in pages_by if pid in problems), key=lambda pid: queries.sort_key(problems[pid])):
        problem, pages = problems[pid], pages_by[pid]
        if not matches(problem, f):
            continue
        snippet = next((pg["body"].strip() for pg in pages if pg["body"].strip()), "")
        groups.setdefault(problem["paper_id"], []).append({
            "problem": problem, "pages": len(pages),
            "sketched": any((pg["sketch"] or {}).get("strokes") for pg in pages),
            "images": images.get(pid, (0, 0))[0],
            "updated_at": max(pg["updated_at"] for pg in pages),
            "snippet": snippet[:200] + ("…" if len(snippet) > 200 else ""),
        })

    recent = sorted(({"problem": problems[pid], "h": h, "pages": len(pages_by.get(pid, []))}
                     for pid, h in history.items() if pid in problems and matches(problems[pid], f)),
                    key=lambda r: (-r["h"]["at"], -r["h"]["seq"]))
    show_all = request.args.get("recent") == "all"

    text_bytes = conn.execute("SELECT COALESCE(SUM(LENGTH(CAST(body AS BLOB)) + LENGTH(CAST(sketch AS BLOB))), 0) "
                              "FROM note_page WHERE user_id = ?", (uid,)).fetchone()[0]
    return render_template(
        "notebook.html", papers=papers, f=f, fv=filter_options(conn, subject),
        qs=urlencode({k: v for k, v in f.items() if v}, doseq=True), filtered=any(f.values()),
        groups=sorted(groups.items(), key=lambda kv: (papers.get(kv[0]) or {}).get("title") or kv[0] or ""),
        recent=recent if show_all else recent[:RECENT_SHOWN], recent_total=len(recent), show_all=show_all,
        has_anything=bool(set(pages_by) - {RUNNING} or history), notebook=notebook_state(conn, None),
        usage={"text": text_bytes, "images": sum(b for _n, b in images.values()), "quota": USER_IMAGE_QUOTA})


@bp.get("/print")
@login_required
def print_view():
    """Print (or save as PDF) a chosen set of problems, or every problem matching the filters."""
    conn = get_db()
    uid = current_user.id
    f = current_filters()
    source = request.args.get("source") if request.args.get("source") in SOURCES else "notes"
    show = request.args.get("show") if request.args.get("show") in SHOW else "everything"
    ids = list(dict.fromkeys(request.args.getlist("id")))[:MAX_PRINT]
    if request.args.get("problem"):         # the Print link on a problem's notebook
        ids = [request.args["problem"]]

    pages_by = _pages_by_problem(conn, uid)
    history = attempt_history(conn, uid)
    if ids:
        # Only problems this student has used, or that anyone can open: never a held-back question.
        mine = set(pages_by) | set(history)
        problems = [p for pid, p in _problems(conn, ids).items()
                    if pid in mine or queries.get_published_problem(conn, pid)]
    elif source == "running":
        problems = []
    else:
        pool = {"notes": set(pages_by), "attempted": set(history)}.get(source, set(pages_by) | set(history))
        problems = [p for p in _problems(conn, pool, subjects.current_id()).values() if matches(p, f)]
    if show == "notes":
        problems = [p for p in problems if p["id"] in pages_by]
    problems.sort(key=queries.sort_key)
    problems = problems[:MAX_PRINT]

    items = [(p, [dict(pg, svg=sketch_svg(pg["sketch"]), images=_images(conn, pg["id"]))
                  for pg in pages_by.get(p["id"], [])] if show != "questions" else [])
             for p in problems]
    note_ids = [int(i) for i in request.args.getlist("note") if i.isdigit()]   # the Print link on a running note
    running = ([dict(pg, svg=sketch_svg(pg["sketch"]), images=_images(conn, pg["id"]),
                     src=source_of(conn, pg.get("from_problem_id")))
                for pg in pages_by.get(RUNNING, []) if not note_ids or pg["id"] in note_ids]
               if source == "running" and not ids else [])
    names = queries.topic_names(conn)
    paper_titles = [(db.get(conn, "paper", pid) or {}).get("title") or pid for pid in f["paper"]]
    if ids:
        heading = "Selected problems"
    elif source == "running":
        heading = (running[0]["title"] or "Untitled") if note_ids and len(running) == 1 else "Running notes"
    else:
        parts = [", ".join(paper_titles) or " ".join(x for x in (", ".join(f["exam"]), ", ".join(f["year"])) if x),
                 ", ".join(names.get(t, t) for t in f["topic"])]
        heading = " · ".join(x for x in parts if x) or "My notebook"
    return render_template(
        "notebook_print.html", items=items, running=running, heading=heading, names=names,
        chosen={pid: h["response"] for pid, h in history.items()},
        f=f, fv=filter_options(conn, subjects.current_id()), source=source, show=show, ids=ids,
        sources=SOURCES, shows=SHOW, autoprint=request.args.get("autoprint") == "1", note_ids=note_ids,
        clear_ids_url=url_for("notes.print_view", source=source, show=show))


OVERLEAF_URL = "https://www.overleaf.com/docs"      # Overleaf's "open a snippet as a project" endpoint


def _running_document():
    """The running notes (all of them, or the ?id= ones) -> (LaTeX source, file name without .tex)."""
    conn = get_db()
    uid = current_user.id
    pages = _pages_by_problem(conn, uid).get(RUNNING, [])
    ids = {int(i) for i in request.args.getlist("id") if i.isdigit()}
    if ids:
        pages = [pg for pg in pages if pg["id"] in ids]
    images = dict(conn.execute("SELECT page_id, COUNT(*) FROM note_image WHERE user_id = ? GROUP BY page_id",
                               (uid,)).fetchall())
    notes = [{"title": pg["title"], "body": pg["body"], "sketch": pg["sketch"], "images": images.get(pg["id"], 0),
              "source": (source_of(conn, pg.get("from_problem_id")) or {}).get("label")} for pg in pages]
    title = pages[0]["title"] if len(ids) == 1 and pages else "Running notes"
    name = re.sub(r"[^A-Za-z0-9]+", "-", title).strip("-").lower() or "note"
    return latex_export.document(notes, title=title, author=current_user.name or ""), name


@bp.get("/running.tex")
@login_required
def running_tex():
    tex, name = _running_document()
    return Response(tex, content_type="application/x-tex; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{name}.tex"'})


@bp.get("/running/overleaf")
@login_required
def running_overleaf():
    """A page that posts the same document to Overleaf, which opens it as a new project. The student
    starts this with the Overleaf link; nothing is sent until then."""
    tex, name = _running_document()
    return render_template("overleaf.html", tex=tex, name=name + ".tex", action=OVERLEAF_URL)
