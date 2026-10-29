"""Short-answer (SA) questions: matching typed answers, the paper format, Solve, mocks, Review,
the database upgrade, and the NBHM 2023 paper that uses them.
Run: .venv/Scripts/python -m pytest -q tests
"""

import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ingest"))

from app import db, scoring, shortanswer  # noqa: E402
from parse_latex_md import parse_paper_md  # noqa: E402
from test_app import admin, app, client, conn_for, edit_form, html, start_mock  # noqa: E402,F401

NBHM = "nbhm-comb-2023"


# ---------------------------------------------------------------- the matcher

@pytest.mark.parametrize("typed, key, ok", [
    ("4^2023", r"$4^{2023}$", True),
    ("2^4046", r"$4^{2023}$", True),
    ("4^2024", r"$4^{2023}$", False),
    ("0.5", "1/2", True),
    ("2/4", "1/2", True),
    ("1/3", "1/2", False),
    (r"\frac{1}{2}", "1/2", True),
    ("k=1/2", "1/2", True),
    ("35/36", "35/36", True),
    ("0.97", "35/36", False),
    ("625, 376", "376, 625", True),
    ("376 and 625", "376, 625", True),
    ("{376, 625}", "376, 625", True),
    ("376", "376, 625", False),
    ("376, 625, 1", "376, 625", False),
    ("pi/2, -pi/2", r"$\pm\pi/2$", True),
    ("±π/2", r"$\pm\pi/2$", True),
    ("pi/2", r"$\pm\pi/2$", False),
    ("4/π", r"$4/\pi$", True),
    ("4/pi", r"$4/\pi$", True),
    ("1.27", r"$4/\pi$", False),
    ("ln(4/3)", r"$\ln 4-\ln 3$", True),
    ("2 ln 2 - ln 3", r"$\ln 4-\ln 3$", True),
    ("ln 4 - ln 2", r"$\ln 4-\ln 3$", False),
    ("2sqrt2", r"$2\sqrt{2}$", True),
    ("sqrt(8)", r"$2\sqrt{2}$", True),
    ("[-2, 1]", "$[-2,1]$", True),
    ("[-2,1)", "$[-2,1]$", False),
    ("[1,-2]", "$[-2,1]$", False),
    ("N^2 - R^2", r"$n^2-r^2$", True),
    ("n^{2}-r^{2}", r"$n^2-r^2$", True),
    ("r^2-n^2", r"$n^2-r^2$", False),
    ("", "1", False),
    ("   ", "1", False),
    ("2^(10^9)", "1", False),                 # far too large to build: no hang, no match
    ("1/0", "1", False),
])
def test_matcher(typed, key, ok):
    assert shortanswer.matches(typed, key) is ok


def test_grade_checks_every_accepted_form_and_ignores_blank():
    p = {"type": "SA", "answer": ["$n=2k$ for every integer $k\\ge1$", "even", "n is even"]}
    assert scoring.grade(p, ["N is even"]) is True
    assert scoring.grade(p, ["odd"]) is False
    assert scoring.grade(p, [""]) is None and scoring.grade(p, None) is None
    assert scoring.grade(p, ["x" * 500]) is None          # too long to be an answer
    assert scoring.grade(p, [3]) is None                  # not text


# ---------------------------------------------------------------- the paper format

SA_PAPER = """---
id: sa-test-2030
exam: SA Exam
year: 2030
default_status: published
sections:
  A: {name: Part A, type: SA}
---

## Part A

### 1
answer: $\\pm 1$
accept: 1
accept: -1
topics: algebra/groups

Which numbers square to $1$?

### 2
answer: 7
topics: algebra/groups

What is $3+4$?
"""


def test_sa_paper_parses():
    paper, problems = parse_paper_md(SA_PAPER)
    first, second = problems
    assert first["type"] == "SA" and first["options"] == [] and first["tolerance"] is None
    assert first["answer"] == ["$\\pm 1$", "1", "-1"] and second["answer"] == ["7"]


@pytest.mark.parametrize("old, new, message", [
    ("accept: 1\naccept: -1\n", "accept: 1\naccept:\n", "must not be empty"),
    ("answer: 7\n", "answer: 7\ntolerance: 0.5\n", "no tolerance"),
    ("\nWhat is $3+4$?\n", "\nWhat is $3+4$?\n\n- (a) 7\n- (b) 8\n", "must not have options"),
    ("A: {name: Part A, type: SA}", "A: {name: Part A, type: TF}", "only for SA"),
])
def test_sa_paper_mistakes_are_reported(old, new, message):
    with pytest.raises(Exception, match=message):
        parse_paper_md(SA_PAPER.replace(old, new))


# ---------------------------------------------------------------- Solve, mocks, Review

def test_solve_short_answer(client):
    url = f"/problem/{NBHM}-a6"
    page = html(client.get(url))
    assert 'type="text"' in page and 'name="value"' in page and "Short answer" in page
    assert "Choose an answer before checking." in html(client.post(url, data={"value": "  "}))

    wrong = html(client.post(url, data={"value": "2"}))
    assert "<h2>Not quite</h2>" in wrong and 'value="2"' in wrong and "Try again" in wrong
    assert "Correct:" not in wrong and 'class="nat-answer"' not in wrong          # no key after a wrong answer
    right = html(client.post(url, data={"value": "0.5"}))
    assert "<h2>Correct</h2>" in right and "Try again" not in right
    solved = html(client.get(url))                      # revisiting shows the typed answer in green
    assert 'class="right"' in solved and 'value="0.5"' in solved and "data-answer-form" not in solved


def test_short_answer_key_renders_as_maths(client):
    page = html(client.post(f"/problem/{NBHM}-a1", data={"value": "4^2023"}))
    assert '<span class="math" data-display="0">4^{2023}</span>' in page


def test_mock_scores_short_answers(client, app):
    mid = start_mock(client, paper_id=NBHM)
    mock = db.get(conn_for(app), "mock", mid)
    assert [len(s["problem_ids"]) for s in mock["sections"]] == [20, 10, 10, 10]
    page = html(client.get(f"/mock/{mid}"))
    assert page.count('type="text"') == 30 and '"SA"' in page

    a, b = mock["sections"][0]["problem_ids"], mock["sections"][1]["problem_ids"]
    responses = {a[0]: ["4^2023"], a[1]: ["pi/2, -pi/2"], a[5]: ["0.5"],      # right
                 a[2]: ["ln 2"], a[3]: ["35"],                               # wrong
                 b[0]: [0], b[1]: [0]}                                         # B1 right, B2 wrong
    resp = client.post(f"/mock/{mid}/submit", json={"responses": responses, "times": {}})
    assert resp.status_code == 200
    total = db.get(conn_for(app), "mock", mid)["result"]["total"]
    # Section A: +4 per right, no penalty. Section B: +2 right, -2 wrong. Blank scores 0.
    assert total["score"] == 3 * 4 + 2 - 2
    assert (total["correct"], total["wrong"]) == (4, 3)
    assert total["max"] == 20 * 4 + 10 * 2 + 10 * 4 + 10 * 2
    result = html(client.get(f"/mock/{mid}/result"))
    assert "Correct:" in result and 'value="pi/2, -pi/2"' in result


def test_review_edits_a_short_answer(admin, client, app):
    pid = f"{NBHM}-a2"
    page = html(admin.get(f"/review?id={pid}&status=all"))
    assert 'name="sa_answer"' in page and 'name="sa_accept"' in page
    problem = db.get(conn_for(app), "problem", pid)

    blank = admin.post(f"/review/{pid}", data=edit_form(problem, sa_answer="", sa_accept=""))
    assert blank.status_code == 422 and "SA needs an answer" in html(blank)

    ok = admin.post(f"/review/{pid}", data=edit_form(problem, sa_answer="$\\pi/2$", sa_accept="90 degrees\n\n  half pi "))
    assert ok.status_code == 302
    saved = db.get(conn_for(app), "problem", pid)
    assert saved["answer"] == ["$\\pi/2$", "90 degrees", "half pi"] and saved["edited"] == 1
    assert "<h2>Correct</h2>" in html(client.post(f"/problem/{pid}", data={"value": "Half  Pi"}))


def test_review_turns_a_question_into_short_answer(admin, app):
    pid = "tifr-gs-2025-cam-a2"
    problem = db.get(conn_for(app), "problem", pid)
    admin.post(f"/review/{pid}", data=edit_form(problem, type="SA", sa_answer="42"))
    saved = db.get(conn_for(app), "problem", pid)
    assert saved["type"] == "SA" and saved["options"] == [] and saved["answer"] == ["42"]


# ---------------------------------------------------------------- an older database

def test_older_papers_database_is_upgraded(tmp_path):
    old = tmp_path / "papers.db"
    schema = db.PAPERS_SCHEMA.replace(", 'SA'", "").replace("@", "")
    assert "'SA'" not in schema
    with sqlite3.connect(old) as raw:
        raw.executescript(schema)
        raw.execute("INSERT INTO problem (id, type, statement_latex, options, answer, topic_ids, status) "
                    "VALUES ('keep-me', 'MCQ', 'Q', '[\"x\",\"y\"]', '[1]', '[]', 'published')")
    conn = db.connect(tmp_path / "app.db", old)
    row = db.get(conn, "problem", "keep-me")
    assert row["answer"] == [1] and row["options"] == ["x", "y"]
    db.insert(conn, "problem", {"id": "new-sa", "type": "SA", "statement_latex": "Q", "options": [],
                                "answer": ["7", "seven"], "topic_ids": [], "status": "published"})
    assert db.get(conn, "problem", "new-sa")["answer"] == ["7", "seven"]
    assert conn.execute("SELECT COUNT(*) FROM papers.sqlite_master WHERE name = 'problem_status'").fetchone()[0] == 1
    conn.close()
    db.connect(tmp_path / "app.db", old).close()        # a second start finds nothing left to do
