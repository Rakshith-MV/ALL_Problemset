"""Running notes as a LaTeX document (the LaTeX and Overleaf links, see app/notes.py).

A note is either plain text with $maths$, or LaTeX source (it uses commands such as \\textbf or
\\begin{itemize} outside the maths). Plain text is escaped around the maths, which passes through as
it is. LaTeX source passes through whole: its headings move one level down under the note's title,
\\usepackage and similar lines move to the preamble, and environments LaTeX doesn't define (a
student's own "trap" box, say) get a plain definition so the document still compiles. Sketches
become TikZ paths drawn through the same curves as the canvas and the print view. Pasted images are
left out, with a comment where they were. The output is meant for pdfLaTeX (or Overleaf); it is not
compiled here.
"""

import re
import time

from .mathrender import MATH_RE

SKETCH_WIDTH = 1000                 # notes.SKETCH_WIDTH; the TikZ unit is a thousandth of the line width
MAX_SKETCH_H = 1350                 # in those units: about the height of an A4 text block
INK_HEX = {"ink": "1C1D1F", "blue": "2F5BD3", "red": "B3261E", "green": "1D7A46"}   # notes.INKS, for paper

_TEXT_ESCAPES = {
    "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "#": r"\#", "$": r"\$", "%": r"\%",
    "&": r"\&", "_": r"\_", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
}
_TEXT_ESCAPE_RE = re.compile("|".join(re.escape(c) for c in _TEXT_ESCAPES))

# Symbols students type straight from the keyboard. pdfLaTeX can't set these from UTF-8 text, so they
# become commands, in text and in maths alike (KaTeX accepts them in maths; LaTeX does not).
UNICODE_COMMANDS = {
    "≤": r"\le", "≥": r"\ge", "≠": r"\ne", "≈": r"\approx", "≡": r"\equiv", "∼": r"\sim", "≅": r"\cong",
    "→": r"\to", "←": r"\leftarrow", "↔": r"\leftrightarrow", "⇒": r"\Rightarrow", "⇐": r"\Leftarrow",
    "⇔": r"\iff", "↦": r"\mapsto", "∈": r"\in", "∉": r"\notin", "∋": r"\ni", "⊂": r"\subset",
    "⊆": r"\subseteq", "⊃": r"\supset", "⊇": r"\supseteq", "∪": r"\cup", "∩": r"\cap", "∅": r"\emptyset",
    "∀": r"\forall", "∃": r"\exists", "¬": r"\neg", "∧": r"\wedge", "∨": r"\vee", "∞": r"\infty",
    "∑": r"\sum", "∏": r"\prod", "∫": r"\int", "∂": r"\partial", "∇": r"\nabla", "√": r"\surd",
    "±": r"\pm", "∓": r"\mp", "×": r"\times", "÷": r"\div", "·": r"\cdot", "∘": r"\circ", "⊕": r"\oplus",
    "⊗": r"\otimes", "…": r"\ldots", "⋯": r"\cdots", "°": r"^\circ", "′": r"'", "ℕ": r"\mathbb{N}",
    "ℤ": r"\mathbb{Z}", "ℚ": r"\mathbb{Q}", "ℝ": r"\mathbb{R}", "ℂ": r"\mathbb{C}", "ℓ": r"\ell",
    "✓": r"\checkmark", "□": r"\square", "∎": r"\blacksquare",
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta", "ε": r"\varepsilon", "ϵ": r"\epsilon",
    "ζ": r"\zeta", "η": r"\eta", "θ": r"\theta", "ϑ": r"\vartheta", "ι": r"\iota", "κ": r"\kappa",
    "λ": r"\lambda", "μ": r"\mu", "ν": r"\nu", "ξ": r"\xi", "ο": "o", "π": r"\pi", "ρ": r"\rho",
    "σ": r"\sigma", "ς": r"\varsigma", "τ": r"\tau", "υ": r"\upsilon", "φ": r"\varphi", "ϕ": r"\phi",
    "χ": r"\chi", "ψ": r"\psi", "ω": r"\omega", "Γ": r"\Gamma", "Δ": r"\Delta", "Θ": r"\Theta",
    "Λ": r"\Lambda", "Ξ": r"\Xi", "Π": r"\Pi", "Σ": r"\Sigma", "Υ": r"\Upsilon", "Φ": r"\Phi",
    "Ψ": r"\Psi", "Ω": r"\Omega",
}
_UNICODE_RE = re.compile("|".join(map(re.escape, UNICODE_COMMANDS)))


# Beyond these, pdfLaTeX with T1 fonts sets Latin letters with accents and the usual punctuation;
# anything else (an emoji, Chinese) would stop the document compiling, so it becomes "?".
_SAFE_EXTRA = set("–—‘’“”„•")


def _symbols(s):
    s = _UNICODE_RE.sub(lambda m: r"\ensuremath{" + UNICODE_COMMANDS[m.group()] + "}", s)
    return "".join(c if ord(c) <= 0x17F or c in _SAFE_EXTRA else "?" for c in s)


# Environments that make their own display, so they can't sit inside \[ \].
_OWN_DISPLAY = re.compile(r"\s*\\begin\{(align|gather|equation|multline|flalign|alignat)\*?\}")


def math_ok(src):
    """Whether a formula is balanced enough not to break the whole document: braces, \\left /
    \\right and \\begin / \\end. (KaTeX shows such a formula in red on the site.)"""
    depth = 0
    for c in re.sub(r"\\.", "", src):
        depth += {"{": 1, "}": -1}.get(c, 0)
        if depth < 0:
            return False
    if depth:
        return False

    def count(pattern):
        return len(re.findall(pattern, src))
    return (count(r"\\left(?![a-zA-Z])") == count(r"\\right(?![a-zA-Z])")
            and count(r"\\begin\{") == count(r"\\end\{"))


def math_to_latex(src, display):
    if not math_ok(src):
        # Keep what was typed, as text, rather than leave a document that won't compile.
        tt = r"\texttt{" + text_to_latex(src.strip()) + "}"
        return f"\n\n{tt}\n\n" if display else tt
    src = _symbols(re.sub(r"(?<!\\)%", r"\\%", src))      # a bare % would comment out the closing $
    if not display:
        return "$" + src + "$"
    if _OWN_DISPLAY.match(src):
        return "\n" + src.strip() + "\n"
    return "\n\\[\n" + src.strip() + "\n\\]\n"


def text_to_latex(s):
    """Plain note text: special characters escaped, **bold**, and each line its own paragraph
    (with parskip, so a single line break can never start a paragraph with \\\\)."""
    s = _TEXT_ESCAPE_RE.sub(lambda m: _TEXT_ESCAPES[m.group()], s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = _symbols(s)
    return re.sub(r"[ \t]*\n\s*", "\n\n", s)


def body_to_latex(body):
    """A plain-text note: the text escaped around its $inline$ and $$display$$ maths."""
    tex = "".join(math_to_latex(src, display) if is_math else text_to_latex(src)
                  for is_math, display, src in _pieces(body))
    # A display belongs to the paragraph around it: no blank line just before or after it.
    tex = re.sub(r"\s*\n(\\\[|\\begin\{)", r"\n\1", tex)
    tex = re.sub(r"(\\\]|\\end\{[a-z]+\*?\})\n\s*", r"\1\n", tex)
    return re.sub(r"\n{3,}", "\n\n", tex).strip()


# ---------------------------------------------------------------- notes written in LaTeX

_COMMAND_RE = re.compile(r"\\[A-Za-z]+")
_BEGIN_RE = re.compile(r"\\begin\{([A-Za-z@]+\*?)\}")
_DEFINES_ENV_RE = re.compile(r"\\(?:re)?newenvironment\*?\{([A-Za-z@]+\*?)\}|\\newtheorem\*?\{([A-Za-z@]+\*?)\}")
_PREAMBLE_LINE_RE = re.compile(
    r"^[ \t]*\\(?:documentclass|usepackage|DeclareMathOperator|theoremstyle|newtheorem)\b.*$", re.M)
_USEPACKAGE_RE = re.compile(r"\\usepackage\s*(\[[^\]]*\])?\s*\{([^}]*)\}")
_HEADING_RE = re.compile(r"\\(subsubsection|subsection|section)\b")
_HEADING_DOWN = {"section": "subsection", "subsection": "subsubsection", "subsubsection": "paragraph"}

# Loaded by PREAMBLE (tikz brings xcolor): loading them again with other options would clash.
LOADED = {"geometry", "fontenc", "inputenc", "lmodern", "amsmath", "amssymb", "amsfonts", "amsthm",
          "mathtools", "parskip", "tikz", "pgf", "xcolor"}
# Environments LaTeX, amsmath, amsthm and tikz already define.
STANDARD_ENVS = set("""itemize enumerate description center flushleft flushright quote quotation verse
    tabular tabular* array minipage figure figure* table table* tikzpicture proof abstract verbatim verbatim*
    equation equation* align align* gather gather* multline multline* flalign flalign* alignat alignat*
    split cases matrix pmatrix bmatrix Bmatrix vmatrix Vmatrix smallmatrix aligned gathered alignedat
    subequations dcases dcases* rcases rcases* list trivlist displaymath math eqnarray eqnarray*
    tabbing thebibliography titlepage picture""".split())
# Theorem-like environments by amsthm style, given a \newtheorem when a note uses them.
THEOREMS = {"theorem": "plain", "lemma": "plain", "proposition": "plain", "corollary": "plain",
            "conjecture": "plain", "claim": "plain", "fact": "plain", "definition": "definition",
            "example": "definition", "exercise": "definition", "problem": "definition",
            "remark": "remark", "note": "remark", "observation": "remark"}


def _pieces(body):
    """[(is_math, display, source)] in order, split as the site splits it (app/mathrender.py)."""
    out, last = [], 0
    for m in MATH_RE.finditer(body or ""):
        out.append((False, False, body[last:m.start()]))
        display = m.group(1) is not None
        out.append((True, display, m.group(1) if display else m.group(2)))
        last = m.end()
    out.append((False, False, (body or "")[last:]))
    return out


def is_latex_source(body):
    """Whether a note is written in LaTeX: a command outside its maths."""
    return bool(_COMMAND_RE.search("".join(src for is_math, _d, src in _pieces(body) if not is_math)))


def _keep_package_line(line):
    """A \\usepackage line without the packages PREAMBLE loads already ("" if nothing is left)."""
    m = _USEPACKAGE_RE.search(line)
    if not m:
        return line
    names = [n.strip() for n in m.group(2).split(",") if n.strip()]
    rest = [n for n in names if n not in LOADED]
    if not rest:
        return ""
    return line if rest == names else "\\usepackage{" + ",".join(rest) + "}"


def source_to_latex(body):
    """A note written in LaTeX -> (body, preamble lines), or None when its text doesn't balance
    (braces, \\begin / \\end), which would break the whole document."""
    preamble = []
    if "\\begin{document}" in body:         # a whole document pasted in: its preamble goes to ours
        head, _, body = body.partition("\\begin{document}")
        body = body.partition("\\end{document}")[0]
        preamble += [ln.strip() for ln in head.splitlines()
                     if ln.strip() and not ln.strip().startswith(("\\documentclass", "%"))]

    def to_preamble(m):
        preamble.append(m.group(0).strip())
        return ""
    body = _PREAMBLE_LINE_RE.sub(to_preamble, body)
    pieces = _pieces(body)
    if not math_ok("".join(src for is_math, _d, src in pieces if not is_math)):
        return None
    tex = "".join(math_to_latex(src, display) if is_math else _symbols(src) for is_math, display, src in pieces)
    tex = _HEADING_RE.sub(lambda m: "\\" + _HEADING_DOWN[m.group(1)], tex)
    preamble = [ln for ln in (_keep_package_line(ln) for ln in preamble if not ln.startswith("\\documentclass")) if ln]
    return re.sub(r"\n{3,}", "\n\n", tex).strip(), preamble


def environment_definitions(texts, preamble):
    """Definitions for the environments the notes use that nothing defines: theorem-like names get a
    \\newtheorem, anything else a plain indented block. Each is skipped if it turns out to exist."""
    used = dict.fromkeys(name for t in texts for name in _BEGIN_RE.findall(t))
    defined = {a or b for t in [*texts, *preamble] for a, b in _DEFINES_ENV_RE.findall(t)}
    out = []
    for name in used:
        if name in STANDARD_ENVS or name in defined:
            continue
        base = name.rstrip("*")
        if base in THEOREMS:
            star = "*" if name.endswith("*") else ""
            out.append(f"\\theoremstyle{{{THEOREMS[base]}}}\\ifcsname {name}\\endcsname\\else"
                       f"\\newtheorem{star}{{{name}}}{{{base.capitalize()}}}\\fi")
        else:
            out.append(f"\\ifcsname {name}\\endcsname\\else\\newenvironment{{{name}}}"
                       f"{{\\begin{{quote}}}}{{\\end{{quote}}}}\\fi")
    if out:
        out.insert(0, "% Environments your notes use that LaTeX doesn't define; restyle them here.")
    return out


# ---------------------------------------------------------------- sketches

def _n(v):
    return f"{round(v, 1):g}"


def _pt(x, y):
    return f"({_n(x)},{_n(y)})"


def stroke_tikz(s):
    """One stroke: the canvas's quadratic curves through the midpoints, as exact cubic Béziers."""
    p, opts = s["p"], f"nb{s['c']}, line width={_n(s['w'])}\\nbunit"
    if len(p) == 2:
        return f"\\fill[nb{s['c']}] {_pt(p[0], p[1])} circle[radius={_n(s['w'] / 2)}\\nbunit];"
    parts, cur = [_pt(p[0], p[1])], (p[0], p[1])
    for i in range(2, len(p) - 2, 2):
        cx, cy = p[i], p[i + 1]
        ex, ey = (p[i] + p[i + 2]) / 2, (p[i + 1] + p[i + 3]) / 2
        a = (cur[0] + 2 / 3 * (cx - cur[0]), cur[1] + 2 / 3 * (cy - cur[1]))
        b = (ex + 2 / 3 * (cx - ex), ey + 2 / 3 * (cy - ey))
        parts.append(f".. controls {_pt(*a)} and {_pt(*b)} .. {_pt(ex, ey)}")
        cur = (ex, ey)
    parts.append(f"-- {_pt(p[-2], p[-1])}")
    return f"\\draw[{opts}] " + " ".join(parts) + ";"


def sketch_tikz(sketch):
    """A page's strokes as a tikzpicture the width of the text, cropped above and below the ink."""
    strokes = (sketch or {}).get("strokes") or []
    if not strokes:
        return ""
    top = max(0, min(min(s["p"][1::2]) - s["w"] for s in strokes) - 20)
    bottom = max(max(s["p"][1::2]) + s["w"] for s in strokes) + 20
    # A picture can't break across pages, so a very tall sketch is scaled to fit one.
    fit = f", scale={MAX_SKETCH_H / (bottom - top):.3f}" if bottom - top > MAX_SKETCH_H else ""
    lines = ["\\begin{center}",
             f"\\begin{{tikzpicture}}[x=\\nbunit, y=-1\\nbunit, line cap=round, line join=round{fit}]",
             f"\\useasboundingbox (0,{_n(top)}) rectangle ({SKETCH_WIDTH},{_n(bottom)});"]
    lines += [stroke_tikz(s) for s in strokes]
    lines += ["\\end{tikzpicture}", "\\end{center}"]
    return "\n".join(lines)


PREAMBLE = r"""\documentclass[11pt]{article}
\usepackage[a4paper, margin=2.5cm]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage{amsmath, amssymb, amsthm, mathtools}
\usepackage{parskip}
\usepackage{tikz}
""" + "".join(f"\\definecolor{{nb{name}}}{{HTML}}{{{hex_}}}\n" for name, hex_ in INK_HEX.items()) + r"""\newlength{\nbunit}
\setlength{\nbunit}{0.001\linewidth}   % sketches are 1000 units wide
% Shorthands KaTeX knows that LaTeX doesn't; kept only if not already defined.
\providecommand{\R}{\mathbb{R}}
\providecommand{\N}{\mathbb{N}}
\providecommand{\Z}{\mathbb{Z}}
\providecommand{\Q}{\mathbb{Q}}
\providecommand{\C}{\mathbb{C}}
"""


def document(notes, title="Running notes", author=""):
    """notes: [{title, body, sketch, images (count), source (label or None)}] -> the .tex source."""
    bodies, extra = [], []
    for note in notes:
        body = note.get("body") or ""
        converted = source_to_latex(body) if is_latex_source(body) else None
        if converted:
            bodies.append(converted[0])
            extra += converted[1]
        else:
            bodies.append(body_to_latex(body))
    extra = list(dict.fromkeys(extra))          # two notes loading the same package load it once
    extra += environment_definitions(bodies, extra)

    out = [f"% {title}, exported from Math Practice on {time.strftime('%Y-%m-%d')}.",
           "% Compile with pdfLaTeX, or upload this file to Overleaf. Pasted images are not included.",
           PREAMBLE + "".join(ln + "\n" for ln in extra),
           f"\\title{{{text_to_latex(title)}}}",
           f"\\author{{{text_to_latex(author)}}}",
           "\\date{\\today}",
           "",
           "\\begin{document}",
           "\\maketitle"]
    if len(notes) >= 5:
        out.append("\\tableofcontents")
    if not notes:
        out.append("No running notes yet.")
    for note, body in zip(notes, bodies):
        out += ["", f"\\section{{{body_to_latex(note['title']) or 'Untitled'}}}"]
        if note.get("source"):
            out.append(f"{{\\small\\itshape From {text_to_latex(note['source'])}\\par}}")
        if body:
            out += ["", body]
        tikz = sketch_tikz(note.get("sketch"))
        if tikz:
            out += ["", tikz]
        if note.get("images"):
            n = note["images"]
            out.append(f"% {n} pasted image{'s' if n != 1 else ''} left out here.")
    out += ["", "\\end{document}", ""]
    return "\n".join(out)
