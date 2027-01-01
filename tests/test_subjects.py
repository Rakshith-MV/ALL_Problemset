"""Tests for subjects: data/subjects.yaml, filing papers under a subject, choosing one,
and every page keeping to it. Run: .venv/Scripts/python -m pytest -q tests/test_subjects.py
"""

import re
import shutil
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import analytics, create_app, db, papers, queries, settings, subjects  # noqa: E402

PHYSICS_PAPER = """---
id: phys-test-2030
exam: TIFR GS Physics
year: 2030
subject: Physics
title: TIFR GS Physics 2030
duration_min: 60
default_status: published
sections:
  A: {name: Part A, type: MCQ}
---

## Part A

### 1
answer: a
topics: classical-mechanics/oscillations
difficulty: 1

A mass on a spring has period $T$. Quadrupling the mass makes the period

- (a) $2T$
- (b) $4T$

### 2
answer: b
topics: quantum-mechanics/one-dimensional

The ground state energy of a particle in a box of width $L$ scales as

- (a) $L$
- (b) $L^{-2}
"""

ODD_PAPER = """---
id: odd-test-2030
exam: Odd Exam
year: 2030
subject: Astronomy
title: Odd Exam 2030
default_status: published
sections:
  A: {name: Part A, type: TF}
---

## Part A

### 1
answer: T
topics: telescopes/optics

Telescopes collect light.
"""

MATHS_FILES = ("tifr-gs-2026-math.md", "tifr-gs-2026-cam.md")


@pytest.fixture()
def app(tmp_path):
    folder = tmp_path / "papers"
    folder.mkdir()
    for name in MATHS_FILES:
        shutil.copy(ROOT / "data" / "papers" / name, folder / name)
    (folder / "phys-test.md").write_text(PHYSICS_PAPER, encoding="utf-8")
    return create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": str(tmp_path / "test.db"),
                       "PAPERS_DIR": str(folder), "SYNC_INTERVAL": 0, "NOTES_DIR": str(tmp_path / "notes")})


@pytest.fixture()
def client(app):
    c = app.test_client()
    c.get("/")
    return c


def html(resp):
    return resp.get_data(as_text=True)


def cards(page):
    return re.findall(r'href="/problem/([^"?]+)', page.split('class="problem-list"', 1)[-1])


def choose(client, sid, **extra):
    return client.post("/subjects", data={"subject": sid, **extra})


# ---------------------------------------------------------------- the subjects file

def test_subjects_file_lists_the_tifr_subjects_with_unique_topics():
    listed = subjects.read_file(ROOT / "data" / "subjects.yaml")
    assert [s["id"] for s in listed] == ["mathematics", "physics", "chemistry", "biology",
                                         "computer-science", "data-sciences", "science-education",
                                         "data-science-ai"]
    tops = [t["id"] for s in listed for t in s["topics"]]
    assert len(tops) == len(set(tops)), "top-level topic ids must be unique across subjects"
    assert all(s["topics"] for s in listed)


def test_every_paper_in_data_is_filed_under_a_listed_subject(tmp_path):
    conn = db.connect(tmp_path / "x.db")
    listed = {s["id"] for s in subjects.read_file(ROOT / "data" / "subjects.yaml")}
    papers.load_topics(conn, ROOT / "data" / "subjects.yaml")
    for path in sorted((ROOT / "data" / "papers").glob("*.md")):
        label = yaml.safe_load(path.read_text(encoding="utf-8").split("---")[1])["subject"]
        sid, created = subjects.resolve(conn, label)
        assert not created and sid in listed, path.name


def test_old_topics_file_format_still_loads(tmp_path):
    old = tmp_path / "topics.yaml"
    old.write_text("- id: algebra\n  name: Algebra\n  children:\n    - {id: groups, name: Groups}\n")
    [only] = subjects.read_file(old)
    assert only["id"] == "mathematics" and only["topics"][0]["id"] == "algebra"


# ---------------------------------------------------------------- filing papers

def test_papers_are_filed_by_subject_name_or_alias(client, app):
    with app.app_context():
        conn = db.get_db()
        filed = subjects.subject_of_paper(conn)
        assert filed["tifr-gs-2026-cam"] == "mathematics"       # "Mathematics (PhD at CAM)" is an alias
        assert filed["tifr-gs-2026-math"] == "mathematics"
        assert filed["phys-test-2030"] == "physics"
        topic = db.get(conn, "topic", "classical-mechanics/oscillations")
        assert topic["subject_id"] == "physics"
        counts = {s["id"]: s["questions"] for s in subjects.all_subjects(conn)}
        assert counts["physics"] == 2 and counts["mathematics"] == 60 and counts["chemistry"] == 0


def test_unknown_subject_and_topics_are_created_with_warnings(app, tmp_path):
    (Path(app.config["PAPERS_DIR"]) / "odd.md").write_text(ODD_PAPER, encoding="utf-8")
    app.test_client().get("/")
    entry = next(f for f in app.extensions["paper_sync"].report["files"] if f["file"] == "odd.md")
    assert entry["ok"] and any("New subject created: 'Astronomy'" in w for w in entry["warnings"])
    with app.app_context():
        conn = db.get_db()
        assert db.get(conn, "subject", "astronomy")["name"] == "Astronomy"
        assert db.get(conn, "topic", "telescopes")["subject_id"] == "astronomy"
        assert db.get(conn, "topic", "telescopes/optics")["subject_id"] == "astronomy"


# ---------------------------------------------------------------- choosing a subject

def test_default_subject_until_one_is_chosen(client):
    page = html(client.get("/browse?shown=1000"))
    assert "Choose your subject" in page                        # not chosen yet: say what's shown
    assert len(cards(page)) == 60 and "phys-test-2030-a1" not in page
    subjects_page = html(client.get("/subjects"))
    for name in ("Physics", "Chemistry", "Biology", "Computer Science",
                 "Learning, Information and Data Sciences", "Science Education"):
        assert name in subjects_page
    assert "2 questions in 1 paper" in subjects_page and "No papers yet" in subjects_page


def test_choosing_a_subject_scopes_browse_and_filters(client):
    resp = choose(client, "physics")
    assert resp.status_code == 302 and resp.headers["Location"] == "/browse"
    page = html(client.get("/browse"))
    assert "Choose your subject" not in page
    assert sorted(cards(page)) == ["phys-test-2030-a1", "phys-test-2030-a2"]
    assert "Classical Mechanics" in page and "Linear Algebra" not in page       # its own topic tree
    assert "TIFR GS Physics" in page and "TIFR GS Mathematics" not in page      # its own exams
    assert len(cards(html(client.get("/browse?topic=classical-mechanics")))) == 1


def test_next_is_kept_only_when_it_is_local(client):
    assert choose(client, "physics", next="/mock").headers["Location"] == "/mock"
    assert choose(client, "physics", next="//evil.example").headers["Location"] == "/browse"


def test_unknown_subject_is_refused(client):
    assert choose(client, "no-such-subject").status_code == 400
    assert choose(client, "../etc").status_code == 400
    assert "Choose your subject" in html(client.get("/"))


def test_empty_subject_says_so(client):
    choose(client, "chemistry")
    page = html(client.get("/browse"))
    assert not cards(page) and "No Chemistry questions are published yet" in page
    assert "No Chemistry papers yet" in html(client.get("/mock"))


def test_mock_home_and_blueprints_follow_the_subject(client):
    choose(client, "physics")
    page = html(client.get("/mock"))
    assert "TIFR GS Physics 2030" in page and "TIFR GS Mathematics 2026" not in page
    assert "Quick mixed set" in page                            # no subject: offered everywhere
    assert "TIFR GS Mathematics - generated mock" not in page   # subject: mathematics
    resp = client.post("/mock/start", data={"blueprint_id": "quick-mixed-30"})
    mid = resp.headers["Location"].rsplit("/", 1)[1]
    with client.application.app_context():
        mock = db.get(db.get_db(), "mock", mid)
    assert sorted(mock["problem_ids"]) == ["phys-test-2030-a1", "phys-test-2030-a2"]


def test_opening_a_question_from_another_subject_switches_to_it(client):
    choose(client, "physics")
    page = html(client.get("/problem/tifr-gs-2026-math-a1"))
    assert 'class="subject-label">Mathematics<' in page
    assert len(cards(html(client.get("/browse?shown=1000")))) == 60


def test_settings_page_keeps_the_subject(client):
    choose(client, "physics")
    client.post("/settings", data={"theme": "dark", "notebook_mode": "write", "notebook_open": "remember"})
    assert 'class="subject-label">Physics<' in html(client.get("/"))


def test_logged_in_choice_follows_the_account(app):
    c = app.test_client()
    c.post("/auth/signup", data={"email": "s@test.com", "password": "password123"})
    choose(c, "physics")
    c.post("/auth/logout")
    other = app.test_client()                        # another browser
    other.post("/auth/login", data={"email": "s@test.com", "password": "password123"})
    assert 'class="subject-label">Physics<' in html(other.get("/"))
    with app.app_context():
        row = db.query(db.get_db(), "user", "WHERE email = 's@test.com'")[0]
        assert row["settings"]["subject"] == "physics"


def test_settings_clean_drops_bad_subject_ids():
    assert settings.clean({"subject": "physics"})["subject"] == "physics"
    assert settings.clean({"subject": "Physics!"})["subject"] is None
    assert settings.clean({"subject": 3})["subject"] is None


# ---------------------------------------------------------------- per-student pages

def test_profile_and_bookmarks_keep_to_the_subject(app):
    c = app.test_client()
    c.post("/auth/signup", data={"email": "p@test.com", "password": "password123"})
    choose(c, "physics")
    c.post("/problem/phys-test-2030-a1", data={"choice": "0"})
    c.put("/bookmarks/api/phys-test-2030-a1", json={})
    choose(c, "mathematics")
    c.post("/problem/tifr-gs-2026-math-a1", data={"choice": "0"})
    with app.app_context():
        conn = db.get_db()
        uid = conn.execute("SELECT id FROM user WHERE email = 'p@test.com'").fetchone()[0]
        overall, areas = analytics.subject_progress(conn, uid, "physics")
        assert overall["answers"] == 1 and [a["id"] for a in areas] == ["classical-mechanics"]
        assert {t["topic_id"] for t in analytics.topic_insights(conn, uid, "physics")} == {
            "classical-mechanics/oscillations"}
        _, untouched = analytics.recommendations(conn, uid, subject="physics", limit=100)
        assert untouched and all(t["topic_id"].split("/")[0] in {
            "mathematical-physics", "classical-mechanics", "electromagnetism", "quantum-mechanics",
            "thermal-statistical", "optics", "modern-physics", "electronics", "experimental-physics"}
            for t in untouched)
    page = html(c.get("/bookmarks"))
    assert "/problem/phys-test-2030-a1" not in page and "1 more in other subjects" in page
    choose(c, "physics")
    assert "/problem/phys-test-2030-a1" in html(c.get("/bookmarks"))
    profile = html(c.get("/auth/profile"))
    assert "Classical Mechanics" in profile and "All of Physics" in profile


# ---------------------------------------------------------------- the website copy

def test_export_web_keeps_subjects(client, app, tmp_path):
    with app.app_context():
        db.get_db()
    out = tmp_path / "web.db"
    papers.export_web(db.default_papers_path(app.config["DATABASE"]), out)
    conn = db.connect(tmp_path / "site.db", out)
    assert dict(conn.execute("SELECT id, subject_id FROM paper").fetchall())["phys-test-2030"] == "physics"
    assert len(conn.execute("SELECT * FROM subject").fetchall()) == 8
    assert conn.execute("SELECT subject_id FROM topic WHERE id = 'classical-mechanics'").fetchone()[0] == "physics"
    assert len(queries.published(conn, "physics")) == 2


def test_papers_db_from_before_subjects_is_filed_under_mathematics(tmp_path):
    import sqlite3
    old = tmp_path / "papers.db"
    raw = sqlite3.connect(old)
    raw.executescript("CREATE TABLE paper (id TEXT PRIMARY KEY, exam TEXT NOT NULL, year INTEGER NOT NULL, "
                      "subject TEXT, title TEXT NOT NULL, duration_min INTEGER, scoring_rules TEXT, sections TEXT, "
                      "notation TEXT, answer_source TEXT, source_note TEXT, source_file TEXT, "
                      "active INTEGER NOT NULL DEFAULT 1);"
                      "CREATE TABLE topic (id TEXT PRIMARY KEY, name TEXT NOT NULL, parent_id TEXT, exams TEXT);"
                      "INSERT INTO paper (id, exam, year, title) VALUES ('p', 'E', 2020, 'P');"
                      "INSERT INTO topic (id, name) VALUES ('algebra', 'Algebra');")
    raw.commit()
    raw.close()
    conn = db.connect(tmp_path / "app.db", old)
    assert conn.execute("SELECT subject_id FROM paper").fetchone()[0] == "mathematics"
    assert conn.execute("SELECT subject_id FROM topic").fetchone()[0] == "mathematics"
    assert conn.execute("SELECT name FROM subject").fetchone()[0] == "Mathematics"
