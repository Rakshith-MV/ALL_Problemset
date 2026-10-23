"""Milestone 1 acceptance test: ingest the TIFR GS 2025 Mathematics paper.

Run with `python tests/test_ingest_tifr2025.py` (or pytest).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ingest"))
from parse_paper import ingest  # noqa: E402

PAPER = ROOT / "GS2025_QP_Mathematics.md"

# Answer key read by hand from the md (marker glyph before the option; T/F
# prefix in Part B). Q A1 lost its marker together with option (a).
KEY_A = [None, "d", "a", "c", "b", "a", "d", "a", "c", "a",
         "c", "b", "a", "a", "d", "a", "c", "a", "a", "b"]
KEY_B = "FTTFTTFFTFFTTFFTFTFT"

# Questions whose text survived extraction intact. Every other question is
# damaged (lost formula, scrambled layout or flattened sub/superscripts) and
# must be flagged.
CLEAN = {"A5", "A13", "B1", "B2", "B3", "B4", "B11", "B14", "B18", "B20"}


def _problems():
    result = ingest(PAPER.read_text(encoding="utf-8"), "TIFR GS", 2025, "Mathematics")
    return {f"{p['source']['section']}{p['source']['number']}": p for p in result["problems"]}


def test_forty_records():
    probs = _problems()
    assert len(probs) == 40
    assert [k for k in probs if k.startswith("A")] == [f"A{i}" for i in range(1, 21)]
    assert [k for k in probs if k.startswith("B")] == [f"B{i}" for i in range(1, 21)]
    assert all(probs[f"A{i}"]["type"] == "MCQ" for i in range(1, 21))
    assert all(probs[f"B{i}"]["type"] == "TF" for i in range(1, 21))


def test_answers_match_key():
    probs = _problems()
    for i, letter in enumerate(KEY_A, 1):
        expected = None if letter is None else ["abcd".index(letter)]
        assert probs[f"A{i}"]["answer"] == expected, f"A{i}"
    for i, tf in enumerate(KEY_B, 1):
        assert probs[f"B{i}"]["answer"] == [0 if tf == "T" else 1], f"B{i}"


def test_damaged_questions_flagged():
    probs = _problems()
    for key, p in probs.items():
        if key in CLEAN:
            assert p["status"] == "draft", f"{key} wrongly flagged: {p['review_reasons']}"
        else:
            assert p["status"] == "needs_review", f"{key} damaged but not flagged"
            assert p["review_reasons"], key


def test_markers_stripped_from_text():
    for key, p in _problems().items():
        text = "\n".join([p["statement_latex"], *p["options"]])
        assert "" not in text, key
        assert not text.startswith(("T (", "F (")), key


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as e:
                failed += 1
                print(f"FAIL {name}: {e}")
    sys.exit(1 if failed else 0)
