"""Convert a spreadsheet of questions into a paper markdown file.

The easiest way to bulk-upload a paper: fill in data/paper-template.csv (open
it in Excel, Google Sheets, etc.), keep the small YAML front-matter sidecar
next to it (see data/paper-template.meta.yaml), and run:

    python ingest/csv_to_paper.py data/paper-template.csv data/paper-template.meta.yaml \
        -o data/papers/my-paper.md
    (the site picks the new file up automatically on the next page load)

This only assembles the same markdown that ingest/parse_latex_md.py reads -
there is no separate ingestion path, so anything written by hand in that
format and anything produced by this script behave identically once seeded.
The output is parsed immediately so format mistakes are caught here, with a
row number, instead of surfacing later on the Review screen.

CSV columns (header row required; option_e..option_h and most others optional):

    section, number, type, answer, topics, difficulty, tolerance, status,
    note, hint, statement, option_a, option_b, option_c, option_d,
    option_e, option_f, option_g, option_h, solution

- statement/solution/hint/note may contain literal $...$ and $$...$$ LaTeX.
- note and hint: use " | " to separate more than one line in the same cell.
- type: leave blank to use the section's default type from the meta file.
- topics: comma-separated, e.g. "linear-algebra/eigenvalues, algebra/groups".
- answer: "a" (MCQ/TF as T/F), "a, c" (MSQ), or a number (NAT).
"""

import argparse
import csv
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_latex_md import PaperFormatError, parse_paper_md  # noqa: E402

OPTION_COLUMNS = [f"option_{c}" for c in "abcdefgh"]
META_COLUMNS = ["type", "answer", "topics", "difficulty", "tolerance", "status"]
REPEATABLE_COLUMNS = ["note", "hint"]


def _meta_lines(row):
    lines = []
    for col in META_COLUMNS:
        value = (row.get(col) or "").strip()
        if value:
            lines.append(f"{col}: {value}")
    for col in REPEATABLE_COLUMNS:
        for item in (row.get(col) or "").split("|"):
            item = item.strip()
            if item:
                lines.append(f"{col}: {item}")
    return lines


def row_to_block(row, row_num):
    number = (row.get("number") or "").strip()
    if not number:
        raise PaperFormatError(f"CSV row {row_num}: missing 'number'")
    statement = (row.get("statement") or "").strip()
    if not statement:
        raise PaperFormatError(f"CSV row {row_num} (question {number}): missing 'statement'")

    lines = [f"### {number}", *_meta_lines(row), "", statement, ""]
    for col in OPTION_COLUMNS:
        value = (row.get(col) or "").strip()
        if value:
            lines.append(f"- ({col[-1]}) {value}")
    solution = (row.get("solution") or "").strip()
    if solution:
        lines.append("")
        lines.extend(f"> {line}" for line in solution.splitlines())
    return "\n".join(lines)


def build_paper_md(meta, rows):
    front_matter = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True).strip()
    sections = meta.get("sections", {})
    by_section = {}
    for i, row in enumerate(rows, start=2):   # row 1 is the header
        section = (row.get("section") or "").strip()
        if section not in sections:
            raise PaperFormatError(f"CSV row {i}: section {section!r} is not in the meta file's 'sections'")
        by_section.setdefault(section, []).append(row_to_block(row, i))

    body = []
    for sid, info in sections.items():
        if sid not in by_section:
            continue
        body.append(f"## {info.get('name', sid)}\n")
        body.append("\n\n".join(by_section[sid]))
    return f"---\n{front_matter}\n---\n\n" + "\n\n".join(body) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv_file", type=Path)
    ap.add_argument("meta_file", type=Path, help="YAML front matter: id, exam, year, sections, ...")
    ap.add_argument("-o", "--out", type=Path, required=True)
    args = ap.parse_args(argv)

    meta = yaml.safe_load(args.meta_file.read_text(encoding="utf-8"))
    with open(args.csv_file, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    try:
        text = build_paper_md(meta, rows)
        paper, problems = parse_paper_md(text)   # fail fast, before writing anything
    except PaperFormatError as e:
        print(f"Format error: {e}", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    by_status = {}
    for p in problems:
        by_status[p["status"]] = by_status.get(p["status"], 0) + 1
    print(f"{paper['id']}: {len(problems)} questions from {len(rows)} CSV rows -> {args.out}")
    print(f"by status: {by_status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
