"""Parse a paper written in LaTeX-flavoured markdown into Paper + Problem records.

This is the clean input path (see data/papers/*.md). Damaged PDF extractions go
through parse_paper.py instead.

File format:

    ---
    <YAML front matter: id, exam, year, sections, scoring_rules, ...>
    ---
    ## Part A                 section heading; the last word is the section id
    ### 1                     question number
    answer: a                 metadata lines (key: value) up to the first blank line
    topics: linear-algebra/eigenvalues, algebra/groups
    difficulty: 2
    status: needs_review      optional; also tolerance, type, note and hint (both repeatable)
    marks: 2                  optional per-question marks, with negative: 1/3 for a penalty
                              (override the section's scoring_rules.by_section)
    hint: nudge toward the method, without giving the answer away

    Statement, any number of lines, $inline$ and $$display$$ math.

    - (a) option text         MCQ/MSQ options, one per line
    > solution text           optional worked solution (blockquote)

Answers: MCQ "a"; MSQ "a, c"; TF "T"/"F"; NAT a number (with tolerance:) or a range
"0.55 to 0.59" (stored as the middle value with the half-width as tolerance); SA the
answer as typed text (maths in $...$ is fine), with "accept:" lines (repeatable) for other
forms to count as correct. Grading is described in app/shortanswer.py.

Sections: "## <heading>" names a section by its id ("## Part A") or by its full name
from the front matter ("## General Aptitude (GA)"). A section whose name contains
"Aptitude", or that sets `aptitude: true`, is an aptitude section: the site keeps its
questions apart from the subject questions when browsing and leaves them out of
generated mocks (a replay of the whole paper still includes them).

Text extracted from a PDF often carries page footers ("MA   Page 12 of 66") and
"Q.11 - Q.35 Carry ONE mark each." lines; both are dropped wherever they appear. Any
other stray line after the options is kept out of the question and recorded as a
review note, but only while the question isn't published; for a published question it
is an error, so a typo in a hand-written paper can't slip through.

Hints are shown to students on Solve before they answer (never during a timed
mock, to keep that under real exam conditions). Repeat "hint:" for more than
one line; they join with newlines.

See data/paper-template.md for a filled-in example of this format, and
ingest/csv_to_paper.py for converting a spreadsheet of questions into it.
"""

import re
import sys
from fractions import Fraction
from pathlib import Path

import yaml

OPTION_RE = re.compile(r"^- \(([a-z])\)\s*(.*)$")      # the text may be empty (an option that is a figure)
PAGE_FOOTER_RE = re.compile(r"^\s*[A-Z]{1,4}\s+Page\s+\d+\s+of\s+\d+\s*$")
MARKS_BANNER_RE = re.compile(r"^\s*Q\.?\s*\d+\s*[-–—]\s*Q\.?\s*\d+\s+Carry\b.*$", re.I)
NAT_RANGE_RE = re.compile(r"^(\S+)\s+to\s+(\S+)$")
META_RE = re.compile(r"^([a-z_]+):\s*(.*)$")
TYPES = {"MCQ", "MSQ", "NAT", "TF", "SA"}
STATUSES = {"draft", "needs_review", "published"}


class PaperFormatError(ValueError):
    pass


def is_aptitude(section_info):
    """General-aptitude sections are marked `aptitude: true`, or just named so."""
    if "aptitude" in section_info:
        return bool(section_info["aptitude"])
    return "aptitude" in str(section_info.get("name", "")).lower()


def _split_front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise PaperFormatError("missing YAML front matter")
    return yaml.safe_load(m.group(1)), m.group(2)


def _parse_answer(raw, qtype, n_options, where):
    raw = raw.strip()
    if qtype == "TF":
        if raw not in ("T", "F"):
            raise PaperFormatError(f"{where}: TF answer must be T or F, got {raw!r}")
        return [0 if raw == "T" else 1]
    if qtype == "NAT":
        try:
            return [float(raw)]
        except ValueError:
            raise PaperFormatError(f"{where}: NAT answer must be a number or 'low to high', got {raw!r}")
    letters = [s.strip() for s in raw.split(",") if s.strip()]
    idx = ["abcdefgh".index(l) for l in letters if l in "abcdefgh"]
    if len(idx) != len(letters) or not idx or max(idx) >= n_options:
        raise PaperFormatError(f"{where}: answer {raw!r} does not match {n_options} options")
    if qtype == "MCQ" and len(idx) != 1:
        raise PaperFormatError(f"{where}: MCQ needs exactly one answer")
    return sorted(idx)


def _parse_marks(raw, where):
    try:
        return float(Fraction(raw.strip()))
    except (ValueError, ZeroDivisionError):
        raise PaperFormatError(f"{where}: marks must be a number or fraction like 1/3, got {raw!r}")


def _parse_nat_range(raw, where):
    """"0.55 to 0.59" -> ([0.57], 0.02): the middle value, accepting anything within the range."""
    m = NAT_RANGE_RE.match(raw.strip())
    if not m:
        return None
    try:
        low, high = float(m.group(1)), float(m.group(2))
    except ValueError:
        raise PaperFormatError(f"{where}: NAT range must be two numbers, got {raw!r}")
    if low > high:
        raise PaperFormatError(f"{where}: NAT range runs backwards: {raw!r}")
    return [round((low + high) / 2, 10)], round((high - low) / 2, 10)


def _parse_question(lines, paper, section, number, raw_block):
    where = f"{paper['id']} {section}{number}"
    meta, notes, hints, accepts, i = {}, [], [], [], 0
    while i < len(lines) and lines[i].strip():
        m = META_RE.match(lines[i].strip())
        if not m:
            raise PaperFormatError(f"{where}: bad metadata line {lines[i]!r}")
        key, value = m.groups()
        if key == "note":
            notes.append(value)
        elif key == "hint":
            hints.append(value)
        elif key == "accept":
            accepts.append(value)
        else:
            meta[key] = value
        i += 1

    statement, options, solution, stray = [], [], [], []
    for line in lines[i:]:
        if PAGE_FOOTER_RE.match(line) or MARKS_BANNER_RE.match(line):
            continue
        o = OPTION_RE.match(line)
        if o:
            if o.group(1) != "abcdefgh"[len(options)]:
                raise PaperFormatError(f"{where}: options out of order at ({o.group(1)})")
            options.append(o.group(2).strip())
        elif line.startswith(">"):
            solution.append(line[1:].strip())
        elif options and line.strip():
            stray.append(line.strip())
        else:
            statement.append(line)

    sec_info = paper.get("sections", {}).get(section, {})
    qtype = meta.get("type") or sec_info.get("type") or ("MCQ" if options else "TF")
    if qtype not in TYPES:
        raise PaperFormatError(f"{where}: unknown type {qtype}")
    if qtype in ("MCQ", "MSQ") and len(options) < 2:
        raise PaperFormatError(f"{where}: {qtype} needs options")
    if qtype in ("TF", "NAT", "SA") and options:
        raise PaperFormatError(f"{where}: {qtype} must not have options")
    if "answer" not in meta:
        raise PaperFormatError(f"{where}: no answer")
    if accepts and qtype != "SA":
        raise PaperFormatError(f"{where}: 'accept:' is only for SA questions")
    if qtype == "SA" and "tolerance" in meta:
        raise PaperFormatError(f"{where}: SA has no tolerance (use accept: for other forms of the answer)")

    status = meta.get("status") or paper.get("default_status") or "published"
    if status not in STATUSES:
        raise PaperFormatError(f"{where}: unknown status {status}")
    if stray:
        if status == "published":
            raise PaperFormatError(f"{where}: text after options: {stray[0]!r}")
        notes.append("Stray text after the options was left out of the question (check the source, it may "
                     "belong to the next question or a figure): " + " | ".join(stray))
    if paper.get("default_note"):
        notes.insert(0, paper["default_note"])

    answer, tolerance = None, float(meta["tolerance"]) if "tolerance" in meta else None
    if qtype == "SA":
        answer = [a.strip() for a in [meta["answer"], *accepts]]
        if not all(answer):
            raise PaperFormatError(f"{where}: SA answer and accept lines must not be empty")
    elif qtype == "NAT" and (as_range := _parse_nat_range(meta["answer"], where)):
        if tolerance is not None:
            raise PaperFormatError(f"{where}: give either an answer range or a tolerance, not both")
        answer, tolerance = as_range
    else:
        answer = _parse_answer(meta["answer"], qtype, len(options), where)

    rules = (paper.get("scoring_rules") or {}).get("by_section", {}).get(section, {})
    marks = _parse_marks(meta["marks"], where) if "marks" in meta else rules.get("correct")
    if "negative" in meta:
        negative = _parse_marks(meta["negative"], where)
    else:
        negative = -rules["wrong"] if "wrong" in rules else None
    topics = [t.strip() for t in meta.get("topics", "").split(",") if t.strip()]
    return {
        "id": f"{paper['id']}-{section.lower()}{number}",
        "paper_id": paper["id"],
        "type": qtype,
        "statement_latex": "\n".join(statement).strip(),
        "options": options if qtype in ("MCQ", "MSQ") else (["True", "False"] if qtype == "TF" else []),
        "answer": answer,
        "tolerance": tolerance,
        "marks": marks,
        "negative_marks": negative,
        "topic_ids": topics,
        "difficulty": int(meta["difficulty"]) if meta.get("difficulty") else None,
        "source": {"exam": paper["exam"], "year": paper["year"],
                   "section": section, "number": number},
        "aptitude": int(is_aptitude(sec_info)),
        "status": status,
        "review_notes": notes,
        "solution_latex": "\n".join(solution).strip() or None,
        "hint_latex": "\n".join(hints).strip() or None,
        "raw_source": raw_block.strip(),
    }


def parse_paper_md(text):
    """Return (paper, problems) from a LaTeX-flavoured markdown paper."""
    text = text.replace("\r\n", "\n")
    paper, body = _split_front_matter(text)
    for key in ("id", "exam", "year"):
        if key not in paper:
            raise PaperFormatError(f"front matter needs {key!r}")

    problems, section = [], None
    blocks = re.split(r"^(##+ .*)$", body, flags=re.M)
    # blocks: [preamble, heading, content, heading, content, ...]
    for heading, content in zip(blocks[1::2], blocks[2::2]):
        if heading.startswith("### "):
            if section is None:
                raise PaperFormatError("question before any section heading")
            number = int(heading[4:].strip())
            raw = heading + "\n" + content
            problems.append(_parse_question(content.strip("\n").split("\n"),
                                            paper, section, number, raw))
        else:
            # A heading names its section with one of the keys declared under
            # "sections:" in the front matter, e.g. "## Part A (multiple choice)" -> A.
            # A heading may instead spell out a section's full name, e.g.
            # "## General Aptitude (GA)" for `A: {name: General Aptitude (GA), ...}`.
            sections = paper.get("sections") or {}
            title = heading.lstrip("#").strip()
            by_name = [k for k, v in sections.items() if str((v or {}).get("name", "")).strip().lower() == title.lower()]
            matches = by_name or [t for t in title.split() if t in sections]
            if not matches:
                raise PaperFormatError(
                    f"{paper['id']}: heading {heading!r} names no section in {sorted(sections)}")
            section = matches[-1]

    paper_record = {
        "id": paper["id"],
        "exam": paper["exam"],
        "year": paper["year"],
        "subject": paper.get("subject"),
        "title": paper.get("title") or f"{paper['exam']} {paper['year']}",
        "duration_min": paper.get("duration_min"),
        "scoring_rules": paper.get("scoring_rules"),
        "sections": paper.get("sections", {}),
        "notation": (paper.get("notation") or "").strip(),
        "answer_source": paper.get("answer_source"),
        "source_note": paper.get("source_note"),
    }
    return paper_record, problems


if __name__ == "__main__":
    for path in sys.argv[1:]:
        paper, problems = parse_paper_md(Path(path).read_text(encoding="utf-8"))
        by_status = {}
        for p in problems:
            by_status[p["status"]] = by_status.get(p["status"], 0) + 1
        print(f"{paper['id']}: {len(problems)} problems {by_status}")
