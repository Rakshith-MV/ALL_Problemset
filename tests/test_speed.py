"""Speed-ups: compact sketch storage, the attempt-history cache, gzip, and the lazy running notes.
Run: .venv/Scripts/python -m pytest -q tests/test_speed.py
"""

import gzip
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from app import create_app, db, notes  # noqa: E402


@pytest.fixture()
def app(tmp_path):
    return create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": str(tmp_path / "t.db"),
                       "PAPERS_DIR": str(tmp_path / "none"), "SYNC_INTERVAL": 0,
                       "NOTES_DIR": str(tmp_path / "notes"), "PRERENDER_MATH": False})


def test_simplify_keeps_the_shape_and_drops_redundant_points():
    line = [float(v) for i in range(50) for v in (i * 2, 100 + 0.01 * (i % 2))]    # a straight, slightly noisy line
    assert notes.simplify(line) == [0.0, 100.0, 98.0, 100.01]
    corner = [0, 0, 10, 0, 20, 0, 20, 10, 20, 20]
    assert notes.simplify(corner) == [0, 0, 20, 0, 20, 20]                     # the corner stays
    assert notes.simplify([5, 5]) == [5, 5] and notes.simplify([1, 2, 3, 4]) == [1, 2, 3, 4]


def test_pack_round_trips_to_a_tenth():
    sketch = {"h": 600, "strokes": [{"c": "blue", "w": 3, "p": [10.1, 20.2, 15.7, 40.3, 90.9, 10.4]},
                                    {"c": "ink", "w": 2, "p": [5, 5]}]}
    packed = notes.pack_sketch(sketch)
    assert all("d" in s and "p" not in s for s in packed["strokes"])
    assert packed["strokes"][0]["d"][:2] == [101, 202]                         # first point, then steps
    assert notes.unpack_sketch(packed) == sketch
    assert notes.unpack_sketch(sketch) == sketch                               # old rows still read


def test_svg_path_is_relative_and_ends_where_the_stroke_ends():
    d = notes._stroke_path([0, 0, 10, 0, 20, 10, 30, 30])
    assert d.startswith("M0 0q") and "Q" not in d
    # Walk the relative steps: the pen must finish on the last point.
    import re
    x = y = 0.0
    for cmd, args in re.findall(r"([qlM])([^qlM]*)", d):
        nums = [float(v) for v in args.split()]
        if cmd == "M":
            x, y = nums
        else:
            x, y = x + nums[-2], y + nums[-1]
    assert (x, y) == (30, 30)


def test_saved_sketches_are_stored_compact_and_served_absolute(app):
    from test_app import google_signup
    c = app.test_client()
    assert google_signup(c, app, "sketch@test.com").status_code == 302
    page = c.post("/notes/api/running/pages", json={}).get_json()["page"]
    points = [float(v) for i in range(1, 40) for v in (10 + i, 10)] + [10, 10]      # along a line and back
    sketch = {"h": 600, "strokes": [{"c": "ink", "w": 3, "p": points}]}
    assert c.patch(f"/notes/api/pages/{page['id']}", json={"sketch": sketch}).status_code == 200
    with app.app_context():
        stored = json.loads(db.get_db().execute("SELECT sketch FROM note_page WHERE id = ?",
                                                (page["id"],)).fetchone()[0])
    assert "d" in stored["strokes"][0] and len(stored["strokes"][0]["d"]) < len(sketch["strokes"][0]["p"])
    served = c.get(f"/notes/api/pages/{page['id']}").get_json()["page"]["sketch"]["strokes"][0]["p"]
    assert served[:2] == [11.0, 10.0] and served[-2:] == [10.0, 10.0]


def test_attempt_history_cache_refreshes_after_a_new_answer(app):
    with app.app_context():
        conn = db.get_db()
        conn.execute("INSERT INTO user (email) VALUES ('h@test.com')")
        uid = conn.execute("SELECT id FROM user").fetchone()[0]
        conn.commit()
        assert notes.attempt_history(conn, uid) == {}
        conn.execute("INSERT INTO attempt (client_id, user_id, problem_id, response, correct) "
                     "VALUES ('c', ?, 'q1', '[0]', 1)", (uid,))
        conn.commit()
        history = notes.attempt_history(conn, uid)
        assert history["q1"]["correct"] is True
        history.pop("q1")                                   # callers can't spoil the cached copy
        assert "q1" in notes.attempt_history(conn, uid)


def test_pages_and_static_files_are_gzipped(app):
    c = app.test_client()
    page = c.get("/how-it-works", headers={"Accept-Encoding": "gzip"})
    assert page.headers["Content-Encoding"] == "gzip" and "Accept-Encoding" in page.headers["Vary"]
    assert b"How this site works" in gzip.decompress(page.data)
    css = c.get("/static/styles.css", headers={"Accept-Encoding": "gzip"})
    assert gzip.decompress(css.data) == (ROOT / "app" / "static" / "styles.css").read_bytes()
    etag = css.headers["ETag"]
    css.close()
    assert c.get("/static/styles.css", headers={"Accept-Encoding": "gzip", "If-None-Match": etag}).status_code == 304
    plain = c.get("/how-it-works")
    assert "Content-Encoding" not in plain.headers                  # only when the browser asks for it


def test_running_notes_load_only_when_opened(app):
    from test_app import google_signup
    c = app.test_client()
    assert google_signup(c, app, "lazy@test.com").status_code == 302
    page = c.get("/notes").get_data(as_text=True)
    assert 'id="running-dropdown"' in page
    assert '<script src="/static/js/notebook.js' not in page            # loaded by the dropdown, not the page
    assert "js/notebook.js" in page
