"""Turn an exam paper extracted to markdown into Problem records.

Usage:
    python ingest/parse_paper.py PAPER.md --exam "TIFR GS" --year 2025 \
        --subject Mathematics -o data/ingested/tifr-gs-2025.json

Stages: split the file into questions, parse fields and extract the answer key
(on the raw text, so the answer markers survive), clean mis-decoded glyphs,
convert to LaTeX, then check. Any record the checks doubt gets
status "needs_review" with the reasons listed in "review_reasons".
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from symbol_map import (  # noqa: E402
    ANSWER_MARKER, BRACKETS, ENGLISH_2, GLYPHS, LEFTOVER_GLYPHS,
    MATH_FUNCTIONS, SEQUENCES,
)

QUESTION_RE = re.compile(r"^[-\s]*(?:([TF])\s+)?\((\d{1,2})\)\s*(.*)$")
OPTION_RE = re.compile(rf"^[-\s]*({ANSWER_MARKER}\s*)?\(([a-d])\)\s*(.*)$")
BULLET_RE = re.compile(r"^[-\s]+")


# ---------------------------------------------------------------- split/parse

def split_paper(md_text):
    """Return (notation_lines, question blocks) from the raw markdown."""
    notation, blocks = [], []
    section, last_number = "A", 0
    current = None

    for raw in md_text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue

        q = QUESTION_RE.match(line)
        if q:
            tf_mark, number, rest = q.group(1), int(q.group(2)), q.group(3)
            if number <= last_number:          # numbering restarts: Part B
                section = chr(ord(section) + 1)
            last_number = number
            current = {
                "section": section, "number": number, "tf_mark": tf_mark,
                "stem": [rest] if rest else [], "options": [],
                "stray": [], "raw": [line],
            }
            blocks.append(current)
            continue

        if current is None:
            notation.append(BULLET_RE.sub("", line).replace("‚", "").strip())
            continue

        current["raw"].append(line)
        o = OPTION_RE.match(line)
        if o:
            current["options"].append({
                "letter": o.group(2), "marked": bool(o.group(1)),
                "text": o.group(3),
            })
        elif current["options"]:
            current["stray"].append(BULLET_RE.sub("", line))
        else:
            current["stem"].append(BULLET_RE.sub("", line))

    return notation, blocks


# ---------------------------------------------------------------- clean

def _bracket_pattern(opener):
    left, right, closer = BRACKETS[opener]
    before = {"p": "", "r": r"(?<![a-oq-z])", "t": r"(?<![a-y])"}[opener]
    after = rf"(?=$|[^a-z]|{closer}"
    if opener == "p":                      # trace(A)^n arrives as "tracepAqn"
        after += r"|[a-z](?![A-Za-z0-9])"
    after += ")"
    # Content: no run of 3+ other lowercase letters (an English word), no
    # leading or trailing space, and no opener/closer letter except an opener
    # already applied to a converted bracket ("Tpppxqq" is T(p(x))).
    others = "".join(c for c in "abcdefghijklmnopqrstuvwxyz" if c not in (opener, closer))
    char = (rf"(?:(?![{others}]{{3}})(?:[^{opener}{closer}\n]"
            rf"|{opener}(?={re.escape(left)})))")
    content = rf"(?![\s]){char}{{1,27}}?(?<![\s])"
    return re.compile(rf"{before}{opener}({content}){closer}{after}"), left, right


_BRACKET_RES = [_bracket_pattern(o) for o in ("p", "r", "t")]
_SET_BUILDER_RE = re.compile(
    r"(?<![a-y])t(?![a-z]{2})([^\n|]{1,40}?\|[^\n]{1,80}?)u(?=$|[\s.,;:)?])")


def convert_brackets(text):
    """p..q -> ( ), r..s -> [ ], t..u -> { }, innermost first."""
    while True:
        before = text
        for pattern, left, right in _BRACKET_RES:
            text = pattern.sub(lambda m, l=left, r=right: l + m.group(1) + r, text)
        if text == before:
            break
    return _SET_BUILDER_RE.sub(lambda m: r"\{" + m.group(1) + r"\}", text)


def clean(text):
    """Replace mis-decoded glyphs with LaTeX. Output is not yet $-delimited."""
    text = re.sub(r"(\w)- ([a-z])", r"\1\2", text)          # "sub- space"
    text = text.replace("{", "/").replace("}", r"\|")       # 1{2 is 1/2; }x} is a norm
    text = convert_brackets(text)
    text = re.sub(r"(?<=[A-Za-z])¯([A-Za-z])", r"\\bar{\1}", text)   # z¯z
    text = re.sub(r"\b(\w{1,2}) ?ˆ ?(\w{1,2})\b", r"\1 \\times \2", text)
    text = text.replace(r"\}8 n“1", r"\}_{n=1}^{\infty}")
    text = text.replace(", 8)", r", \infty)")
    text = re.sub(r"(?<=[A-Z])z(?=[A-Z]|\\\{)", r" \\setminus ", text)
    text = re.sub(r"(?<!\S)P(?!\S)", r"\\in", text)
    for seq, rep in SEQUENCES:
        text = text.replace(seq, rep)
    for glyph, rep in GLYPHS.items():
        text = text.replace(glyph, rep)
    text = text.replace("#", r"\#")
    return re.sub(r"\s+", " ", text).strip()


# ---------------------------------------------------------------- to LaTeX

_OPERATOR_CHARS = set("=<>()[]{}|+-^_/#:\\")
_ROMAN = re.compile(r"^\((i|ii|iii|iv|v)\)$")
_TRAILING = re.compile(r"[.,;:?]+$")


def _token_kind(token):
    """'math', 'prose', 'number' or 'maybe' (a lone "a", math only beside math)."""
    core = _TRAILING.sub("", token) or token
    if _ROMAN.match(core):
        return "prose"
    word = core.strip("()")
    if (re.fullmatch(r"[A-Za-z]+(-[A-Za-z]+)+", core)            # one-dimensional
            or (len(word) >= 3 and re.fullmatch(r"[a-z]+(\.[a-z]+)*\.?", word)
                and word not in MATH_FUNCTIONS)):                 # "(i.e", "continuous)"
        return "prose"
    if core.isdigit():
        return "number"
    if any(c in _OPERATOR_CHARS for c in core) or any(c.isdigit() for c in core):
        return "math"
    if len(core) == 1:
        return "maybe" if core == "a" else "math"
    if core in MATH_FUNCTIONS:
        return "math"
    if core.isalpha():
        if len(core) == 2 and (core.lower() not in ENGLISH_2 or core.isupper()):
            return "math"
        if any(c.isupper() for c in core[1:]):
            return "math"
    return "prose"


def _latexify_math(run):
    run = re.sub(r"(?<![A-Za-z\\{])R(n2|n|2|3)(?![A-Za-z0-9])",
                 lambda m: r"\mathbb{R}^{%s}" % ("n^2" if m.group(1) == "n2" else m.group(1)),
                 run)
    run = re.sub(r"(?<![A-Za-z\\{])([RQNZ])(?![A-Za-z0-9])", r"\\mathbb{\1}", run)
    run = re.sub(r"(\\in\s+)C(?![A-Za-z0-9])", r"\1\\mathbb{C}", run)
    for word, cmd in MATH_FUNCTIONS.items():
        run = re.sub(rf"(?<![A-Za-z\\]){word}(?![A-Za-z])", lambda m, c=cmd: c, run)
    return run


def to_latex(cleaned):
    """Wrap runs of math tokens in $...$, leaving prose outside."""
    tokens = cleaned.split(" ")
    kinds = [_token_kind(t) for t in tokens]

    def beside_math(i):
        return any(0 <= j < len(kinds) and kinds[j] == "math" for j in (i - 1, i + 1))

    resolved = [
        ("math" if beside_math(i) else "prose") if k in ("number", "maybe") else k
        for i, k in enumerate(kinds)
    ]

    out, run = [], []

    def flush(trailing=""):
        if run:
            out.append("$" + _latexify_math(" ".join(run)) + "$" + trailing)
            run.clear()

    for i, (tok, kind) in enumerate(zip(tokens, resolved)):
        if kind != "math":
            flush()
            out.append(tok)
            continue
        trail = _TRAILING.search(tok)
        nxt_math = i + 1 < len(resolved) and resolved[i + 1] == "math"
        if trail and len(trail.group()) < len(tok) and not (trail.group() == "," and nxt_math):
            run.append(tok[: trail.start()])
            flush(trail.group())
        else:
            run.append(tok)
    flush()
    return " ".join(out)


def render(text):
    return to_latex(clean(text))


# ---------------------------------------------------------------- check

_LOST_ENDINGS = re.compile(r"(\bby|\bLet|\bSet|\bdefine|\bFind|:|[“ÑąăďěĂ])$")


def _flattened_fraction(lines):
    """Two operands side by side with no operator, e.g. "tn 2 u" for floor(n/2)."""
    for line in lines:
        toks = line.split()
        for a, b in zip(toks, toks[1:]):
            if (b.isdigit() and len(b) <= 2 and a.isascii() and a.isalnum()
                    and (len(a) <= 2 or any(c.isdigit() for c in a))
                    and a.lower() not in ENGLISH_2):
                return f"{a} {b}"
    return None


def check(block, statement, options):
    reasons = []
    stem = block["stem"]
    is_tf = block["tf_mark"] is not None

    if is_tf is False:
        letters = [o["letter"] for o in block["options"]]
        if letters != ["a", "b", "c", "d"]:
            reasons.append(f"options found: {letters or 'none'} (expected a-d)")
        marked = [o for o in block["options"] if o["marked"]]
        if len(marked) != 1:
            reasons.append(f"{len(marked)} answer markers (expected 1)")
        for o in block["options"]:
            if re.search(r"\([a-d]\)", o["text"]):
                reasons.append(f"option ({o['letter']}) contains another option: layout scrambled")
    if block["stray"]:
        reasons.append(f"text between options: {block['stray']}")

    for i, line in enumerate(stem):
        s = line.strip()
        nxt = stem[i + 1].strip() if i + 1 < len(stem) else None
        if _LOST_ENDINGS.search(s):
            if not (s.endswith(":") and nxt and nxt.startswith("(")):
                reasons.append(f"lost display formula after: '{s[-40:]}'")
        elif nxt and not re.search(r"[.?!,;]$", s) and nxt[:1].isupper():
            reasons.append(f"lost display formula after: '{s[-40:]}'")
        words = s.split()
        if len(words) <= 2 and not any(re.fullmatch(r"[A-Za-z]{3,}[.?]?", w) for w in words):
            reasons.append(f"stray formula fragment: '{s}'")
        if "Which" in s and not s.rstrip().endswith("?"):
            reasons.append("question sentence is not at the end: layout scrambled")

    raw_lines = [*stem, *(o["text"] for o in block["options"]), *block["stray"]]
    raw_text = "\n".join(raw_lines)
    frac = _flattened_fraction(raw_lines)
    if frac:
        reasons.append(f"flattened fraction or matrix: '{frac}'")
    if re.search(r"\?\s*\S", raw_text.replace("?\n", "\n")):
        reasons.append("'?' inside a formula (lost square root)")

    rendered = "\n".join([statement, *options])
    for glyph, meaning in LEFTOVER_GLYPHS.items():
        if glyph in rendered:
            reasons.append(f"leftover {glyph!r}: {meaning}")
    flat = sorted(set(re.findall(r"(?<![A-Za-z\\{])[A-Za-z]{1,2}\d+\b|\b\d+[a-z]\b|[)\]][A-Za-z0-9]",
                                 rendered)))
    math = " ".join(re.findall(r"\$([^$]*)\$", rendered))
    math = re.sub(r"\\[A-Za-z]+(\{[^}]*\})?", " ", math)
    flat += re.findall(r"\b[A-Za-z]{2,3}\b", math)                # xn, Sm, AAt
    if flat:
        reasons.append(f"flattened sub/superscripts: {sorted(set(flat))}")
    odd = sorted({c for c in rendered if ord(c) > 127})
    if odd:
        reasons.append(f"unmapped glyphs: {odd}")

    return list(dict.fromkeys(reasons))


# ---------------------------------------------------------------- records

def build_problem(block, exam, year):
    is_tf = block["tf_mark"] is not None
    statement = "\n".join(render(line) for line in block["stem"])
    if is_tf:
        options = ["True", "False"]
        answer = [0 if block["tf_mark"] == "T" else 1]
    else:
        options = [render(o["text"]) for o in block["options"]]
        answer = [i for i, o in enumerate(block["options"]) if o["marked"]] or None

    reasons = check(block, statement, [] if is_tf else options)
    if answer is None:
        reasons.insert(0, "no answer found")

    return {
        "id": f"{exam.lower().replace(' ', '-')}-{year}-{block['section'].lower()}{block['number']}",
        "type": "TF" if is_tf else ("MCQ" if len(block["options"]) else "UNKNOWN"),
        "statement_latex": statement,
        "options": options,
        "answer": answer,
        "tolerance": None,
        "marks": None,
        "negative_marks": None,
        "topic_ids": [],
        "difficulty": None,
        "source": {"exam": exam, "year": year,
                   "section": block["section"], "number": block["number"]},
        "status": "needs_review" if reasons else "draft",
        "review_reasons": reasons,
        "raw_md": "\n".join(block["raw"]),
    }


def ingest(md_text, exam, year, subject):
    notation, blocks = split_paper(md_text)
    paper = {
        "exam": exam, "year": year, "subject": subject,
        "duration_min": None,   # not in the md: take from the official paper
        "scoring_rules": None,  # not in the md: take from the official paper
        "notation": [clean(line) for line in notation if line],
    }
    return {"paper": paper, "problems": [build_problem(b, exam, year) for b in blocks]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paper", type=Path)
    ap.add_argument("--exam", required=True)
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--subject", default="Mathematics")
    ap.add_argument("-o", "--out", type=Path, required=True)
    args = ap.parse_args(argv)

    result = ingest(args.paper.read_text(encoding="utf-8"), args.exam, args.year, args.subject)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    probs = result["problems"]
    review = [p for p in probs if p["status"] == "needs_review"]
    print(f"{len(probs)} problems -> {args.out}")
    print(f"{len(probs) - len(review)} clean (draft), {len(review)} need review:")
    for p in review:
        print(f"  {p['source']['section']}{p['source']['number']:>2}: {p['review_reasons'][0]}"
              + (f" (+{len(p['review_reasons']) - 1} more)" if len(p["review_reasons"]) > 1 else ""))


if __name__ == "__main__":
    main()
