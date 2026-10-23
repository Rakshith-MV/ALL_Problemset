"""The NBHM papers (2023-2025): keys against the official answer sheets, and every short answer
accepting its own key. Run: .venv/Scripts/python -m pytest -q tests
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ingest"))

from app import scoring  # noqa: E402
from parse_latex_md import parse_paper_md  # noqa: E402
from test_app import app, client, html  # noqa: E402,F401

# Official keys (comb23key.pdf, comb24key.pdf, comb25key.pdf), read independently of the .md files:
# the true/false assertions of Parts B and D in order, and the multiple-select questions.
KEYS = {
    "nbhm-comb-2023": {"b": "T F F T T F T F T T", "d": "T T F T T T T T T F", "msq": {}},
    "nbhm-comb-2024": {"b": "T T F T F T F T T F", "d": "T F F F F F T F F F",
                       "msq": {"a5": [2], "a8": [3]}},
    "nbhm-comb-2025": {"b": "T T F T F F F F T F", "d": "F F F F F T F T F T",
                       "msq": {"a1": [1, 2], "a4": [1, 3], "a5": [0, 1, 3], "a9": [0, 2, 3],
                               "a14": [0, 3], "c9": [2]}},
}
PAPERS = sorted(KEYS)


def load(paper_id):
    return parse_paper_md((ROOT / "data" / "papers" / f"{paper_id}.md").read_text(encoding="utf-8"))


@pytest.mark.parametrize("paper_id", PAPERS)
def test_paper_shape(paper_id):
    paper, problems = load(paper_id)
    by_section = {s: [p for p in problems if p["source"]["section"] == s] for s in "ABCD"}
    assert [len(by_section[s]) for s in "ABCD"] == [20, 10, 10, 10]
    assert {p["type"] for p in by_section["B"] + by_section["D"]} == {"TF"}
    assert {p["type"] for p in by_section["A"] + by_section["C"]} <= {"SA", "MSQ"}
    assert all(p["status"] == "published" and p["difficulty"] in (1, 2, 3) for p in problems)
    assert all(p["marks"] == 4 and p["negative_marks"] == 0 for p in by_section["A"] + by_section["C"])
    assert all(p["marks"] == 2 and p["negative_marks"] == 2 for p in by_section["B"] + by_section["D"])


@pytest.mark.parametrize("paper_id", PAPERS)
def test_true_false_keys(paper_id):
    _, problems = load(paper_id)
    for section in "bd":
        got = [p["answer"][0] for p in problems if p["source"]["section"] == section.upper()]
        assert got == [0 if x == "T" else 1 for x in KEYS[paper_id][section].split()], (paper_id, section)


@pytest.mark.parametrize("paper_id", PAPERS)
def test_multiple_select_keys(paper_id):
    _, problems = load(paper_id)
    got = {p["id"].rsplit("-", 1)[1]: p["answer"] for p in problems if p["type"] == "MSQ"}
    assert got == KEYS[paper_id]["msq"]


@pytest.mark.parametrize("paper_id", PAPERS)
def test_every_short_answer_accepts_its_own_key(paper_id):
    _, problems = load(paper_id)
    sa = [p for p in problems if p["type"] == "SA"]
    assert sa
    for p in sa:
        for form in p["answer"]:
            assert scoring.grade(p, [form]) is True, (p["id"], form)


@pytest.mark.parametrize("paper_id", PAPERS)
def test_papers_import_and_every_question_opens(paper_id, client, app):
    entry = next(f for f in app.extensions["paper_sync"].report["files"] if f["paper_id"] == paper_id)
    assert entry["ok"] and entry["questions"] == 50 and entry["warnings"] == [], entry
    _, problems = load(paper_id)
    for p in problems:
        page = html(client.get(f"/problem/{p['id']}"))
        assert "data-answer-form" in page, p["id"]


def graded(paper_id, key, typed):
    _, problems = load(paper_id)
    problem = next(p for p in problems if p["id"] == f"{paper_id}-{key}")
    return scoring.grade(problem, [typed])


# Forms a student might plausibly type: (paper, question, text, should it count?)
TYPED = [
    ("nbhm-comb-2023", "a3", "ln(4/3)", True), ("nbhm-comb-2023", "a3", "ln 2", False),
    ("nbhm-comb-2023", "a9", "4, 20, 100", True), ("nbhm-comb-2023", "a9", "100, 20", False),
    ("nbhm-comb-2023", "a13", "625,376", True), ("nbhm-comb-2023", "a13", "376", False),
    ("nbhm-comb-2023", "a16", "4 and 2", True), ("nbhm-comb-2023", "a16", "2", False),
    ("nbhm-comb-2023", "a19", "[-2,1]", True), ("nbhm-comb-2023", "a19", "(-2,1)", False),
    ("nbhm-comb-2023", "a14", "N is even", True), ("nbhm-comb-2023", "a14", "odd", False),
    ("nbhm-comb-2023", "c5", "[-1, infty)", True), ("nbhm-comb-2023", "c5", "y0>=-1", True),
    ("nbhm-comb-2023", "c5", "(-1,inf)", False),
    ("nbhm-comb-2024", "a2", "2002", True), ("nbhm-comb-2024", "a2", "C(14,5)", False),
    ("nbhm-comb-2024", "a3", "(674,2,675) and (2024,0,2023)", True),
    ("nbhm-comb-2024", "a3", "(2024,0,2023)", False),
    ("nbhm-comb-2024", "a4", "r>2", True), ("nbhm-comb-2024", "a4", "(2, ∞)", True),
    ("nbhm-comb-2024", "a4", "r>=2", False),
    ("nbhm-comb-2024", "a9", "4, -4, 28, -28", True), ("nbhm-comb-2024", "a9", "±4, ±28", True),
    ("nbhm-comb-2024", "a9", "4, 28", False),
    ("nbhm-comb-2024", "a14", "1+n", True), ("nbhm-comb-2024", "a14", "n", False),
    ("nbhm-comb-2024", "a15", "(1, -tan(α/2))", True), ("nbhm-comb-2024", "a15", "1, -tan(alpha/2)", True),
    ("nbhm-comb-2024", "a15", "(1, tan(alpha/2))", False),
    ("nbhm-comb-2024", "a17", "sup|f|", True), ("nbhm-comb-2024", "a17", "max |f(x)|", True),
    ("nbhm-comb-2024", "a18", "ln(2)", True), ("nbhm-comb-2024", "a18", "limit does not exist", False),
    ("nbhm-comb-2024", "a20", "1/(n!)^2", True), ("nbhm-comb-2024", "a20", "1/n!", False),
    ("nbhm-comb-2024", "c2", "infinity", True), ("nbhm-comb-2024", "c2", "0", False),
    ("nbhm-comb-2024", "c3", "1/(b-a)", True), ("nbhm-comb-2024", "c3", "1/(a-b)", False),
    ("nbhm-comb-2024", "c4", "A is dense in X", True), ("nbhm-comb-2024", "c4", "A is empty", False),
    ("nbhm-comb-2024", "c8", "24, 12, 8, 6, 4, 3, 2, 1", True), ("nbhm-comb-2024", "c8", "1, 2, 3, 4", False),
    ("nbhm-comb-2024", "c9", "880", True),
    ("nbhm-comb-2025", "a2", "0.5", True), ("nbhm-comb-2025", "a2", "limit does not exist", False),
    ("nbhm-comb-2025", "a3", "0<k<1", True), ("nbhm-comb-2025", "a3", "k>0", False),
    ("nbhm-comb-2025", "a6", "9!", True), ("nbhm-comb-2025", "a6", "362880", True),
    ("nbhm-comb-2025", "a6", "10!", False),
    ("nbhm-comb-2025", "a7", "1/e", True), ("nbhm-comb-2025", "a7", "exp(-1)", True),
    ("nbhm-comb-2025", "a8", "1+tr(A)", True), ("nbhm-comb-2025", "a8", "tr(A)", False),
    ("nbhm-comb-2025", "a12", "1, -3, 4", True), ("nbhm-comb-2025", "a12", "(1, 4, -3)", False),
    ("nbhm-comb-2025", "a13", "5/3", True),
    ("nbhm-comb-2025", "a16", "3^(n-1)/2^(n-2)", True), ("nbhm-comb-2025", "a16", "2(3/2)^(n-1)", True),
    ("nbhm-comb-2025", "a16", "(3/2)^n", False),
    ("nbhm-comb-2025", "a18", "3,2", True), ("nbhm-comb-2025", "a18", "2", False),
    ("nbhm-comb-2025", "a19", "n*tr(A)", True), ("nbhm-comb-2025", "a19", "tr(A)", False),
    ("nbhm-comb-2025", "a20", "4^n+1", True), ("nbhm-comb-2025", "a20", "4^n", False),
    ("nbhm-comb-2025", "c2", "15!/10!", True), ("nbhm-comb-2025", "c2", "360360", True),
    ("nbhm-comb-2025", "c3", "1-γ", True), ("nbhm-comb-2025", "c3", "γ", False),
    ("nbhm-comb-2025", "c5", "f(a)=0 or f is constant", True),
    ("nbhm-comb-2025", "c5", "f is constant", False),
    ("nbhm-comb-2025", "c8", "the set of odd functions", True), ("nbhm-comb-2025", "c8", "even functions", False),
    ("nbhm-comb-2025", "c10", "[0,∞)", True), ("nbhm-comb-2025", "c10", "(0,∞)", False),
]


@pytest.mark.parametrize("paper_id, key, typed, ok", TYPED)
def test_typed_forms(paper_id, key, typed, ok):
    assert graded(paper_id, key, typed) is ok
