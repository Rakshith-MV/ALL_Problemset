"""Lookup tables for repairing math glyphs mangled by PDF-to-markdown extraction.

The TIFR/JAM/GATE PDFs use TeX math fonts (cmsy, cmex). Extractors that ignore
the font encoding decode those glyphs as unrelated Latin-1 / Latin Extended
letters. The tables below map each mis-decoded glyph back to LaTeX.
"""

# Private-use glyph that marks the correct MCQ option in the answer-key PDF.
ANSWER_MARKER = ""

# Multi-character sequences, replaced before single glyphs.
SEQUENCES = [
    ("ÞÑ", r" \mapsto "),
    ("ãÑ", r" \hookrightarrow "),
    ("Ñ8", r" \to \infty "),
    ("ř8 n“1", r" \sum_{n=1}^{\infty} "),
]

# Single mis-decoded glyph -> LaTeX. Spaces keep commands from fusing with
# neighbouring letters (e.g. "\inR").
GLYPHS = {
    "“": " = ",
    "Ñ": r" \to ",
    "´": " - ",
    "`": " + ",
    "ą": " > ",
    "ă": " < ",
    "ď": r" \le ",
    "ě": r" \ge ",
    "‰": r" \ne ",
    "Ă": r" \subset ",
    "¨": r" \cdot ",
    "ř": r" \sum ",
    "ś": r" \prod ",
    "‚": "",            # bullet in the Notation block
    "": r"\ell ",
    "θ": r"\theta ",
    "π": r"\pi ",
    "ω": r"\omega ",
}

# Glyph-letter bracket pairs: p...q -> ( ), r...s -> [ ], t...u -> { }.
BRACKETS = {
    "p": ("(", ")", "q"),
    "r": ("[", "]", "s"),
    "t": (r"\{", r"\}", "u"),
}

# Glyphs that survive cleaning only when the formula around them is broken
# (big delimiters, radicals, flattened sum/product limits). Any of these left
# in a record sends it to review.
LEFTOVER_GLYPHS = {
    "¯": "big right parenthesis or bar",
    "ˆ": "big left parenthesis",
    "˙": "big right parenthesis",
    "ˇ": "big vertical bar",
    r"\sum": "sum with flattened limits",
    r"\prod": "product with flattened limits",
    ANSWER_MARKER: "answer marker in text",
}

# Words typeset upright in math mode.
MATH_FUNCTIONS = {
    "lim": r"\lim", "sin": r"\sin", "cos": r"\cos", "tan": r"\tan",
    "sec": r"\sec", "cot": r"\cot", "exp": r"\exp", "log": r"\log",
    "det": r"\det", "dim": r"\dim", "ker": r"\ker",
    "trace": r"\operatorname{trace}", "rank": r"\operatorname{rank}",
    "Id": r"\mathrm{Id}",
}

# Two-letter English words; any other two-letter token is treated as math (xn, Sm, Up).
ENGLISH_2 = {
    "of", "to", "in", "is", "it", "if", "on", "or", "at", "as", "be", "by",
    "an", "no", "so", "we", "up", "do", "he", "me", "my", "us", "am", "i.e.",
}
