"""Live difficulty ratings (app/rating.py): the model, the rigid threshold, first-answer-only counting,
and the shown difficulty replacing the paper file's rating. Run: .venv/Scripts/python -m pytest -q tests/test_rating.py
"""

import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import rating  # noqa: E402
from app.db import APP_SCHEMA  # noqa: E402


@pytest.fixture()
def conn():
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.executescript(APP_SCHEMA)
    return c


def problem(pid="q1", difficulty=2, qtype="NAT", options=None):
    return {"id": pid, "difficulty": difficulty, "type": qtype, "options": options or [], "paper_id": "p"}


def set_strength(conn, user_id, theta, answers=50):
    conn.execute("INSERT OR REPLACE INTO user_rating (user_id, theta, answers) VALUES (?, ?, ?)",
                 (user_id, theta, answers))


def test_guess_floor():
    assert rating.guess_floor(problem(qtype="MCQ", options=list("abcd"))) == 0.25
    assert rating.guess_floor(problem(qtype="TF")) == 0.5
    assert rating.guess_floor(problem(qtype="NAT")) == 0.0
    assert rating.guess_floor(problem(qtype="MSQ", options=list("abcd"))) == 0.0


def test_surprise_moves_difficulty_more_than_the_expected_result():
    b = 0.0
    _, strong_right = rating.update(2.0, b, True, 0.0, 0.3, 0.3, 1.0, 1.0)
    _, weak_right = rating.update(-2.0, b, True, 0.0, 0.3, 0.3, 1.0, 1.0)
    _, strong_wrong = rating.update(2.0, b, False, 0.0, 0.3, 0.3, 1.0, 1.0)
    assert weak_right < strong_right < b            # both make it easier; the weak student's much more
    assert b - weak_right > 5 * (b - strong_right)
    assert strong_wrong > b + 0.2                   # a strong student failing makes it clearly harder


def test_lucky_guess_on_mcq_counts_for_less():
    _, nat = rating.update(-2.0, 0.0, True, 0.0, 0.3, 0.3, 1.0, 1.0)
    _, mcq = rating.update(-2.0, 0.0, True, 0.25, 0.3, 0.3, 1.0, 1.0)
    assert nat < mcq < 0.0


def test_new_students_move_questions_less(conn):
    q = problem()
    set_strength(conn, 1, 0.0, answers=0)
    set_strength(conn, 2, 0.0, answers=100)
    rating.record(conn, 1, problem("a"), True)
    rating.record(conn, 2, problem("b"), True)
    a, b = rating.question_info(conn, "a")["b"], rating.question_info(conn, "b")["b"]
    assert q["difficulty"] == 2 and b < a < 0


def test_only_the_first_answer_counts(conn):
    q = problem()
    assert rating.record(conn, 1, q, False)
    assert not rating.record(conn, 1, q, True)     # trying again later is ignored
    assert rating.question_info(conn, "q1")["answers"] == 1


def test_shown_level_is_rigid_until_enough_answers(conn):
    q = problem(difficulty=3)
    for uid in range(1, rating.MIN_ANSWERS):        # strong students all get a "hard" question right
        set_strength(conn, uid, 1.5)
        rating.record(conn, uid, q, True)
    info = rating.question_info(conn, "q1")
    assert info["answers"] == rating.MIN_ANSWERS - 1
    assert info["b"] < rating.CUT_HIGH              # measured well below hard...
    assert info["level"] is None                    # ...but still shown as the paper's rating
    assert rating.apply(conn, [dict(q)])[0]["difficulty"] == 3

    set_strength(conn, 999, 1.5)
    rating.record(conn, 999, q, True)               # the MIN_ANSWERS-th answer
    shown = rating.apply(conn, [dict(q)])[0]
    assert shown["difficulty"] < 3 and shown["seed_difficulty"] == 3


def test_hysteresis_keeps_a_level_near_the_cut():
    near = rating.CUT_HIGH + rating.HYSTERESIS / 2
    assert rating.level_for(near, 2) == 2           # just over the cut: stays medium
    assert rating.level_for(near, 3) == 3           # and a hard question stays hard
    assert rating.level_for(rating.CUT_HIGH + 2 * rating.HYSTERESIS, 2) == 3
    assert rating.level_for(rating.CUT_LOW - 2 * rating.HYSTERESIS, 2) == 1
    assert rating.level_for(0.0, None) == 2


def test_hint_and_rushed_answers_count_half():
    assert rating.answer_weight(True, 60, False, 100) == 1.0
    assert rating.answer_weight(True, 60, True, 100) == 0.5
    assert rating.answer_weight(False, 10, False, 100) == 0.5      # wrong in a tenth of the budget
    assert rating.answer_weight(True, 10, False, 100) == 1.0       # a quick right answer is fine


def test_students_get_stronger_by_beating_hard_questions(conn):
    for i in range(10):
        rating.record(conn, 1, problem(f"h{i}", difficulty=3), True)
        rating.record(conn, 2, problem(f"e{i}", difficulty=1), False)
    assert rating.strength(conn, 1)[0] > 0 > rating.strength(conn, 2)[0]


def test_how_it_works_page(tmp_path):
    from app import create_app
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": str(tmp_path / "t.db"),
                      "PAPERS_DIR": str(tmp_path / "none"), "SYNC_INTERVAL": 0,
                      "NOTES_DIR": str(tmp_path / "notes"), "PRERENDER_MATH": False})
    c = app.test_client()
    page = c.get("/how-it-works").get_data(as_text=True)
    assert "How this site works" in page and f"{rating.MIN_ANSWERS} students" in page
    assert 'href="/how-it-works"' in c.get("/").get_data(as_text=True)


def test_solving_on_the_site_feeds_the_rating(tmp_path):
    import shutil
    from app import create_app, db
    papers = tmp_path / "papers"
    papers.mkdir()
    shutil.copy(ROOT / "data" / "papers" / "tifr-gs-2025-math.md", papers)
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": str(tmp_path / "t.db"),
                      "PAPERS_DIR": str(papers), "SYNC_INTERVAL": 0,
                      "NOTES_DIR": str(tmp_path / "notes"), "PRERENDER_MATH": False})
    c = app.test_client()
    c.get("/")
    sys.path.insert(0, str(ROOT / "tests"))
    from test_app import google_signup
    assert google_signup(c, app, "r@test.com").status_code == 302
    with app.app_context():
        conn = db.get_db()
        uid = conn.execute("SELECT id FROM user").fetchone()
        p = db.get(conn, "problem", "tifr-gs-2025-math-a1")
    assert uid, "signup failed"
    c.post("/problem/tifr-gs-2025-math-a1", data={"choice": p["answer"][0]})
    c.post("/problem/tifr-gs-2025-math-a1", data={"choice": p["answer"][0]})
    with app.app_context():
        conn = db.get_db()
        assert conn.execute("SELECT answers FROM problem_rating").fetchone()["answers"] == 1
        assert conn.execute("SELECT answers FROM user_rating").fetchone()["answers"] == 1
