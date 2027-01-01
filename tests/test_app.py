"""Tests for the Flask site: papers and templates, browse/solve, mocks, review, and
the automatic sync of data/papers/*.md. Run: .venv/Scripts/python -m pytest -q tests
"""

import csv
import io
import json
import re
import shutil
import sys
import time
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ingest"))

from app import analytics, create_app, db, papers, queries  # noqa: E402
from app.views import QUOTES  # noqa: E402
from parse_latex_md import parse_paper_md  # noqa: E402

# Answer keys as marked in the official question-paper PDFs (GS2017_QP_MTH.pdf ...
# GS2026_QP_Mathematics_PhD_CAM.pdf), read independently of the .md files.
KEYS = {
    "tifr-gs-mathematics-2017": ("I", "1T 2T 3F 4F 5F 6F 7F 8F 9F 10F 11F 12F 13T 14F 15F 16T 17T 18F 19F 20F "
                                      "21T 22T 23T 24F 25T 26F 27F 28T 29F 30T"),
    "tifr-gs-mathematics-2018": ("A", "1F 2T 3T 4F 5T 6T 7T 8F 9F 10T 11F 12T 13T 14F 15F 16F 17T 18T 19T 20T "
                                      "21F 22T 23T 24T 25F",
                                 "B", "1c 2d 3b 4d 5b 6c 7a 8d 9a 10b 11b 12d 13a 14b 15c"),
    "tifr-gs-mathematics-2019": ("A", "1a 2a 3c 4a 5b 6c 7c 8b 9a 10c 11b 12d 13a 14c 15c 16a 17c 18c 19b 20b",
                                 "B", "1F 2T 3F 4F 5F 6F 7T 8F 9F 10T 11T 12F 13T 14F 15F 16T 17F 18T 19F 20F"),
    "tifr-gs-mathematics-2020": ("A", "1b 2b 3a 4b 5d 6b 7d 8d 9a 10d 11c 12a 13b 14d 15a 16c 17b 18a 19c 20b",
                                 "B", "1F 2T 3T 4T 5F 6T 7T 8T 9F 10T 11F 12T 13F 14F 15F 16T 17F 18F 19T 20T"),
    "tifr-gs-mathematics-2021": ("A", "1b 2a 3a 4c 5d 6c 7d 8b 9a 10b 11b 12c 13a 14b 15c 16a 17c 18b 19b 20b",
                                 "B", "1F 2T 3T 4T 5T 6F 7F 8T 9F 10T 11T 12T 13F 14T 15T 16F 17F 18F 19T 20T"),
    "tifr-gs-mathematics-2022": ("A", "1a 2c 3b 4a 5c 6c 7b 8c 9b 10b 11a 12b 13a 14c 15d 16c 17c 18d 19b 20a",
                                 "B", "1F 2T 3F 4T 5T 6T 7F 8T 9T 10F 11F 12T 13F 14T 15F 16T 17F 18T 19T 20F"),
    "tifr-gs-mathematics-2023": ("A", "1a 2b 3b 4a 5b 6b 7b 8b 9d 10c 11a 12a 13a 14a 15a 16a 17a 18b 19a 20b",
                                 "B", "1T 2F 3T 4F 5F 6F 7T 8T 9T 10T 11F 12T 13T 14F 15T 16T 17T 18F 19F 20T"),
    "tifr-gs-mathematics-2024": ("A", "1b 2b 3c 4b 5c 6d 7c 8c 9c 10a 11d 12a 13b 14a 15b 16c 17b 18d 19c 20a",
                                 "B", "1T 2F 3F 4F 5T 6T 7T 8F 9T 10T 11F 12F 13T 14T 15F 16F 17T 18F 19T 20T"),
    "tifr-gs-2025-math": ("A", "1a 2d 3a 4c 5b 6a 7d 8a 9c 10a 11c 12b 13a 14a 15d 16a 17c 18a 19a 20b",
                          "B", "1F 2T 3T 4F 5T 6T 7F 8F 9T 10F 11F 12T 13T 14F 15F 16T 17F 18T 19F 20T"),
    "tifr-gs-2026-math": ("A", "1b 2d 3c 4b 5d 6a 7d 8a 9a 10b 11b 12b 13a 14c 15b 16b 17d 18c 19a 20b",
                          "B", "1T 2T 3F 4T 5F 6T 7F 8T 9T 10F 11T 12T 13F 14F 15F 16F 17T 18T 19F 20T"),
    "tifr-gs-2025-cam": ("A", "1c 2c 3c 4c 5b 6d 7a 8b 9c 10c 11b 12d 13c 14d 15a 16c 17b 18c 19a 20b"),
    "tifr-gs-2026-cam": ("A", "1c 2d 3b 4b 5d 6a 7a 8d 9b 10a", "B", "1a 2b 3b 4b 5b 6d 7b 8b 9c 10b"),
}
PUBLISHED = 1060   # published non-aptitude questions across data/papers; update when papers are added or published

# A small held-back paper written into each test's papers folder, for the tests
# about unpublished questions (every real paper is now published).
HELD_PAPER = """---
id: held-test-2030
exam: Held Exam
year: 2030
title: Held Exam 2030
default_status: needs_review
sections:
  A: {name: Part A, type: MCQ}
---

## Part A

### 1
answer: a
topics: algebra/groups
difficulty: 2

Which group is cyclic?

- (a) $\\mathbb{Z}/6\\mathbb{Z}$
- (b) $S_3$

### 2
answer: b
topics: algebra/groups

Which group is nonabelian?

- (a) $\\mathbb{Z}/6\\mathbb{Z}$
- (b) $S_3$
"""


def expected_answers(paper_id):
    key, out = KEYS[paper_id], {}
    for section, entries in zip(key[::2], key[1::2]):
        for entry in entries.split():
            num, ans = int(entry[:-1]), entry[-1]
            out[f"{paper_id}-{section.lower()}{num}"] = [0 if ans == "T" else 1] if ans in "TF" else ["abcd".index(ans)]
    return out


@pytest.fixture()
def app(tmp_path):
    papers = tmp_path / "papers"
    shutil.copytree(ROOT / "data" / "papers", papers)
    (papers / "held-test.md").write_text(HELD_PAPER, encoding="utf-8")
    return create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": str(tmp_path / "test.db"),
                       "PAPERS_DIR": str(papers), "SYNC_INTERVAL": 0, "NOTES_DIR": str(tmp_path / "notes"),
                       "PRERENDER_MATH": False})      # typesetting every paper takes seconds; see its own test


@pytest.fixture()
def client(app):
    c = app.test_client()
    c.get("/")          # the first request imports data/papers
    return c


@pytest.fixture()
def admin(app):
    c = app.test_client()
    assert c.post("/review/login", data={"token": "dev"}).status_code == 302
    return c


def conn_for(app):
    return db.connect(app.config["DATABASE"])


def html(resp):
    return resp.get_data(as_text=True)


def cards(page):
    """How many problems the Problem bank lists. It renders them 25 at a time, so read the total from the header."""
    m = re.search(r"(\d+) problems?</p>", page)
    return int(m.group(1)) if m else 0


def start_mock(client, **form):
    resp = client.post("/mock/start", data=form)
    assert resp.status_code == 302, html(resp)
    return resp.headers["Location"].rsplit("/", 1)[1]


def google_signup(client, app, email, name="Test", password=None):
    """Sign up (or in) through a stubbed Google OAuth, then finish the setup page."""
    profile = {"sub": "sub-" + email.lower(), "email": email, "name": name}

    class FakeGoogle:
        def authorize_access_token(self):
            return {"userinfo": profile}

    class FakeOAuth:
        google = FakeGoogle()

    app.extensions["google_oauth"] = FakeOAuth()
    resp = client.get("/auth/login/google/callback")
    assert resp.status_code == 302
    data = {"name": name or "Test"}
    if password:
        data.update(password=password, confirm=password)
    return client.post("/auth/setup", data=data)


# ---------------------------------------------------------------- source files and templates

@pytest.mark.parametrize("paper_id", sorted(KEYS))
def test_answer_keys_match_pdf(paper_id):
    _, problems = parse_paper_md((ROOT / "data" / "papers" / f"{paper_id}.md").read_text(encoding="utf-8"))
    assert {p["id"]: p["answer"] for p in problems} == expected_answers(paper_id)


def test_paper_template_parses():
    paper, problems = parse_paper_md((ROOT / "data" / "paper-template.md").read_text(encoding="utf-8"))
    assert paper["id"] == "example-paper-2026" and len(problems) == 4
    assert next(p for p in problems if p["id"].endswith("-a1"))["hint_latex"] == "Think about what happens to the trace."
    assert next(p for p in problems if p["type"] == "MSQ")["answer"] == [1, 2]


def test_csv_to_paper_round_trips(tmp_path):
    import csv_to_paper
    meta = yaml.safe_load((ROOT / "data" / "paper-template.meta.yaml").read_text(encoding="utf-8"))
    with open(ROOT / "data" / "paper-template.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    paper, problems = parse_paper_md(csv_to_paper.build_paper_md(meta, rows))
    assert [p["id"] for p in problems] == [
        "example-csv-paper-2026-a1", "example-csv-paper-2026-a2",
        "example-csv-paper-2026-b1", "example-csv-paper-2026-b2"]
    assert problems[1]["answer"] == [1, 2] and problems[1]["status"] == "draft"
    out = tmp_path / "from-csv.md"
    assert csv_to_paper.main([str(ROOT / "data" / "paper-template.csv"),
                              str(ROOT / "data" / "paper-template.meta.yaml"), "-o", str(out)]) == 0
    with pytest.raises(csv_to_paper.PaperFormatError, match="missing 'statement'"):
        csv_to_paper.build_paper_md(meta, [dict(rows[0], statement="")])


# ---------------------------------------------------------------- browse + solve

def test_browse_and_filters(client, app):
    page = html(client.get("/browse"))
    assert cards(page) == PUBLISHED
    assert cards(html(client.get("/browse?exam=TIFR GS Mathematics&year=2026"))) == 40
    la = cards(html(client.get("/browse?topic=linear-algebra")))
    sub = cards(html(client.get("/browse?topic=linear-algebra/eigenvalues")))
    assert 0 < sub < la
    with app.app_context():
        tf = queries.list_problems(db.get_db(), {"type": "TF", "difficulty": "1"}, cid="x")
    assert tf and all(p["type"] == "TF" and p["difficulty"] == 1 for p in tf)
    # Maths is left for KaTeX, escaped, never as raw HTML.
    assert '<span class="math" data-display="0">' in page


def test_browse_multiple_values_per_filter(client, app):
    def count(qs):
        return cards(html(client.get("/browse?" + qs)))
    exam = "exam=TIFR GS Mathematics"
    y25, y26 = count(f"{exam}&year=2025"), count(f"{exam}&year=2026")
    assert y25 and y26
    both = html(client.get(f"/browse?{exam}&year=2025&year=2026"))
    assert cards(both) == y25 + y26           # several values are OR-ed
    assert 'value="2025" checked' in both and 'value="2026" checked' in both
    assert "2 selected" in both
    assert "year=2025&amp;year=2026" in both                          # kept on the links to Solve
    assert count("year=") == PUBLISHED                                # the "All years" option
    with app.app_context():
        conn = db.get_db()
        mixed = queries.list_problems(conn, {"type": ["TF", "MCQ"]}, cid="x")
        assert {p["type"] for p in mixed} <= {"TF", "MCQ"}
        assert len(mixed) == sum(len(queries.list_problems(conn, {"type": t}, cid="x")) for t in ("TF", "MCQ"))


def test_every_verdict_correct(client, app):
    expected = {k: v for paper_id in KEYS for k, v in expected_answers(paper_id).items()}
    with app.app_context():
        published = queries.published(db.get_db(), "mathematics")
    assert len(published) == PUBLISHED
    for p in (p for p in published if p["paper_id"] in KEYS):
        right = expected[p["id"]]
        wrong = [(right[0] + 1) % len(p["options"])]
        assert "<h2>Not quite</h2>" in html(client.post(f"/problem/{p['id']}", data={"choice": wrong})), p["id"]
        assert "<h2>Correct</h2>" in html(client.post(f"/problem/{p['id']}", data={"choice": right})), p["id"]


def test_blank_answer_is_not_graded(client):
    page = html(client.post("/problem/tifr-gs-2025-math-a1", data={}))
    assert "Choose an answer before checking." in page


def test_solved_filter_and_prev_next(client):
    pid = "tifr-gs-2025-math-a1"
    client.post(f"/problem/{pid}", data={"choice": "1"})
    assert cards(html(client.get("/browse?solved=attempted"))) == 1
    client.post(f"/problem/{pid}", data={"choice": "0"})
    assert cards(html(client.get("/browse?solved=solved"))) == 1
    assert cards(html(client.get("/browse?solved=new"))) == PUBLISHED - 1
    page = html(client.get(f"/problem/{pid}?topic=number-theory"))
    assert re.search(r"\d+ of \d+", page) and "tifr-gs-2025-math-a13" not in page   # next stays within the filter


def test_prev_next_walk_the_list_as_filtered(client):
    first = "tifr-gs-2025-math-a1"
    links = [h.replace("&amp;", "&") for h in
             re.findall(r'href="(/problem/[^"]+)" class="problem-card"', html(client.get("/browse?solved=unsolved&shown=1000")))]
    assert all("list=" in h for h in links)
    i = next(i for i, h in enumerate(links) if h.startswith(f"/problem/{first}?"))
    pos, total = map(int, re.search(r"(\d+) of (\d+)", html(client.get(links[i]))).groups())
    client.post(f"/problem/{first}", data={"choice": "0"})            # solved: "unsolved" no longer matches it
    page = html(client.get(links[i + 1])).replace("&amp;", "&")
    assert f'href="{links[i]}">Previous' in page                        # still in the list it was picked from
    assert f"{pos + 1} of {total}" in page                              # same list, same place
    assert "list=" not in html(client.get("/browse?topic=number-theory"))     # no progress filter: nothing saved


def test_problem_opened_without_filters_counts_within_the_banks_filter(client):
    page = html(client.get("/browse?topic=number-theory"))
    total = int(re.search(r"(\d+) problems?", page).group(1))
    inside = re.search(r'href="/problem/([^"?]+)\?', page).group(1)
    assert re.search(rf"\d+ of {total}<", html(client.get(f"/problem/{inside}")))      # e.g. from Bookmarks
    outside = next(p for p in ("tifr-gs-2025-math-a13", "tifr-gs-2025-math-a1") if p not in page)
    assert f" of {PUBLISHED}<" in html(client.get(f"/problem/{outside}"))              # not in it: all problems
    client.get("/browse")
    assert f" of {PUBLISHED}<" in html(client.get(f"/problem/{inside}"))               # filters cleared


def test_unpublished_hidden(client):
    assert client.get("/problem/held-test-2030-a1").status_code == 404
    assert client.post("/problem/held-test-2030-a1", data={"choice": "0"}).status_code == 404


def test_hints_on_solve_not_in_mocks(client):
    hint = "is odd exactly when"
    assert hint in html(client.get("/problem/tifr-gs-2025-math-a1"))
    assert "Show hint" not in html(client.get("/problem/tifr-gs-2025-math-a13"))
    assert hint not in html(client.get("/browse"))
    mid = start_mock(client, paper_id="tifr-gs-2025-math")
    page = html(client.get(f"/mock/{mid}"))
    assert hint not in page and "Show hint" not in page


# ---------------------------------------------------------------- mocks

def test_mock_replay_scores_hand_computed(client, app):
    mid = start_mock(client, paper_id="tifr-gs-2025-math")
    mock = db.get(conn_for(app), "mock", mid)
    assert [len(s["problem_ids"]) for s in mock["sections"]] == [20, 20]
    key = expected_answers("tifr-gs-2025-math")
    a_ids, b_ids = mock["sections"][0]["problem_ids"], mock["sections"][1]["problem_ids"]
    responses = {pid: key[pid] for pid in a_ids[:10]}                      # 10 right in A
    responses.update({pid: [(key[pid][0] + 1) % 4] for pid in a_ids[10:14]})  # 4 wrong in A
    responses.update({pid: key[pid] for pid in b_ids[:12]})                # 12 right in B
    responses.update({pid: [1 - key[pid][0]] for pid in b_ids[12:15]})     # 3 wrong in B
    times = {pid: 60 for pid in responses}
    assert client.post(f"/mock/{mid}/state", json={"responses": responses, "times": times,
                                                   "flags": {a_ids[0]: True}}).status_code == 200
    resp = client.post(f"/mock/{mid}/submit", json={"responses": responses, "times": times})
    assert resp.get_json()["result_url"] == f"/mock/{mid}/result"
    total = db.get(conn_for(app), "mock", mid)["result"]["total"]
    # Placeholder rules: A +3/-1, B +2/-1 -> 10*3 - 4 + 12*2 - 3 = 47 of 100
    assert (total["score"], total["max"]) == (47, 100)
    assert (total["correct"], total["wrong"], total["blank"]) == (22, 7, 11)
    assert total["time_sec"] == 60 * 29
    page = html(client.get(f"/mock/{mid}/result"))
    assert "47<span" in page and "aren't confirmed against an official source" in page
    assert client.post(f"/mock/{mid}/state", json={"responses": {}}).status_code == 409
    assert client.get(f"/mock/{mid}").headers["Location"].endswith("/result")


def test_mock_auto_submits_at_timeout(client, app):
    mid = start_mock(client, paper_id="tifr-gs-2025-math")
    pid = db.get(conn_for(app), "mock", mid)["sections"][0]["problem_ids"][0]
    client.post(f"/mock/{mid}/state", json={"responses": {pid: [0]}})
    conn = conn_for(app)
    conn.execute("UPDATE mock SET deadline = ? WHERE id = ?", (time.time() - queries.SUBMIT_GRACE_SEC - 1, mid))
    conn.commit()
    assert client.get(f"/mock/{mid}").headers["Location"].endswith("/result")
    mock = db.get(conn_for(app), "mock", mid)
    assert mock["auto_submitted"] == 1 and mock["result"]["total"]["correct"] == 1
    assert "submitted automatically" in html(client.get(f"/mock/{mid}/result"))
    assert client.post(f"/mock/{mid}/state", json={"responses": {pid: [1]}}).status_code == 409


def test_mock_resumes_saved_answers(client, app):
    mid = start_mock(client, paper_id="tifr-gs-2025-math")
    pid = db.get(conn_for(app), "mock", mid)["sections"][0]["problem_ids"][1]
    client.post(f"/mock/{mid}/state", json={"responses": {pid: [3]}, "flags": {pid: True}})
    page = html(client.get(f"/mock/{mid}"))
    assert re.search(rf'name="choice-{pid}" value="3"\s+checked', page)


def test_generated_mock_follows_blueprint(client, app):
    with app.app_context():
        conn = db.get_db()
        bp = queries.load_blueprints(app.config["BLUEPRINT_DIR"])["tifr-gs-math-mixed"]
        spec = queries.build_generated(conn, bp, seed=7)
        probs = {p["id"]: p for p in queries.published(conn)}
    a, b = spec["sections"]
    assert len(a["problem_ids"]) == 20 and len(b["problem_ids"]) == 20
    assert all(probs[i]["type"] == "MCQ" for i in a["problem_ids"])
    assert all(probs[i]["type"] == "TF" for i in b["problem_ids"])
    assert {probs[i]["source"]["year"] for i in a["problem_ids"] + b["problem_ids"]} >= {2025, 2026}
    assert client.get(f"/mock/{start_mock(client, blueprint_id='quick-mixed-30')}").status_code == 200


def test_mocks_are_private(client, app):
    mid = start_mock(client, paper_id="tifr-gs-2025-math")
    assert app.test_client().get(f"/mock/{mid}").status_code == 404


def test_mock_of_unpublished_paper_is_refused(client):
    resp = client.post("/mock/start", data={"paper_id": "held-test-2030"}, follow_redirects=True)
    assert "No published questions" in html(resp)


# ---------------------------------------------------------------- review

def test_review_requires_token(client):
    assert "/review/login" in client.get("/review").headers["Location"]
    assert "That token" in html(client.post("/review/login", data={"token": "wrong"}))
    assert "/review/login" in client.post("/review/held-test-2030-a1", data={}).headers["Location"]


def edit_form(problem, **overrides):
    form = {"type": problem["type"], "statement_latex": problem["statement_latex"],
            "option": problem["options"], "correct": [str(a) for a in problem["answer"]],
            "topic": problem["topic_ids"], "difficulty": str(problem["difficulty"] or ""),
            "hint_latex": problem["hint_latex"] or "", "solution_latex": problem["solution_latex"] or "",
            "_status": "needs_review", "_id": problem["id"]}
    form.update(overrides)
    return form


def test_review_edit_and_publish(admin, client, app):
    pid = "held-test-2030-a1"
    page = html(admin.get(f"/review?id={pid}"))
    assert "### 1" in page and "Needs review" in page
    problem = db.get(conn_for(app), "problem", pid)

    bad = admin.post(f"/review/{pid}", data=edit_form(problem, correct=[]))
    assert bad.status_code == 422 and "tick the correct option" in html(bad)

    ok = admin.post(f"/review/{pid}", data=edit_form(problem, action="publish", difficulty="3",
                                                     hint_latex="Removable singularity at $z = 0$."))
    assert ok.status_code == 302
    saved = db.get(conn_for(app), "problem", pid)
    assert saved["status"] == "published" and saved["edited"] == 1 and saved["difficulty"] == 3
    assert "Removable singularity" in html(client.get(f"/problem/{pid}"))

    # Re-importing the file keeps the edit; "reset" takes the file's version again.
    app.extensions["paper_sync"].maybe_sync(conn_for(app), force=True)
    assert db.get(conn_for(app), "problem", pid)["difficulty"] == 3
    admin.post(f"/review/{pid}", data={"action": "reset"})
    reset = db.get(conn_for(app), "problem", pid)
    assert reset["edited"] == 0 and reset["status"] == "needs_review" and reset["difficulty"] == 2


def test_review_type_change_to_tf(admin, app):
    pid = "tifr-gs-2025-cam-a2"
    problem = db.get(conn_for(app), "problem", pid)
    admin.post(f"/review/{pid}", data=edit_form(problem, type="TF", tf="1"))
    saved = db.get(conn_for(app), "problem", pid)
    assert saved["type"] == "TF" and saved["options"] == ["True", "False"] and saved["answer"] == [1]


# ---------------------------------------------------------------- automatic sync of data/papers

NEW_PAPER = """---
id: sync-test-2030
exam: Sync Exam
year: 2030
title: Sync Exam 2030
default_status: published
sections:
  A: {name: Part A, type: MCQ}
---

## Part A

### 1
answer: b
topics: linear-algebra/eigenvalues, brand-new/sub-topic
hint: Two.

What is $1 + 1$?

- (a) $1$
- (b) $2$
"""


def test_new_file_appears_without_a_command(app, client):
    papers = Path(app.config["PAPERS_DIR"])
    client.get("/")                                   # first sync
    (papers / "sync-test.md").write_text(NEW_PAPER, encoding="utf-8")
    page = html(client.get("/browse"))
    assert cards(page) == PUBLISHED + 1
    assert "Sync Exam 2030" in html(client.get("/browse?exam=Sync Exam"))     # past the first page of 25
    assert "Two." in html(client.get("/problem/sync-test-2030-a1"))
    topic = db.get(conn_for(app), "topic", "brand-new/sub-topic")
    assert topic and topic["name"] == "Sub topic"      # unknown topics are created automatically

    # Editing the file updates the question.
    (papers / "sync-test.md").write_text(NEW_PAPER.replace("What is $1 + 1$?", "Compute $1 + 1$."), encoding="utf-8")
    assert "Compute" in html(client.get("/problem/sync-test-2030-a1"))

    # Deleting the file hides the paper and its questions, but keeps the rows.
    (papers / "sync-test.md").unlink()
    assert client.get("/problem/sync-test-2030-a1").status_code == 404
    assert cards(html(client.get("/browse"))) == PUBLISHED
    assert db.get(conn_for(app), "problem", "sync-test-2030-a1")["status"] == "draft"


def test_broken_file_is_reported_and_others_still_load(app, client, admin):
    (Path(app.config["PAPERS_DIR"]) / "broken.md").write_text("---\nid: x\n---\n## Part A\n", encoding="utf-8")
    assert cards(html(client.get("/browse"))) == PUBLISHED
    report = html(admin.get("/review"))
    assert "broken.md" in report and "Not imported" in report and "front matter needs" in report


def test_removed_question_is_hidden(app, client):
    papers = Path(app.config["PAPERS_DIR"])
    client.get("/")
    path = papers / "tifr-gs-2025-math.md"
    text = path.read_text(encoding="utf-8")
    start = text.index("### 2\n")
    path.write_text(text[:start] + text[text.index("### 3\n"):], encoding="utf-8")
    assert client.get("/problem/tifr-gs-2025-math-a2").status_code == 404
    hidden = db.get(conn_for(app), "problem", "tifr-gs-2025-math-a2")
    assert hidden["status"] == "draft" and any("No longer in" in n for n in hidden["review_notes"])


def test_upload_adds_a_paper(admin, client, app):
    resp = admin.post("/review/upload", data={"paper": (__import__("io").BytesIO(NEW_PAPER.encode()), "x.md")},
                      content_type="multipart/form-data", follow_redirects=True)
    assert "Added Sync Exam 2030" in html(resp)
    assert (Path(app.config["PAPERS_DIR"]) / "sync-test-2030.md").exists()
    assert client.get("/problem/sync-test-2030-a1").status_code == 200

    bad = admin.post("/review/upload", data={"paper": (__import__("io").BytesIO(b"no front matter"), "y.md")},
                     content_type="multipart/form-data", follow_redirects=True)
    assert "Not uploaded" in html(bad)
    assert not (Path(app.config["PAPERS_DIR"]) / "y.md").exists()


# ---------------------------------------------------------------- accounts + profile

def test_signup_login_logout(client):
    assert client.get("/auth/profile").status_code == 302   # not signed in yet

    resp = client.post("/auth/signup", data={"email": "Rin@Test.com", "password": "password123", "name": "Rin"})
    assert resp.status_code == 302
    assert client.get("/auth/profile").status_code == 200    # signup logs you in

    assert client.post("/auth/logout").status_code == 302
    assert client.get("/auth/profile").status_code == 302    # logged out again

    dup = client.post("/auth/signup", data={"email": "rin@test.com", "password": "password123"})
    assert "already exists" in html(dup)

    wrong = client.post("/auth/login", data={"email": "rin@test.com", "password": "nope"})
    assert "incorrect" in html(wrong)

    ok = client.post("/auth/login", data={"email": "rin@test.com", "password": "password123"})
    assert ok.status_code == 302
    assert client.get("/auth/profile").status_code == 200


def test_google_only_account_rejects_password_login(client, app):
    with app.app_context():
        conn = db.get_db()
        db.insert(conn, "user", {"email": "g@test.com", "password_hash": None,
                                 "google_sub": "sub-123", "name": "G"})
        conn.commit()
    resp = client.post("/auth/login", data={"email": "g@test.com", "password": "whatever"})
    assert "Google sign-in" in html(resp)


def test_google_oauth_disabled_without_env_vars(client):
    assert client.get("/auth/login/google").status_code == 404
    assert "google-signin" not in html(client.get("/auth/login"))
    assert "google-signin" not in html(client.get("/auth/signup"))


def test_anonymous_history_discarded_on_login(client):
    pid = "tifr-gs-2025-math-a1"
    client.post(f"/problem/{pid}", data={"choice": "0"})           # correct, while anonymous
    assert cards(html(client.get("/browse?solved=solved"))) == 1

    assert client.post("/auth/signup", data={"email": "new@test.com", "password": "password123"}).status_code == 302
    assert cards(html(client.get("/browse?solved=solved"))) == 0


def test_profile_analytics(client, app):
    assert client.post("/auth/signup", data={"email": "learner@test.com", "password": "password123"}).status_code == 302

    with app.app_context():
        conn = db.get_db()
        by_topic = {}
        for p in queries.published(conn):
            if p["type"] == "MCQ":
                for t in p["topic_ids"]:
                    by_topic.setdefault(t, []).append(p)
        topics = sorted((t for t, ps in by_topic.items() if len(ps) >= 2), key=lambda t: -len(by_topic[t]))
        topic1, topic2 = topics[0], topics[1]
        p1a, p1b = by_topic[topic1][0], by_topic[topic1][1]
        p2a = by_topic[topic2][0]

    def solve(p, correct):
        choice = p["answer"][0] if correct else next(i for i in range(len(p["options"])) if i not in p["answer"])
        client.post(f"/problem/{p['id']}", data={"choice": choice})

    solve(p1a, correct=True)
    solve(p1b, correct=False)
    solve(p2a, correct=True)

    with app.app_context():
        conn = db.get_db()
        user_id = db.decode("user", conn.execute("SELECT * FROM user WHERE email = ?",
                                                 ("learner@test.com",)).fetchone())["id"]
        insights = {t["topic_id"]: t for t in analytics.topic_insights(conn, user_id)}

        t1 = insights[topic1]
        assert (t1["attempted"], t1["correct"]) == (2, 1)
        assert t1["accuracy"] == pytest.approx(0.5)
        w1 = analytics.DIFFICULTY_WEIGHT.get(p1a["difficulty"], 1) + analytics.DIFFICULTY_WEIGHT.get(p1b["difficulty"], 1)
        wc1 = analytics.DIFFICULTY_WEIGHT.get(p1a["difficulty"], 1)
        assert t1["mastery_score"] == pytest.approx(100 * wc1 / w1)

        t2 = insights[topic2]
        assert (t2["attempted"], t2["correct"]) == (1, 1)
        assert t2["accuracy"] == pytest.approx(1.0)

        before = {r["topic_id"]: dict(r) for r in
                  conn.execute("SELECT * FROM user_topic_stats WHERE user_id = ?", (user_id,))}
        analytics.recompute_user_stats(conn, user_id)
        after = {r["topic_id"]: dict(r) for r in
                 conn.execute("SELECT * FROM user_topic_stats WHERE user_id = ?", (user_id,))}
        assert before == after    # incremental and from-scratch rebuild agree

        weak, untouched = analytics.recommendations(conn, user_id)
        assert all(t["attempted"] >= analytics.MIN_ATTEMPTS_FOR_WEAK for t in weak)
        assert topic1 not in {t["topic_id"] for t in untouched} and topic2 not in {t["topic_id"] for t in untouched}

    page = html(client.get("/auth/profile"))
    assert "By topic" in page and "Practice this next" in page


# ---------------------------------------------------------------- notebook

PNG_1PX = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                        "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")


def notebook_user(app, email):
    c = app.test_client()
    assert c.post("/auth/signup", data={"email": email, "password": "password123"}).status_code == 302
    return c


def test_notebook_needs_login(client):
    pid = "tifr-gs-2025-math-a1"
    page = html(client.get(f"/problem/{pid}"))
    assert 'id="notebook"' in page and "Log in to keep notes" in page
    assert client.post(f"/notes/api/{pid}/pages", json={}).status_code == 401
    assert client.get("/notes").status_code == 302


def test_notebook_pages_text_and_sketch(app):
    pid = "tifr-gs-2025-math-a1"
    c = notebook_user(app, "notes@test.com")

    created = c.post(f"/notes/api/{pid}/pages", json={})
    assert created.status_code == 201
    pg = created.get_json()["page"]
    assert pg["title"] == "Page 1" and pg["images"] == []

    sketch = {"h": 500, "strokes": [{"c": "blue", "w": 3, "p": [10, 10, 50.4, 60, 2000, -5]},
                                    {"c": "nope", "w": 99, "p": [5, 5]}]}
    resp = c.patch(f"/notes/api/pages/{pg['id']}",
                   json={"title": "  Try   induction ", "body": "Let $n=1$.", "sketch": sketch})
    assert resp.status_code == 200 and resp.get_json()["saved"]

    pages = c.get(f"/notes/api/{pid}").get_json()["pages"]
    assert len(pages) == 1
    saved = pages[0]
    assert saved["title"] == "Try induction" and saved["body"] == "Let $n=1$."
    # Coordinates keep a tenth and are clamped to the canvas; unknown colours become ink, widths are capped.
    assert saved["sketch"]["strokes"] == [{"c": "blue", "w": 3, "p": [10, 10, 50.4, 60, 1000, 0]},
                                          {"c": "ink", "w": 40, "p": [5, 5]}]

    # Bad payloads are refused and change nothing.
    for bad in ({"sketch": {"strokes": [{"p": [1, 2, 3]}]}}, {"sketch": {"strokes": [{"p": [1, float("nan")]}]}},
                {"body": 5}, {"body": "x" * 100_001}, [1, 2]):
        assert c.patch(f"/notes/api/pages/{pg['id']}", json=bad).status_code == 400
    assert c.get(f"/notes/api/{pid}").get_json()["pages"][0]["body"] == "Let $n=1$."

    # The Solve page carries the pages; the Notebook screen and print view list them.
    assert "Try induction" in html(c.get(f"/problem/{pid}"))
    index = html(c.get("/notes"))
    assert "1 page" in index and "Sketch" in index and f"/problem/{pid}" in index
    printed = html(c.get(f"/notes/print?problem={pid}"))
    assert "Try induction" in printed and "<svg" in printed and 'stroke="#2f5bd3"' in printed

    assert c.post("/notes/api/no-such-problem/pages", json={}).status_code == 404


def test_notebook_is_private(app):
    pid = "tifr-gs-2025-math-a1"
    owner, other = notebook_user(app, "owner@test.com"), notebook_user(app, "other@test.com")
    pg = owner.post(f"/notes/api/{pid}/pages", json={}).get_json()["page"]
    owner.patch(f"/notes/api/pages/{pg['id']}", json={"body": "secret working"})
    img = owner.post(f"/notes/api/pages/{pg['id']}/images",
                     data={"image": (io.BytesIO(PNG_1PX), "a.png")}).get_json()["image"]

    assert other.patch(f"/notes/api/pages/{pg['id']}", json={"body": "hi"}).status_code == 404
    assert other.delete(f"/notes/api/pages/{pg['id']}").status_code == 404
    assert other.get(img["url"]).status_code == 404
    assert other.delete(f"/notes/api/images/{img['id']}").status_code == 404
    assert other.get(f"/notes/api/{pid}").get_json()["pages"] == []
    assert "secret working" not in html(other.get(f"/problem/{pid}"))
    assert "secret working" not in html(other.get("/notes/print"))


def test_notebook_images(app):
    pid = "tifr-gs-2025-math-a1"
    c = notebook_user(app, "img@test.com")
    pg = c.post(f"/notes/api/{pid}/pages", json={}).get_json()["page"]
    url = f"/notes/api/pages/{pg['id']}/images"

    assert c.post(url, data={"image": (io.BytesIO(b"<svg></svg>"), "x.svg")}).status_code == 400
    resp = c.post(url, data={"image": (io.BytesIO(PNG_1PX), "a.png")})
    assert resp.status_code == 201
    img = resp.get_json()["image"]
    files = list(Path(app.config["NOTES_DIR"]).rglob("*.png"))
    assert len(files) == 1 and files[0].read_bytes() == PNG_1PX

    served = c.get(img["url"])
    assert served.status_code == 200 and served.data == PNG_1PX and served.mimetype == "image/png"
    assert "private" in served.headers["Cache-Control"]
    assert c.get(f"/notes/api/{pid}").get_json()["pages"][0]["images"][0]["id"] == img["id"]

    assert c.delete(f"/notes/api/images/{img['id']}").status_code == 200
    assert not files[0].exists()

    # Deleting a page removes its image files too.
    c.post(url, data={"image": (io.BytesIO(PNG_1PX), "b.png")})
    assert len(list(Path(app.config["NOTES_DIR"]).rglob("*.png"))) == 1
    assert c.delete(f"/notes/api/pages/{pg['id']}").status_code == 200
    assert list(Path(app.config["NOTES_DIR"]).rglob("*.png")) == []
    assert c.get(f"/notes/api/{pid}").get_json()["pages"] == []


def test_notebook_page_limit(app, monkeypatch):
    from app import notes
    monkeypatch.setattr(notes, "MAX_PAGES_PER_PROBLEM", 2)
    pid = "tifr-gs-2025-math-a1"
    c = notebook_user(app, "limit@test.com")
    assert c.post(f"/notes/api/{pid}/pages", json={}).status_code == 201
    assert c.post(f"/notes/api/{pid}/pages", json={"title": "Second"}).get_json()["page"]["title"] == "Second"
    assert c.post(f"/notes/api/{pid}/pages", json={}).status_code == 409


def notebook_state(page):
    return json.loads(re.search(r'id="notebook-state">(.*?)</script>', page, re.S).group(1))


def test_running_notes(app):
    a1, b1 = "tifr-gs-2025-math-a1", "tifr-gs-2025-math-b1"
    assert app.test_client().post("/notes/api/running/pages", json={}).status_code == 401
    c = notebook_user(app, "running@test.com")

    created = c.post("/notes/api/running/pages", json={"from": a1})
    assert created.status_code == 201
    note = created.get_json()["page"]
    assert note["title"] == "Note 1" and note["from"]["id"] == a1 and note["from"]["url"] == f"/problem/{a1}"
    sketch = {"h": 500, "strokes": [{"c": "red", "w": 3, "p": [10, 10, 80, 80]}]}
    assert c.patch(f"/notes/api/pages/{note['id']}", json={
        "title": "Sylow theorems", "body": "$n_p \\equiv 1 \\pmod p$", "sketch": sketch}).status_code == 200
    # An unknown starting problem is dropped rather than refused.
    assert c.post("/notes/api/running/pages", json={"from": "no-such"}).get_json()["page"]["from"] is None

    listed = c.get("/notes/api/running").get_json()["pages"]
    assert [p["title"] for p in listed] == ["Sylow theorems", "Note 2"]
    assert c.get(f"/notes/api/{a1}").get_json()["pages"] == []        # not one of the problem's pages

    # Every problem's notebook carries them, beside that problem's own pages.
    state = notebook_state(html(c.get(f"/problem/{b1}")))
    assert state["pid"] == b1 and state["pages"] == []
    assert [p["title"] for p in state["running"]["pages"]] == ["Sylow theorems", "Note 2"]
    assert state["running"]["createUrl"] == "/notes/api/running/pages"

    # The Notebook screen embeds them; with nothing else there, the problem sections stay empty.
    index = html(c.get("/notes"))
    assert "notebook-embedded" in index and "Nothing here yet" in index
    state = notebook_state(index)
    assert "pages" not in state and len(state["running"]["pages"]) == 2

    printed = html(c.get("/notes/print?source=running"))
    assert "Sylow theorems" in printed and 'stroke="#b3261e"' in printed and "2 notes" in printed
    assert "Running notes" in printed

    other = notebook_user(app, "running-other@test.com")
    assert other.get("/notes/api/running").get_json()["pages"] == []
    assert other.patch(f"/notes/api/pages/{note['id']}", json={"body": "x"}).status_code == 404
    assert "Sylow" not in html(other.get("/notes/print?source=running"))


def test_running_notes_limit(app, monkeypatch):
    from app import notes
    monkeypatch.setattr(notes, "MAX_RUNNING_NOTES", 1)
    c = notebook_user(app, "running-limit@test.com")
    assert c.post("/notes/api/running/pages", json={}).status_code == 201
    assert c.post("/notes/api/running/pages", json={}).status_code == 409


def test_latex_export_text_and_maths():
    from app.latex_export import body_to_latex, math_ok
    # Maths passes through; the text around it is escaped; each line is its own paragraph.
    assert body_to_latex("Let **x** ≥ 0 & 50% of #cases_1:\n$x^2 \\ge 0$ ~") == (
        "Let \\textbf{x} \\ensuremath{\\ge} 0 \\& 50\\% of \\#cases\\_1:\n\n$x^2 \\ge 0$ \\textasciitilde{}")
    # A display joins the paragraph around it; % can't comment out the closing $.
    assert body_to_latex("so\n\n$$\\sum_n a_n$$\n\nthus $50%$") == "so\n\\[\n\\sum_n a_n\n\\]\nthus $50\\%$"
    # Environments that make their own display aren't wrapped in \[ \].
    assert body_to_latex("$$\\begin{align} a&=b \\end{align}$$") == "\\begin{align} a&=b \\end{align}"
    # A formula that would break the document is kept as typed text instead.
    assert body_to_latex("bad $\\frac{1}{2$ here") == "bad \\texttt{\\textbackslash{}frac\\{1\\}\\{2} here"
    assert not math_ok("\\left( x") and math_ok("\\leftarrow x") and not math_ok("}{")
    assert body_to_latex("tick ✓ 🙂") == "tick \\ensuremath{\\checkmark} ?"


def test_latex_export_notes_written_in_latex():
    from app.latex_export import document, is_latex_source, source_to_latex
    body = ("\\section{Spectral theorem}\n\\textbf{Normal:} $TT^* = T^*T$.\n"
            "\\begin{itemize}\n\\item one\n\\end{itemize}\n\\begin{trap}\n\\textbf{Trap.} 50% off\n\\end{trap}\n"
            "\\begin{lemma}\nx\n\\end{lemma}")
    assert is_latex_source(body) and not is_latex_source("plain $\\alpha$ text")
    tex = document([{"title": "LA", "body": body, "sketch": {}, "images": 0, "source": None}])
    # Passed through, not escaped; headings sit under the note's own \section.
    assert "\\subsection{Spectral theorem}" in tex and "\\textbf{Normal:} $TT^* = T^*T$." in tex
    assert "\\begin{itemize}\n\\item one\n\\end{itemize}" in tex and "textbackslash" not in tex
    # Environments LaTeX lacks get definitions; standard ones don't.
    assert "\\newenvironment{trap}{\\begin{quote}}{\\end{quote}}" in tex
    assert "\\theoremstyle{plain}\\ifcsname lemma\\endcsname\\else\\newtheorem{lemma}{Lemma}\\fi" in tex
    assert "newenvironment{itemize}" not in tex

    # A pasted document: its preamble joins ours, minus packages already loaded (they would clash).
    pasted = ("\\documentclass{article}\n\\usepackage[margin=1in]{geometry}\n\\usepackage{amsmath,hyperref}\n"
              "\\newenvironment{trap}{}{}\n\\begin{document}\n\\begin{trap}x\\end{trap}\n\\end{document}")
    tex = document([{"title": "P", "body": pasted, "sketch": {}, "images": 0, "source": None}])
    assert tex.count("\\documentclass") == 1 and tex.count("\\begin{document}") == 1
    assert "\\usepackage{hyperref}" in tex and "margin=1in" not in tex
    assert "\\newenvironment{trap}{}{}" in tex and "newenvironment{trap}{\\begin{quote}" not in tex

    # Unbalanced LaTeX can't be passed through safely: the note falls back to escaped text.
    assert source_to_latex("\\textbf{open") is None
    assert "\\textbackslash{}textbf\\{open" in document([{"title": "B", "body": "\\textbf{open", "images": 0}])


def test_latex_export_sketch():
    from app import latex_export, notes
    assert latex_export.INK_HEX == {k: v[1:].upper() for k, v in notes.INKS.items()}
    assert latex_export.SKETCH_WIDTH == notes.SKETCH_WIDTH
    tikz = latex_export.sketch_tikz({"h": 600, "strokes": [{"c": "blue", "w": 3, "p": [100, 200, 150, 210, 200, 260]},
                                                           {"c": "red", "w": 4, "p": [50, 50]}]})
    assert "\\useasboundingbox (0,26) rectangle (1000,283);" in tikz          # cropped to the ink
    assert "\\draw[nbblue, line width=3\\nbunit] (100,200) .. controls (133.3,206.7) and (158.3,218.3) .. (175,235)" in tikz
    assert "\\fill[nbred] (50,50) circle[radius=2\\nbunit];" in tikz
    tall = latex_export.sketch_tikz({"h": 6000, "strokes": [{"c": "ink", "w": 2, "p": [0, 0, 10, 5000]}]})
    assert "scale=0.269" in tall                                              # fits on one page
    assert latex_export.sketch_tikz({"strokes": []}) == ""


def test_running_notes_latex_download(app):
    assert app.test_client().get("/notes/running.tex").status_code == 302
    c = notebook_user(app, "tex@test.com")
    first = c.post("/notes/api/running/pages", json={"from": "tifr-gs-2025-math-a1"}).get_json()["page"]
    c.patch(f"/notes/api/pages/{first['id']}", json={
        "title": "Cauchy–Schwarz", "body": "$$|\\langle u,v\\rangle| \\le \\|u\\|\\|v\\|$$",
        "sketch": {"h": 600, "strokes": [{"c": "ink", "w": 3, "p": [10, 10, 90, 90]}]}})
    c.post(f"/notes/api/pages/{first['id']}/images", data={"image": (io.BytesIO(PNG_1PX), "a.png")})
    second = c.post("/notes/api/running/pages", json={"title": "Fermat"}).get_json()["page"]

    resp = c.get("/notes/running.tex")
    assert resp.status_code == 200 and resp.mimetype == "application/x-tex"
    assert resp.headers["Content-Disposition"] == 'attachment; filename="running-notes.tex"'
    tex = resp.get_data(as_text=True)
    assert tex.count("\\begin{document}") == 1 and tex.rstrip().endswith("\\end{document}")
    assert "\\section{Cauchy–Schwarz}" in tex and "\\section{Fermat}" in tex
    assert "\\[\n|\\langle u,v\\rangle| \\le \\|u\\|\\|v\\|\n\\]" in tex
    assert "\\begin{tikzpicture}" in tex and "% 1 pasted image left out here." in tex
    assert "From TIFR GS Mathematics 2025" in tex

    one = c.get(f"/notes/running.tex?id={second['id']}")
    assert one.headers["Content-Disposition"] == 'attachment; filename="fermat.tex"'
    assert "Fermat" in one.get_data(as_text=True) and "Cauchy" not in one.get_data(as_text=True)

    other = notebook_user(app, "tex-other@test.com")
    leaked = other.get(f"/notes/running.tex?id={first['id']}").get_data(as_text=True)
    assert "Cauchy" not in leaked and "No running notes yet." in leaked

    # Overleaf: a page that posts the same document to Overleaf's snippet endpoint.
    page = html(c.get(f"/notes/running/overleaf?id={second['id']}"))
    assert 'action="https://www.overleaf.com/docs"' in page and 'name="snip_name" value="fermat.tex"' in page
    assert "\\section{Fermat}" in page and 'name="engine" value="pdflatex"' in page
    assert app.test_client().get("/notes/running/overleaf").status_code == 302

    # The links are on Solve (shown with the running notes) and the Notebook screen; the script
    # points them at the note on screen.
    solve = html(c.get("/problem/tifr-gs-2025-math-a1"))
    assert 'id="nb-tex"' in solve and 'id="nb-overleaf"' in solve
    assert 'id="nb-tex"' in html(c.get("/notes")) and 'id="nb-overleaf"' in html(c.get("/notes"))
    printed = html(c.get("/notes/print?source=running"))
    assert "Download LaTeX" in printed and "Open in Overleaf" in printed

    # Printing one note: its title heads the page and the exports there are that note's.
    one = html(c.get(f"/notes/print?source=running&note={second['id']}"))
    assert "<h1>Fermat</h1>" in one and "Cauchy" not in one and "All running notes" in one
    assert f"/notes/running.tex?id={second['id']}" in one and f"/notes/running/overleaf?id={second['id']}" in one
    assert "Cauchy" not in html(other.get(f"/notes/print?source=running&note={first['id']}"))


def test_print_view_shows_options_and_highlights_the_choice(app):
    mcq, tf = "tifr-gs-2025-math-a1", "tifr-gs-2025-math-b1"
    c = notebook_user(app, "print@test.com")
    for pid in (mcq, tf):
        c.post(f"/notes/api/{pid}/pages", json={})

    page = html(c.get(f"/notes/print?problem={mcq}"))
    assert page.count('class="option ') == 4 and "Your answer" not in page    # options shown, nothing chosen yet

    c.post(f"/problem/{mcq}", data={"choice": "2"})
    c.post(f"/problem/{tf}", data={"choice": "1"})
    page = html(c.get(f"/notes/print?problem={mcq}"))
    assert page.count("option chosen") == 1 and page.count("Your answer") == 1
    assert re.search(r'option chosen">\s*<span class="option-letter">c</span>', page)

    both = html(c.get("/notes/print"))                      # a True/False question shows T and F
    assert both.count("option chosen") == 2
    assert re.search(r'option chosen">\s*<span class="option-letter">F</span>', both)


def test_solve_page_has_eraser_icon(app):
    page = html(notebook_user(app, "eraser@test.com").get("/problem/tifr-gs-2025-math-a1"))
    assert 'data-nb-tool="eraser"' in page and '<svg class="icon"' in page
    assert 'data-nb-tool="select"' in page and 'id="nb-sel-delete"' in page       # lasso selection tool
    assert 'id="nb-snap"' in page                                                  # snap-to-shape toggle


# ---------------------------------------------------------------- settings

def test_settings_theme_for_visitors_and_accounts(app):
    c = app.test_client()
    page = html(c.get("/settings"))
    assert "Match my device" in page and "data-theme" not in page.split("<head>")[0]

    assert c.post("/settings", data={"theme": "light", "notebook_mode": "sketch",
                                     "notebook_open": "closed"}).status_code == 302
    assert '<html lang="en" data-theme="light">' in html(c.get("/"))

    # Unknown values fall back to the defaults.
    c.post("/settings", data={"theme": "neon", "notebook_mode": "x"})
    assert '<html lang="en">' in html(c.get("/"))

    # Settings chosen while logged out carry over to a new account, then live on the account.
    c.post("/settings", data={"theme": "dark"})
    assert c.post("/auth/signup", data={"email": "set@test.com", "password": "password123"}).status_code == 302
    with app.app_context():
        conn = db.get_db()
        row = db.decode("user", conn.execute("SELECT * FROM user WHERE email = 'set@test.com'").fetchone())
        assert row["settings"]["theme"] == "dark"
    c.post("/settings", data={"theme": "light", "notebook_mode": "sketch", "notebook_open": "open"})
    c.post("/auth/logout")
    assert 'data-theme="light"' in html(c.get("/"))    # this browser keeps the latest choice after logout
    c.post("/settings", data={"theme": "system"})       # logged out: changes only this browser
    c.post("/auth/login", data={"email": "set@test.com", "password": "password123"})
    assert 'data-theme="light"' in html(c.get("/"))


def test_notebook_preferences_reach_the_solve_page(app):
    c = notebook_user(app, "prefs@test.com")
    c.post("/settings", data={"theme": "system", "notebook_mode": "sketch", "notebook_open": "open"})
    page = html(c.get("/problem/tifr-gs-2025-math-a1"))
    state = json.loads(re.search(r'id="notebook-state">(.*?)</script>', page, re.S).group(1))
    assert state["prefs"] == {"open": "open", "mode": "sketch", "runningMode": "write"}

    # Running notes have their own default, set apart from the problem pages'.
    assert "Running notes open on" in html(c.get("/settings"))
    c.post("/settings", data={"theme": "system", "notebook_mode": "write", "running_mode": "sketch",
                              "notebook_open": "open"})
    page = html(c.get("/notes"))
    state = json.loads(re.search(r'id="notebook-state">(.*?)</script>', page, re.S).group(1))
    assert state["prefs"] == {"open": "open", "mode": "write", "runningMode": "sketch"}


# ---------------------------------------------------------------- notebook: recent, filters, selection

def test_notebook_lists_recent_attempts(app):
    c = notebook_user(app, "recent@test.com")
    c.post("/problem/tifr-gs-2025-math-a1", data={"choice": "0"})        # correct
    c.post("/problem/tifr-gs-2025-math-b1", data={"choice": "0"})        # T, but the key says F
    page = html(c.get("/notes"))
    assert "Recently attempted" in page
    assert page.index("tifr-gs-2025-math-b1") < page.index("tifr-gs-2025-math-a1")   # newest first
    assert "Correct" in page and "Not correct" in page
    assert 'name="id" value="tifr-gs-2025-math-a1"' in page and "Download PDF" in page

    with app.app_context():
        conn = db.get_db()
        topic = db.get(conn, "problem", "tifr-gs-2025-math-a1")["topic_ids"][0]
        other = next(t for t in db.get(conn, "problem", "tifr-gs-2025-math-b1")["topic_ids"])
    filtered = html(c.get(f"/notes?topic={topic}"))
    assert "tifr-gs-2025-math-a1" in filtered
    if not any(t == topic or t.startswith(topic + "/") for t in [other]):
        assert "tifr-gs-2025-math-b1" not in filtered


def test_notebook_includes_mock_answers(app):
    c = notebook_user(app, "mock-recent@test.com")
    start = c.post("/mock/start", data={"paper_id": "tifr-gs-2025-math"})
    mid = start.headers["Location"].rsplit("/", 1)[-1]
    c.post(f"/mock/{mid}/submit", json={"responses": {"tifr-gs-2025-math-a2": [0]}, "times": {}, "flags": {}})
    page = html(c.get("/notes"))
    assert "tifr-gs-2025-math-a2" in page and ">Mock<" in page


def test_print_filters_and_selection(app):
    c = notebook_user(app, "printsel@test.com")
    c.post("/problem/tifr-gs-2025-math-a1", data={"choice": "0"})        # attempted, no notes
    c.post("/notes/api/tifr-gs-2026-math-a1/pages", json={})             # notes, not attempted

    notes_only = html(c.get("/notes/print"))                             # default: problems with notes
    assert "TIFR GS 2026" in notes_only or "2026" in notes_only
    assert "tifr-gs-2025-math-a1" not in notes_only and "2025 · A1" not in notes_only

    attempted = html(c.get("/notes/print?source=attempted"))
    assert "2025 · A1" in attempted and "2026 · A1" not in attempted
    both = html(c.get("/notes/print?source=both&paper=tifr-gs-2026-math"))
    assert "2026 · A1" in both and "2025 · A1" not in both
    assert 'name="topic"' in both and 'name="source"' in both            # filters shown on the print page

    with app.app_context():
        topic = db.get(db.get_db(), "problem", "tifr-gs-2025-math-a1")["topic_ids"][0]
    by_topic = html(c.get(f"/notes/print?source=both&topic={topic}"))
    assert "2025 · A1" in by_topic
    two_papers = html(c.get("/notes/print?source=both&paper=tifr-gs-2025-math&paper=tifr-gs-2026-math"))
    assert "2025 · A1" in two_papers and "2026 · A1" in two_papers

    # Ticked problems, deduplicated; a held-back question is never printed; Download opens the dialog.
    picked = html(c.get("/notes/print?id=tifr-gs-2025-math-a1&id=tifr-gs-2025-math-a1"
                        "&id=tifr-gs-2025-math-a3&id=held-test-2030-a1&autoprint=1"))
    assert picked.count('class="print-problem"') == 2
    assert "Which group is cyclic" not in picked
    assert "window.print()" in picked and "Choose with filters instead" in picked

    questions_only = html(c.get("/notes/print?id=tifr-gs-2026-math-a1&show=questions"))
    assert 'class="print-note"' not in questions_only and 'class="statement"' in questions_only
    notes_view = html(c.get("/notes/print?id=tifr-gs-2026-math-a1&id=tifr-gs-2025-math-a1&show=notes"))
    assert notes_view.count('class="print-problem"') == 1 and 'class="statement"' not in notes_view


# ---------------------------------------------------------------- bookmarks

def test_bookmarks_need_login(client):
    pid = "tifr-gs-2025-math-a1"
    page = html(client.get(f"/problem/{pid}"))
    assert 'id="bm-toggle"' not in page and "Log in to bookmark" in page
    assert client.put(f"/bookmarks/api/{pid}", json={}).status_code == 401
    assert client.delete(f"/bookmarks/api/{pid}").status_code == 401
    assert client.get("/bookmarks").status_code == 302


def test_bookmark_with_and_without_note(app):
    c = notebook_user(app, "bm@test.com")
    a1, a2 = "tifr-gs-2025-math-a1", "tifr-gs-2025-math-a2"
    assert "bm-toggle on" not in html(c.get(f"/problem/{a1}"))

    # No note: bookmarking alone is enough.
    assert c.put(f"/bookmarks/api/{a1}").get_json() == {"bookmarked": True, "note": ""}
    assert c.put(f"/bookmarks/api/{a2}", json={"note": "  revisit after compactness \n"}).get_json()["note"] \
        == "revisit after compactness"
    page = html(c.get(f"/problem/{a2}"))
    assert "bm-toggle on" in page and "revisit after compactness" in page

    # Bookmarking again without a note keeps the note; an empty note clears it.
    assert c.put(f"/bookmarks/api/{a2}", json={}).get_json()["note"] == "revisit after compactness"
    assert c.put(f"/bookmarks/api/{a2}", json={"note": ""}).get_json()["note"] == ""

    listing = html(c.get("/bookmarks"))
    assert a1 in listing and a2 in listing
    assert c.delete(f"/bookmarks/api/{a1}").get_json()["bookmarked"] is False
    assert a1 not in html(c.get("/bookmarks"))


def test_bookmark_validation(app, monkeypatch):
    from app import bookmarks
    c = notebook_user(app, "bm-bad@test.com")
    pid = "tifr-gs-2025-math-a1"
    assert c.put(f"/bookmarks/api/{pid}", json={"note": 5}).status_code == 400
    assert c.put(f"/bookmarks/api/{pid}", json=["x"]).status_code == 400
    assert c.put(f"/bookmarks/api/{pid}", json={"note": "x" * (bookmarks.MAX_NOTE + 1)}).status_code == 400
    assert c.put("/bookmarks/api/no-such-problem").status_code == 404
    assert f"/problem/{pid}" not in html(c.get("/bookmarks"))


def test_bookmarks_are_private_and_filter_browse(app):
    owner, other = notebook_user(app, "bm-owner@test.com"), notebook_user(app, "bm-other@test.com")
    a1, a2 = "tifr-gs-2025-math-a1", "tifr-gs-2025-math-a2"
    owner.put(f"/bookmarks/api/{a1}", json={"note": "secret reminder"})
    assert "secret reminder" not in html(other.get("/bookmarks"))
    assert "bm-toggle on" not in html(other.get(f"/problem/{a1}"))
    other.delete(f"/bookmarks/api/{a1}")        # deleting someone else's bookmark does nothing
    assert "secret reminder" in html(owner.get("/bookmarks"))

    only = html(owner.get("/browse?bookmarked=1"))
    assert f"/problem/{a1}" in only and f"/problem/{a2}" not in only and "★ Bookmarked" in only
    assert f"/problem/{a1}" not in html(other.get("/browse?bookmarked=1"))


# ---------------------------------------------------------------- GATE-style papers: aptitude, NAT ranges, PDF debris

# What a GATE paper extracted from the PDF looks like: headings that spell out the section
# name, page footers and "Carry TWO marks" banners, stray lines from neighbouring questions,
# empty options (figures), NAT answers as ranges and MSQ answers as lists.
GATE_QUIRKY = """---
id: gate-quirky-2022
exam: GATE
year: 2022
subject: Mathematics
title: GATE Quirky 2022
duration_min: 180
default_status: needs_review
default_note: Extracted from the official question paper.
sections:
  A: {name: General Aptitude (GA), type: MCQ}
  B: {name: Mathematics (MA), type: MCQ}
scoring_rules:
  verified: false
  by_section:
    A: {correct: 1, wrong: 0, blank: 0}
    B: {correct: 1, wrong: 0, blank: 0}
---

## General Aptitude (GA)
### 5
answer: c
type: MCQ
topics: gate/2022/general-aptitude
note: Official key type=MCQ; section=GA; marks=1; key=C.

What is the probability that the disc DOES NOT retain the same views?
Front View                Rear View
- (a) 0
- (b)
- (c)
- (d) 1
Q. 6 – Q. 10 Carry TWO marks each.


### 6
answer: a
type: MCQ
topics: gate/2022/general-aptitude

Which inference follows from the passage?
- (a) Humans act from group identification
- (b) Humans act from guilt
There are two identical dice with a single letter on each of the faces. The


## Mathematics (MA)
### 11
answer: d
type: MCQ
topics: gate/2022/mathematics

Which of the following statements is TRUE?
- (a) first
- (b) second
- (c) third
- (d) fourth
MA                                                                   Page 12 of 66


### 23
answer: b
type: MCQ
topics: gate/2022/mathematics

Which statement about p is TRUE?
- (a) open but not closed
- (b) closed but not open
MA                                                                 Page 24 of 66
Y


### 25
answer: b, c, d
type: MSQ
topics: gate/2022/mathematics

Which statements are TRUE?
- (a) one
- (b) two
- (c) three
- (d) four
MA                                                                  Page 26 of 66


### 26
answer: 30 to 30
type: NAT
topics: gate/2022/mathematics

The number of non-isomorphic abelian groups of order 22 .33 .54 is               .
MA                                                                          Page 27 of 66


### 28
answer: 0.55 to 0.59
type: NAT
topics: gate/2022/mathematics

The radius of convergence is               (round off to TWO decimal places).
MA                                                            Page 29 of 66
Q.36 – Q.65 Carry TWO marks each.


### 52
answer: c, d
type: MSQ
topics: gate/2022/mathematics

Which of the following are TRUE?
- (a) a
- (b) b
r
- (c) c
- (d) d
MA                                                                                   Page 53 of 66
"""

# The same kind of paper, clean and published, for the browse and mock tests.
GATE_LIVE = """---
id: gate-live-2022
exam: GATE
year: 2022
subject: Mathematics
title: GATE Live 2022
duration_min: 180
default_status: published
sections:
  A: {name: General Aptitude (GA), type: MCQ}
  B: {name: Mathematics (MA), type: MCQ}
scoring_rules:
  verified: false
  by_section:
    A: {correct: 1, wrong: 0, blank: 0}
    B: {correct: 1, wrong: 0, blank: 0}
---

## General Aptitude (GA)
### 1
answer: d
topics: gate/2022/general-aptitude

Fill in the blanks: an injury to your _____ may take longer to _____.
- (a) heel / heel
- (b) heal / heel
- (c) heal / heal
- (d) heel / heal

### 2
answer: a
topics: gate/2022/general-aptitude

How many minutes are there in two hours?
- (a) 120
- (b) 100

### 3
answer: b
topics: gate/2022/general-aptitude

Pick the odd one out.
- (a) cat
- (b) table
- (c) dog

## Mathematics (MA)
### 11
answer: b
topics: algebra/groups

Which group is cyclic?
- (a) $S_3$
- (b) $\\mathbb{Z}/6\\mathbb{Z}$

### 12
answer: a, c
type: MSQ
topics: algebra/groups

Which of these are prime?
- (a) 2
- (b) 4
- (c) 7

### 13
answer: 0.55 to 0.59
type: NAT
topics: real-analysis/sequences-series

The radius of convergence is (round off to TWO decimal places).

### 14
answer: 6 to 6
type: NAT
topics: algebra/groups

The number of subgroups of a cyclic group of order 12 is .
"""


@pytest.fixture()
def gate(app):
    """A client for an app whose papers folder also holds the clean GATE paper."""
    (Path(app.config["PAPERS_DIR"]) / "gate-live.md").write_text(GATE_LIVE, encoding="utf-8")
    c = app.test_client()
    c.get("/")
    return c


def test_gate_paper_quirks_parse():
    paper, problems = parse_paper_md(GATE_QUIRKY)
    by_id = {p["id"]: p for p in problems}
    assert sorted(by_id) == ["gate-quirky-2022-a5", "gate-quirky-2022-a6", "gate-quirky-2022-b11",
                             "gate-quirky-2022-b23", "gate-quirky-2022-b25", "gate-quirky-2022-b26",
                             "gate-quirky-2022-b28", "gate-quirky-2022-b52"]

    # Headings spelled as section names; only the General Aptitude section is aptitude.
    assert {p["id"]: p["aptitude"] for p in problems if p["source"]["section"] == "A"} == {
        "gate-quirky-2022-a5": 1, "gate-quirky-2022-a6": 1}
    assert not any(p["aptitude"] for p in problems if p["source"]["section"] == "B")

    # Page footers and "Carry TWO marks" banners disappear everywhere.
    for p in problems:
        text = p["statement_latex"] + " ".join(p["options"])
        assert "Page" not in text and "Carry" not in text

    # Empty options (figures) are kept as empty options, with or without a trailing space.
    a5 = by_id["gate-quirky-2022-a5"]
    assert a5["options"] == ["0", "", "", "1"]
    assert len(a5["review_notes"]) == 2         # the paper's note and the question's own: nothing stray

    # Stray lines after the options leave the question and go into a review note instead.
    a6, b23, b52 = (by_id[f"gate-quirky-2022-{k}"] for k in ("a6", "b23", "b52"))
    assert a6["options"] == ["Humans act from group identification", "Humans act from guilt"]
    assert "two identical dice" in a6["review_notes"][-1] and "dice" not in a6["statement_latex"]
    assert "Y" in b23["review_notes"][-1]
    assert b52["options"] == ["a", "b", "c", "d"] and "r" in b52["review_notes"][-1]

    # MSQ lists and NAT ranges.
    assert by_id["gate-quirky-2022-b25"]["answer"] == [1, 2, 3]
    b26, b28 = by_id["gate-quirky-2022-b26"], by_id["gate-quirky-2022-b28"]
    assert (b26["answer"], b26["tolerance"]) == ([30.0], 0.0)
    assert (b28["answer"], b28["tolerance"]) == ([0.57], 0.02)


def test_stray_text_is_an_error_once_published():
    published = GATE_QUIRKY.replace("default_status: needs_review", "default_status: published")
    with pytest.raises(Exception, match="text after options"):
        parse_paper_md(published)


def test_nat_range_must_make_sense():
    base = GATE_QUIRKY.replace("answer: 0.55 to 0.59", "{}")
    for bad, message in [("answer: 0.59 to 0.55", "backwards"), ("answer: a to b", "two numbers")]:
        with pytest.raises(Exception, match=message):
            parse_paper_md(base.replace("{}", bad))
    with pytest.raises(Exception, match="either an answer range or a tolerance"):
        parse_paper_md(base.replace("{}", "answer: 1 to 2\ntolerance: 0.1"))


def test_gate_paper_imports_and_reports_ok(app):
    (Path(app.config["PAPERS_DIR"]) / "gate-quirky.md").write_text(GATE_QUIRKY, encoding="utf-8")
    c = app.test_client()
    c.get("/")
    entry = next(f for f in app.extensions["paper_sync"].report["files"] if f["file"] == "gate-quirky.md")
    assert entry["ok"], entry["error"]
    assert entry["questions"] == 8


def test_browse_keeps_aptitude_apart(gate):
    ga = [f"/problem/gate-live-2022-a{n}" for n in (1, 2, 3)]
    ma = [f"/problem/gate-live-2022-b{n}" for n in (11, 12, 13, 14)]

    subject = html(gate.get("/browse?exam=GATE"))
    assert all(link in subject for link in ma) and not any(link in subject for link in ga)
    assert "General aptitude" in subject and 'class="part-tabs"' in subject

    aptitude = html(gate.get("/browse?part=aptitude"))
    assert all(link in aptitude for link in ga) and not any(link in aptitude for link in ma)
    assert "TIFR" not in aptitude and 'name="part" value="aptitude"' in aptitude
    # The GATE branch is not offered as a topic on either tab.
    for tab in (aptitude, subject):
        assert "General aptitude" not in tab.split('Topic</span>')[1].split("</details>")[0]

    # Previous / next on an aptitude question stay among the aptitude questions.
    page = html(gate.get(ga[1]))
    assert "2 of 3" in page and "part=aptitude" in page
    assert "part=aptitude" not in html(gate.get(ma[0]))


def test_aptitude_topic_links_open_the_aptitude_tab(gate):
    page = html(gate.get("/browse?topic=gate/2022/general-aptitude"))
    assert "/problem/gate-live-2022-a1" in page and 'name="part" value="aptitude"' in page
    page = html(gate.get("/browse?topic=algebra/groups"))
    assert "/problem/gate-live-2022-b11" in page and "/problem/gate-live-2022-a1" not in page


def test_account_menu(app, client):
    def menu(resp):
        return html(resp).split('class="user-menu"')[1].split("</details>")[0]

    def main_nav(resp):
        return html(resp).split("<nav>")[1].split("</nav>")[0]

    # Logged out: Log in / Sign up in the header (in the menu on phones), Review and Settings in the menu, no account pages.
    out = client.get("/")
    assert "Log in" in html(out) and "Sign up" in html(out)
    assert "Review questions" in menu(out) and "Settings" in menu(out)
    assert "Profile" not in menu(out) and "My bookmarks" not in menu(out) and "Log out" not in menu(out)
    assert "Log in" in menu(out) and "Sign up" in menu(out)

    c = notebook_user(app, "menu@test.com")
    page = c.get("/")
    assert ">Log in<" not in html(page)
    for item in ("menu@test.com", "Profile", "My bookmarks", "My notebooks", "Review questions", "Settings", "Log out"):
        assert item in menu(page), item
    # The main bar keeps only the two everyday destinations ("Mock exams", shortened to "Mock" on phones).
    assert [w for w in ("Browse", "Mock", "Review", "Bookmarks", "Notebook", "Profile") if w in main_nav(page)]         == ["Browse", "Mock"]


# ---------------------------------------------------------------- question timer

TIMED = "tifr-gs-2025-math-a1"


def timed_user(app, email, limit=0, timer="on"):
    c = notebook_user(app, email)
    assert c.post("/settings", data={"theme": "system", "notebook_mode": "write", "notebook_open": "remember",
                                     "timer": timer, "time_limit": limit}).status_code == 302
    return c


def right_choice(app, pid=TIMED):
    with app.app_context():
        return db.get(db.get_db(), "problem", pid)["answer"][0]


def wrong_choice(app, pid=TIMED):
    with app.app_context():
        p = db.get(db.get_db(), "problem", pid)
        return next(i for i in range(len(p["options"])) if i not in p["answer"])


def test_timer_settings_need_an_account_and_are_clamped(app):
    visitor = app.test_client()
    page = html(visitor.get("/settings"))
    assert "to time your questions" in page and 'name="time_limit"' not in page
    visitor.post("/settings", data={"theme": "dark", "timer": "on", "time_limit": "5"})
    assert "q-timer" not in html(visitor.get(f"/problem/{TIMED}"))      # a visitor never gets the timer

    c = timed_user(app, "timer-set@test.com", limit=5)
    page = html(c.get("/settings"))
    assert 'name="time_limit"' in page and 'value="5"' in page
    for sent, saved in [("500", 180), ("-3", 0), ("abc", 0), ("2.9", 2)]:
        c.post("/settings", data={"theme": "system", "timer": "on", "time_limit": sent})
        assert f'value="{saved}"' in html(c.get("/settings")), sent
    c.post("/settings", data={"theme": "dark"})         # a form without the timer section keeps it
    assert 'name="timer" value="on" class="sr-only" checked' in html(c.get("/settings"))


def test_timer_runs_on_solve_and_blinks_after_the_limit(app):
    off = timed_user(app, "timer-off@test.com", timer="off")
    assert 'id="q-timer"' not in html(off.get(f"/problem/{TIMED}"))

    c = timed_user(app, "timer-on@test.com", limit=5)
    page = html(c.get(f"/problem/{TIMED}"))
    assert 'id="q-timer"' in page and 'data-limit="300"' in page and 'id="q-elapsed"' in page
    assert "question_timer.js" in page
    js = (ROOT / "app" / "static" / "js" / "question_timer.js").read_text(encoding="utf-8")
    assert 'classList.toggle("over"' in js


def test_answer_time_is_recorded_and_averaged(app):
    c = timed_user(app, "timer-avg@test.com", limit=1)
    good, wrong = right_choice(app), wrong_choice(app)
    # The timer only runs until the question is first solved, so the slow answer is a wrong one.
    assert "over your 1:00 limit" in html(c.post(f"/problem/{TIMED}", data={"choice": wrong, "elapsed": "90"}))
    # Missing, nonsense and absurd times are stored as "not timed".
    for bad in ("", "abc", "-5", "0", str(4 * 3600)):
        assert "Time taken" not in html(c.post(f"/problem/{TIMED}", data={"choice": wrong, "elapsed": bad}))
    page = html(c.post(f"/problem/{TIMED}", data={"choice": good, "elapsed": "30.4"}))
    assert "Time taken: 0:30" in page and "over your" not in page

    with app.app_context():
        conn = db.get_db()
        uid = conn.execute("SELECT id FROM user WHERE email = 'timer-avg@test.com'").fetchone()["id"]
        times = [r["time_sec"] for r in conn.execute("SELECT time_sec FROM attempt WHERE user_id = ? ORDER BY id", (uid,))]
        assert times == [90.0] + [None] * 5 + [30.4]
        # One problem, answered in 90s and then 30.4s: it counts once, with its longest time.
        avg, n = analytics.practice_time(conn, uid)
        assert (avg, n) == (90.0, 1)
        topic = db.get(conn, "problem", TIMED)["topic_ids"][0]
        row = {t["topic_id"]: t for t in analytics.topic_insights(conn, uid)}[topic]
        assert row["attempted"] == 7 and row["avg_time_sec"] == 90.0     # untimed answers don't dilute it
        before = {r["topic_id"]: (r["total_time_sec"], r["timed_attempts"]) for r in
                  conn.execute("SELECT * FROM user_topic_stats WHERE user_id = ?", (uid,))}
        analytics.recompute_user_stats(conn, uid)
        after = {r["topic_id"]: (r["total_time_sec"], r["timed_attempts"]) for r in
                 conn.execute("SELECT * FROM user_topic_stats WHERE user_id = ?", (uid,))}
        assert before == after

    profile = html(c.get("/auth/profile"))
    assert "Time per question" in profile and 'class="ring-value">1:30<' in profile


def test_problem_times_take_the_longest_answer():
    answers = [{"problem_id": "a", "time_sec": 40, "at": 1}, {"problem_id": "b", "time_sec": 0, "at": 2},
               {"problem_id": "a", "time_sec": 70, "at": 3}, {"problem_id": "c", "time_sec": 20, "at": 4},
               {"problem_id": "a", "time_sec": 10, "at": 5}]
    assert analytics.problem_times(answers) == [{"problem_id": "a", "time_sec": 70, "at": 1},
                                                {"problem_id": "c", "time_sec": 20, "at": 4}]


def test_timer_does_not_start_on_a_solved_question(app):
    c = timed_user(app, "timer-solved@test.com", limit=5)
    assert 'id="q-timer"' in html(c.get(f"/problem/{TIMED}"))
    html(c.post(f"/problem/{TIMED}", data={"choice": wrong_choice(app), "elapsed": "7"}))
    assert 'id="q-timer"' in html(c.get(f"/problem/{TIMED}"))             # attempted, not solved: still timed
    html(c.post(f"/problem/{TIMED}", data={"choice": right_choice(app), "elapsed": "9"}))
    page = html(c.get(f"/problem/{TIMED}"))
    assert 'id="q-timer"' not in page and 'id="q-elapsed"' not in page and "question_timer.js" not in page
    html(c.post(f"/problem/{TIMED}", data={"choice": right_choice(app), "elapsed": "11"}))   # a re-solve isn't timed
    with app.app_context():
        times = [r["time_sec"] for r in db.get_db().execute("SELECT time_sec FROM attempt ORDER BY id")]
    assert times == [7.0, 9.0, None]


def test_solved_question_shows_its_answer_when_revisited(app):
    c = timed_user(app, "revisit@test.com")
    good = right_choice(app)
    html(c.post(f"/problem/{TIMED}", data={"choice": wrong_choice(app)}))
    assert 'class="verdict' not in html(c.get(f"/problem/{TIMED}"))         # only attempted: still blank
    html(c.post(f"/problem/{TIMED}", data={"choice": good}))
    page = html(c.get(f"/problem/{TIMED}"))
    assert 'class="verdict ok"' in page and "option right" in page and "disabled" in page
    assert "data-answer-form" not in page
    retry = html(c.get(f"/problem/{TIMED}?retry=1"))
    assert "data-answer-form" in retry and 'class="verdict' not in retry


def test_wrong_answer_keeps_the_key_hidden(app):
    c = app.test_client()
    url = f"/problem/{TIMED}"
    c.get(url)          # the first request imports the papers
    wrong = html(c.post(url, data={"choice": wrong_choice(app)}))
    assert "Not quite" in wrong and "Try again" in wrong
    assert wrong.count("option wrong") == 1 and "option right" not in wrong          # only your own choice is marked
    assert '<span class="option-tag">Correct</span>' not in wrong and "Solution sketch" not in wrong
    right = html(c.post(url, data={"choice": right_choice(app)}))
    assert "option right" in right and "Try again" not in right


def test_solved_nat_question_shows_the_typed_value_in_green(gate):
    url = "/problem/gate-live-2022-b13"
    html(gate.post(url, data={"value": "0.7"}))                       # wrong: red while the answer shows
    page = html(gate.get(url))
    assert 'class="right"' not in page and "data-answer-form" in page
    html(gate.post(url, data={"value": "0.57"}))
    page = html(gate.get(url))
    assert 'class="right"' in page and 'value="0.57"' in page and "data-answer-form" not in page


def test_time_is_ignored_when_the_timer_is_off(app):
    c = timed_user(app, "timer-ignored@test.com", timer="off")
    html(c.post(f"/problem/{TIMED}", data={"choice": right_choice(app), "elapsed": "42"}))
    with app.app_context():
        assert db.get_db().execute("SELECT time_sec FROM attempt").fetchone()["time_sec"] is None
    assert "Turn on the question timer" in html(c.get("/auth/profile"))


def test_old_database_gets_timing_columns(tmp_path):
    import sqlite3
    path = tmp_path / "old.db"
    raw = sqlite3.connect(path)
    raw.execute("CREATE TABLE user_topic_stats (user_id INTEGER, topic_id TEXT, attempted INTEGER, "
                "correct INTEGER, weighted_correct REAL, weighted_total REAL, total_time_sec REAL, "
                "recent_attempted REAL, recent_correct REAL, updated_at TEXT)")
    raw.execute("INSERT INTO user_topic_stats VALUES (1, 'a', 4, 2, 2, 4, 40, 4, 2, 'x')")
    raw.execute("INSERT INTO user_topic_stats VALUES (1, 'b', 3, 1, 1, 3, 0, 3, 1, 'x')")
    raw.commit()
    raw.close()
    conn = db.connect(path)
    rows = {r["topic_id"]: r["timed_attempts"] for r in conn.execute("SELECT * FROM user_topic_stats")}
    assert rows == {"a": 4, "b": 0}         # mock-era times count for every attempt; no time, no timed attempts
    assert "time_sec" in {r["name"] for r in conn.execute("PRAGMA table_info(attempt)")}
    conn.close()


def test_no_aptitude_tab_without_aptitude_questions(client):
    assert 'class="part-tabs"' not in html(client.get("/browse"))
    assert "General aptitude" not in html(client.get("/mock"))


def test_aptitude_is_left_out_of_generated_mocks_but_not_replays(app, gate):
    from app import queries
    blueprint = {"id": "t", "title": "T", "duration_min": 30, "exams": ["GATE"],
                 "sections": [{"id": "Q", "name": "Mixed", "type": "any", "count": 20}]}
    with app.app_context():
        conn = db.get_db()
        spec = queries.build_generated(conn, blueprint, seed=1, subject="mathematics")
        ids = [i for s in spec["sections"] for i in s["problem_ids"]]
        assert sorted(ids) == [f"gate-live-2022-b{n}" for n in (11, 12, 13, 14)]

        replay = queries.build_replay(conn, "gate-live-2022")
        assert [(s["id"], len(s["problem_ids"])) for s in replay["sections"]] == [("A", 3), ("B", 4)]
        assert [s["name"] for s in replay["sections"]] == ["General Aptitude (GA)", "Mathematics (MA)"]

    page = html(gate.get("/mock"))
    assert "Includes 3 general-aptitude questions" in page
    assert "only appear when you replay a whole paper" in page


def test_nat_range_is_graded_and_shown(gate):
    url = "/problem/gate-live-2022-b13"
    for value, right in [("0.55", True), ("0.57", True), ("0.59", True), ("0.54", False), ("0.6", False)]:
        page = html(gate.post(url, data={"value": value}))
        assert ("Correct</h2>" in page) == right, value
    # The key shows once it's right; a wrong answer doesn't give it away.
    assert "0.55 to 0.59" not in html(gate.post(url, data={"value": "0.6"}))
    assert "Correct: 0.55 to 0.59" in html(gate.post(url, data={"value": "0.57"}))
    exact = "/problem/gate-live-2022-b14"
    assert "Correct: 6" not in html(gate.post(exact, data={"value": "5"}))
    assert "Correct: 6" in html(gate.post(exact, data={"value": "6"}))


# ---------------------------------------------------------------- community thread

def community_user(app, email, name=None):
    c = app.test_client()
    data = {"email": email, "password": "password123"}
    if name:
        data["name"] = name
    assert c.post("/auth/signup", data=data).status_code == 302
    return c


def test_community_thread_opens_only_after_solving(client, app):
    pid = "tifr-gs-2025-math-a1"                       # answer (a)
    assert "Discussion opens once you've solved" in html(client.get(f"/problem/{pid}"))

    c = community_user(app, "solver@test.com", "Solver")
    assert "Solve this problem to unlock" in html(c.get(f"/problem/{pid}"))
    assert c.post(f"/community/{pid}/answers", data={"body": "early"}).status_code == 403

    c.post(f"/problem/{pid}", data={"choice": "1"})    # wrong: still locked
    assert c.post(f"/community/{pid}/answers", data={"body": "early"}).status_code == 403
    page = html(c.post(f"/problem/{pid}", data={"choice": "0"}))
    assert f'action="/community/{pid}/answers"' in page     # opens with the correct answer

    resp = c.post(f"/community/{pid}/answers", data={"body": "Use $x = 0$."})
    assert resp.status_code == 302 and resp.headers["Location"].endswith("#post-1")
    page = html(c.get(f"/problem/{pid}"))
    assert "Community answers" in page and 'class="math"' in page and "Solver" in page
    assert c.post(f"/community/{pid}/answers", data={"body": "   "}).status_code == 302   # flashed, not saved
    assert html(c.get(f"/problem/{pid}")).count('class="post answer"') == 1


def test_community_solved_in_mock_opens_thread(app):
    c = community_user(app, "mocker@test.com")
    pid = "tifr-gs-2025-math-a1"
    mid = start_mock(c, paper_id="tifr-gs-2025-math")
    assert c.post(f"/community/{pid}/answers", data={"body": "mid-mock"}).status_code == 403
    c.post(f"/mock/{mid}/submit", json={"responses": {pid: [0]}, "times": {pid: 30}, "flags": {}})
    assert c.post(f"/community/{pid}/answers", data={"body": "From the mock"}).status_code == 302


def test_community_votes_comments_and_deletes(app):
    pid = "tifr-gs-2025-math-a1"
    a, b = community_user(app, "a@test.com", "Ann"), community_user(app, "b@test.com", "Ben")
    for c in (a, b):
        c.post(f"/problem/{pid}", data={"choice": "0"})
    a.post(f"/community/{pid}/answers", data={"body": "Ann's answer"})
    b.post(f"/community/{pid}/answers", data={"body": "Ben's answer"})

    as_json = {"Accept": "application/json"}
    assert a.post("/community/post/1/vote", data={"value": "1"}, headers=as_json).status_code == 403   # own answer
    assert b.post("/community/post/1/vote", data={"value": "1"}, headers=as_json).get_json() == {"score": 1, "my_vote": 1}
    assert b.post("/community/post/1/vote", data={"value": "-1"}, headers=as_json).get_json() == {"score": -1, "my_vote": -1}
    assert b.post("/community/post/1/vote", data={"value": "-1"}, headers=as_json).get_json() == {"score": 0, "my_vote": 0}
    a.post("/community/post/2/vote", data={"value": "1"})
    page = html(a.get(f"/problem/{pid}"))
    assert page.index("Ben&#39;s answer") < page.index("Ann&#39;s answer")       # higher score first

    b.post("/community/post/1/comments", data={"body": "Why $n=1$?"})
    assert b.post("/community/post/3/comments", data={"body": "nested"}).status_code == 400   # comments on answers only
    assert b.post("/community/post/3/vote", data={"value": "1"}).status_code == 400

    assert a.post("/community/post/3/edit", data={"body": "hijack"}).status_code == 403
    b.post("/community/post/3/edit", data={"body": "Why does it start at $n=1$?"})
    assert "Why does it start" in html(b.get(f"/problem/{pid}"))

    assert b.post("/community/post/1/delete").status_code == 403
    a.post("/community/post/1/delete")                  # has a comment: stays as a placeholder
    page = html(b.get(f"/problem/{pid}"))
    assert "Answer deleted." in page and "Ann&#39;s answer" not in page and "Why does it start" in page
    b.post("/community/post/2/delete")                  # no comments: gone
    assert "Ben&#39;s answer" not in html(b.get(f"/problem/{pid}"))


def test_community_admin_can_read_and_moderate(app, admin):
    pid = "tifr-gs-2025-math-a1"
    a = community_user(app, "a@test.com")
    a.post(f"/problem/{pid}", data={"choice": "0"})
    a.post(f"/community/{pid}/answers", data={"body": "Spam spam"})
    page = html(admin.get(f"/problem/{pid}"))
    assert "Spam spam" in page and "Post answer" not in page
    assert admin.post("/community/post/1/delete").status_code == 302
    assert "Spam spam" not in html(admin.get(f"/problem/{pid}"))


# ---------------------------------------------------------------- per-subject progress

def test_subject_progress_rings_and_first_vs_latest(app):
    c = community_user(app, "prog@test.com")
    c.post("/settings", data={"timer": "on", "theme": "system", "notebook_mode": "write",
                              "notebook_open": "remember", "time_limit": "0"})
    subject = "linear-algebra"
    with app.app_context():
        probs = [p for p in queries.published(db.get_db()) if p["type"] == "MCQ"
                 and analytics.subjects_of(p) == [subject]][:8]
        assert len(probs) == 8
    # First four wrong and slow, last four right and fast.
    for i, p in enumerate(probs):
        ok = i >= 4
        choice = p["answer"][0] if ok else next(j for j in range(len(p["options"])) if j not in p["answer"])
        c.post(f"/problem/{p['id']}", data={"choice": choice, "elapsed": "100" if ok else "300"})

    with app.app_context():
        conn = db.get_db()
        uid = conn.execute("SELECT id FROM user WHERE email = 'prog@test.com'").fetchone()[0]
        overall, subjects = analytics.subject_progress(conn, uid)
        s = next(s for s in subjects if s["id"] == subject)
        assert (s["answers"], s["solved"], s["correct"]) == (8, 4, 4)
        assert s["rings"]["accuracy"] == pytest.approx(0.5)
        assert s["rings"]["solved"] == pytest.approx(4 / s["total"])
        assert s["avg_time_sec"] == pytest.approx(200)
        assert s["rings"]["speed"] == pytest.approx(min(1, s["budget_sec"] / 200))
        assert s["accuracy_change"] == {"overall": 0.5, "latest": 1.0, "n": 4}
        assert s["time_change"] == {"overall": 200, "latest": 100, "n": 4}
        assert [b["mean"] for b in s["accuracy_series"]] == [0.0, 1.0]
        assert overall["answers"] == 8

    page = html(c.get("/auth/profile"))
    assert "By area" in page and "Linear Algebra" in page and "+50 pts" in page and "1:40 faster" in page


def test_gate_questions_keep_their_topics_but_the_drop_down_hides_them_and_orphans_are_dropped(client, app):
    with conn_for(app) as conn:
        ids = {r["id"] for r in conn.execute("SELECT id FROM topic")}
        gate_q = next(p for p in db.query(conn, "problem") if p["source"]["exam"] == "GATE" and not p["aptitude"])
    assert gate_q["topic_ids"] and any(t.split("/")[0] == "gate" for t in ids)      # still tagged
    page = html(client.get("/browse"))
    assert "Gate" not in page.split("All topics", 1)[1].split("</select>", 1)[0]    # but not listed as a topic

    # A topic made by a paper that no longer uses it disappears on the next sync.
    with conn_for(app) as conn:
        papers.ensure_topics(conn, ["ghost/ephemeral"])
        conn.commit()
        papers.sync_all(conn, app.config["PAPERS_DIR"], app.config["SUBJECTS_FILE"])
        ids = {r["id"] for r in conn.execute("SELECT id FROM topic")}
    assert "ghost" not in ids and "ghost/ephemeral" not in ids and "algebra/groups" in ids


def test_export_web_holds_only_published_questions_and_serves_without_paper_files(client, app, tmp_path):
    import sqlite3
    with conn_for(app) as conn:
        live = {p["id"] for p in queries.published(conn)}
        assert live and conn.execute("SELECT COUNT(*) FROM problem WHERE status != 'published'").fetchone()[0]
        conn.execute("UPDATE problem SET review_notes = '[\"check figure\"]', raw_source = 'raw' WHERE id = ?", (next(iter(live)),))
        conn.commit()
    counts = papers.export_web(db.default_papers_path(app.config["DATABASE"]), tmp_path / "papers_web.db")
    assert counts["problems"] == len(live) and counts["left_out"] > 0
    raw = sqlite3.connect(tmp_path / "papers_web.db")
    assert {r[0] for r in raw.execute("SELECT id FROM problem")} == live
    assert raw.execute("SELECT COUNT(*) FROM problem WHERE raw_source IS NOT NULL OR review_notes != '[]'").fetchone()[0] == 0
    assert not raw.execute("SELECT name FROM sqlite_master WHERE name IN ('user', 'attempt')").fetchall()
    raw.close()

    # The site: the exported file as papers.db, no paper files, its own empty app.db.
    site = tmp_path / "site"
    (site / "data").mkdir(parents=True)
    (site / "data" / "papers.db").write_bytes((tmp_path / "papers_web.db").read_bytes())
    web = create_app({"TESTING": True, "SECRET_KEY": "w", "DATABASE": str(site / "data" / "app.db"),
                      "PAPERS_DIR": str(site / "no-papers"), "NOTES_DIR": str(site / "notes"), "SYNC_INTERVAL": 0})
    c = web.test_client()
    assert cards(html(c.get("/browse"))) > 0
    assert c.get(f"/problem/{next(iter(live))}").status_code == 200
    with db.connect(site / "data" / "app.db") as conn:      # visiting didn't hide anything
        assert {p["id"] for p in queries.published(conn)} == live


def test_browse_loads_problems_in_pages_of_25(client):
    page = html(client.get("/browse"))
    assert page.count('class="problem-card"') == 25                    # only the first page is rendered
    assert f"{cards(page)} problems" in page and cards(page) > 25
    assert f"({cards(page) - 25} left)" in page
    assert 'href="/browse?shown=50"' in page                                # works without JavaScript too
    more = client.get("/browse?fragment=1&offset=25")                       # what the View more button fetches
    assert html(more).count('class="problem-card"') == 25
    assert more.headers["X-Remaining"] == str(cards(page) - 50)
    assert "<html" not in html(more)                                  # just the cards, not the page
    assert html(client.get("/browse?shown=50")).count('class="problem-card"') == 50
    last = client.get(f"/browse?fragment=1&offset={cards(page) - 3}")
    assert html(last).count('class="problem-card"') == 3 and last.headers["X-Remaining"] == "0"
    assert 'id="view-more"' not in html(client.get("/browse?exam=TIFR GS Mathematics&year=2026&difficulty=9"))


# ---------------------------------------------------------------- speed: caches, typeset maths, static files

def test_question_cache_follows_edits(client, app):
    before = cards(html(client.get("/browse")))
    with app.app_context():
        conn = db.get_db()
        pid = next(p["id"] for p in queries.published(conn) if not p["aptitude"])
        conn.execute("UPDATE problem SET status = 'draft' WHERE id = ?", (pid,))
        conn.commit()
    assert cards(html(client.get("/browse"))) == before - 1           # the cached list was rebuilt


def test_static_files_are_versioned_and_cached(client):
    page = html(client.get("/browse"))
    css = re.search(r'href="(/static/styles\.css\?v=\d+)"', page)
    assert css and "max-age=31536000" in client.get(css.group(1)).headers["Cache-Control"]
    assert 'katex.min.js"></script>' not in page and "data-katex=" in page     # KaTeX loads only if needed


@pytest.mark.skipif(not shutil.which("node"), reason="typesetting the maths ahead needs Node")
def test_maths_typeset_at_sync(tmp_path):
    papers = tmp_path / "papers"
    papers.mkdir()
    shutil.copy(ROOT / "data" / "papers" / "nbhm-comb-2024.md", papers)
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": str(tmp_path / "test.db"),
                      "PAPERS_DIR": str(papers), "SYNC_INTERVAL": 0, "NOTES_DIR": str(tmp_path / "notes")})
    c = app.test_client()
    page = html(c.get("/browse"))
    assert app.extensions["paper_sync"].report["math"] > 0
    assert 'data-rendered="1"><span class="katex">' in page
    assert not re.search(r'class="math" data-display="\d">', page)          # nothing left for the browser


# ---------------------------------------------------------------- reports by users

def test_report_needs_login(client):
    pid = "tifr-gs-2025-math-a1"
    page = html(client.get(f"/problem/{pid}"))
    assert 'id="report"' in page and "to report a mistake" in page and 'name="kind"' not in page
    resp = client.post(f"/problem/{pid}/report", data={"kind": "answer", "message": "x"})
    assert resp.status_code == 302 and "/login" in resp.headers["Location"]


def test_report_lands_on_review(app, admin):
    pid = "tifr-gs-2025-math-a1"
    c = notebook_user(app, "reporter@test.com")
    assert 'name="kind"' in html(c.get(f"/problem/{pid}"))

    # Nothing to say: refused, with the reason in the report box.
    resp = c.post(f"/problem/{pid}/report", data={"kind": "mistake", "message": "  "}, follow_redirects=True)
    assert "Describe the problem" in html(resp)
    assert c.post(f"/problem/{pid}/report", data={"kind": "bogus", "message": "x"}).status_code == 302

    # One of each kind; a tag report may carry only suggested tags.
    c.post(f"/problem/{pid}/report", data={"kind": "mistake", "message": "Option (c) has a typo: $x^2$"})
    c.post(f"/problem/{pid}/report", data={"kind": "answer", "message": "Should be (b)"})
    page = html(c.post(f"/problem/{pid}/report", data={"kind": "tags", "suggested_tags": "Group theory"},
                       follow_redirects=True))
    assert "sent for review" in page and "waiting for review" in page
    # Sending the same kind again updates the open report rather than adding one.
    c.post(f"/problem/{pid}/report", data={"kind": "answer", "message": "Should be (d), sorry"})
    with conn_for(app) as conn:
        rows = conn.execute("SELECT kind, message, suggested_tags FROM problem_report ORDER BY id").fetchall()
    assert [(r["kind"], r["message"], r["suggested_tags"]) for r in rows] == [
        ("mistake", "Option (c) has a typo: $x^2$", ""), ("answer", "Should be (d), sorry", ""),
        ("tags", "", "Group theory")]

    # Review: listed, counted, shown in the question's editor, and closed from there.
    a = admin
    assert c.get("/review/reports").status_code == 302                  # students can't see the list
    listing = html(a.get("/review/reports"))
    assert "Should be (d), sorry" in listing and "Group theory" in listing and "reporter@test.com" in listing
    assert "User reports (3 open)" in html(a.get("/review"))
    editor = html(a.get(f"/review?status=all&id={pid}"))
    assert "Reported by students (3 open)" in editor
    with conn_for(app) as conn:
        rid = conn.execute("SELECT id FROM problem_report WHERE kind = 'answer'").fetchone()[0]
    a.post(f"/review/reports/{rid}", data={"action": "resolve", "next": f"/review?status=all&id={pid}"})
    assert "Reported by students (2 open)" in html(a.get(f"/review?status=all&id={pid}"))
    assert "Should be (d), sorry" in html(a.get("/review/reports?status=resolved"))
    assert "Should be (d), sorry" not in html(a.get("/review/reports"))
    assert "Wrong or missing tags" in html(a.get("/review/reports?kind=tags"))
    a.post(f"/review/reports/{rid}", data={"action": "reopen"})
    assert "User reports (3 open)" in html(a.get("/review"))
    assert c.post(f"/review/reports/{rid}", data={"action": "dismiss"}).status_code == 302   # not for students


# ---------------------------------------------------------------- profile analysis: confidence, pace, attempt advice

def test_wilson_interval_is_wide_for_small_samples():
    low, high = analytics.wilson(1, 3)
    assert low < 0.1 and high > 0.7              # 1 of 3 says very little
    low, high = analytics.wilson(90, 100)
    assert 0.8 < low < 0.9 < high < 0.96
    assert analytics.wilson(0, 0) == (0.0, 1.0)


def test_pace_notes_flag_rushed_wrong_and_slow_right():
    wrong = [{"correct": False, "time_sec": 10}] * 4 + [{"correct": False, "time_sec": 170}]
    notes = analytics._pace_notes(wrong, [180] * 5)
    assert [n["kind"] for n in notes] == ["rush"]
    right = [{"correct": True, "time_sec": 400}] * 4
    assert [n["kind"] for n in analytics._pace_notes(right, [180] * 4)] == ["slow"]
    assert analytics._pace_notes([{"correct": False, "time_sec": 10}] * 2, [180] * 2) == []   # too few to say


def test_weak_topics_need_confidently_low_accuracy(app):
    with app.app_context():
        conn = db.get_db()
        conn.execute("INSERT INTO user(email, password_hash) VALUES ('w@test.com', 'x')")
        uid = conn.execute("SELECT id FROM user WHERE email = 'w@test.com'").fetchone()[0]
        for tid, correct, n in (("t-lucky", 1, 3), ("t-bad", 0, 6)):
            conn.execute("INSERT INTO user_topic_stats (user_id, topic_id, attempted, correct, weighted_correct, "
                         "weighted_total, total_time_sec, timed_attempts, recent_attempted, recent_correct) "
                         "VALUES (?, ?, ?, ?, ?, ?, 0, 0, ?, ?)", (uid, tid, n, correct, correct, n, n, correct))
        weak, _ = analytics.recommendations(conn, uid)
        ids = {t["topic_id"] for t in weak}
        assert "t-bad" in ids and "t-lucky" not in ids
        adj = {t["topic_id"]: t for t in analytics.topic_insights(conn, uid)}
        assert adj["t-bad"]["mastery_score"] == 0
        assert adj["t-bad"]["mastery_adjusted"] > 0     # not a flat 0% on a handful of answers


def test_attempt_advice_uses_break_even_from_the_mock_rules(client, app):
    client.get("/")
    with app.app_context():
        conn = db.get_db()
        conn.execute("INSERT INTO user(email, password_hash) VALUES ('adv@test.com', 'x')")
        uid = conn.execute("SELECT id FROM user WHERE email = 'adv@test.com'").fetchone()[0]
        probs = [p for p in queries.published(conn) if analytics.subjects_of(p) == ["linear-algebra"]][:10]
        assert len(probs) == 10
        rules = {"by_type": {p["type"]: {"correct": 1, "wrong": -2, "blank": 0} for p in probs}}   # break-even 2/3

        def mock(mid, outcomes):
            qs = [{"problem_id": p["id"], "section": "A", "outcome": o} for p, o in zip(probs, outcomes)]
            db.insert(conn, "mock", {"id": mid, "client_id": "c", "user_id": uid, "kind": "replay", "title": "t",
                                     "problem_ids": [p["id"] for p in probs], "sections": [],
                                     "duration_min": 10, "scoring_rules": rules, "started_at": 0, "deadline": 1,
                                     "submitted_at": 1, "result": {"questions": qs}})
        mock("m1", ["wrong"] * 8 + ["correct"] * 2)
        advice = {a["id"]: a for a in analytics.attempt_advice(conn, uid)}
        assert advice["linear-algebra"]["breakeven"] == pytest.approx(2 / 3)
        assert advice["linear-algebra"]["verdict"] == "skip"      

        conn.execute("DELETE FROM mock")
        mock("m2", ["correct"] * 6 + ["blank"] * 4)
        advice = {a["id"]: a for a in analytics.attempt_advice(conn, uid)}
        assert advice["linear-algebra"]["verdict"] == "attempt"     # all right, 40% left blank


def test_home_page(client):
    page = html(client.get("/"))
    assert 'class="button primary solve-button">Solve<' in page and 'href="/browse"' in page
    assert page.count('class="quote"') == len(QUOTES) and "Paul Halmos" in page
    assert "help me buy a gpu" not in page.lower() and "help me buy a gpu" in html(client.get("/browse")).lower()
    # Old Problem bank links (it used to be at /) still land on it, filters kept.
    resp = client.get("/?topic=number-theory&year=2025")
    assert resp.status_code == 302 and resp.headers["Location"] == "/browse?topic=number-theory&year=2025"
    assert "help me buy a gpu" not in html(client.get(f"/mock/{start_mock(client, paper_id='tifr-gs-2025-math')}")).lower()
