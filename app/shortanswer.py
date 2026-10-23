"""Grading short-answer (SA) questions: a typed expression, number, list or interval.

A problem's `answer` is a list of strings: the answer shown to students, then any other
forms to accept. A response is correct when it matches one of them. Two texts match when

  - they are the same after tidying (LaTeX commands, spaces, `$`, case, a leading "x=" go),
  - they are comma-separated lists with the same items in any order ("376, 625" = "625,376";
    "\\pm\\pi/2" counts as the two items "\\pi/2" and "-\\pi/2"), or
  - each item is a number or expression that evaluates to the same value
    (1/2 = 0.5 = \\frac{2}{4}; 4^{2023} = 4^2023; \\ln 4-\\ln 3 = 2\\ln 2-\\ln 3; 9! = 362880).

Expressions may use + - * / ^ ! and brackets, pi, e, gamma, sqrt, ln, exp, sin, cos, tan, and
letters as variables (n, r, alpha, ...). An expression with variables is judged equal when it
gives the same value as the other at several test values, so 3^{n-1}/2^{n-2} = 2*(3/2)^(n-1).
A bare "1,-3,4" also matches a key written "(1,-3,4)".

Text that isn't an expression (an interval, a sentence) is compared as tidied text, so list
other wordings as extra accepted answers.
"""

import math
import re
from fractions import Fraction

MAX_LEN = 200               # characters accepted in an answer
_MAX_BITS = 200_000         # largest exact integer we are willing to build (4^2023 is ~4000 bits)
_MAX_FACTORIAL = 3000
_TRIALS = 3                 # test values tried for an expression with variables

_UNICODE = (("−", "-"), ("–", "-"), ("—", "-"), ("×", "*"), ("·", "*"), ("⋅", "*"), ("÷", "/"), ("⁄", "/"),
            ("≤", "<="), ("≥", ">="), ("±", "+-"), ("π", "pi"), ("∞", "inf"), ("√", "sqrt"), ("∫", "int"),
            ("∏", "prod"), ("∈", "in"), ("γ", "gamma"), ("λ", "lambda"), ("α", "alpha"), ("β", "beta"),
            ("δ", "delta"), ("ε", "epsilon"), ("θ", "theta"), ("μ", "mu"), ("φ", "phi"), ("σ", "sigma"),
            ("Σ", "sigma"), ("ω", "omega"), ("“", ""), ("”", ""), ("’", "'"))
_STYLE_COMMANDS = re.compile(r"\\(?:left|right|bigg?|displaystyle|mathrm|mathbb|mathbf|text|operatorname)(?![a-z])")
_FRAC = re.compile(r"\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}")
_SQRT = re.compile(r"\\sqrt\s*\{([^{}]*)\}")
_OVERLINE = re.compile(r"\\(?:overline|bar)\s*\{([^{}]*)\}")
_SCRIPT = re.compile(r"([\^_])\s*\{([^{}]*)\}")
_SIMPLE_SCRIPT = re.compile(r"([\^_])\(([a-z0-9]+)\)")
_VAR_EQ = re.compile(r"^[a-z]=(?!=)")
_NAMED = (("pm", "+-"), ("cdot", "*"), ("times", "*"), ("pi", "pi"), ("infty", "inf"), ("ln", "ln"),
          ("leq", "<="), ("le", "<="), ("geq", ">="), ("ge", ">="), ("to", "->"))


def normalise(text):
    """The comparison form of an answer: lower case, LaTeX and spacing removed."""
    s = str(text).strip().lower().replace("$", "")
    for old, new in _UNICODE:
        s = s.replace(old, new)
    s = _STYLE_COMMANDS.sub("", s).replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    previous = None
    while previous != s:                    # innermost braces first, so nested fractions and roots unwrap
        previous = s
        s = _SCRIPT.sub(r"\1(\2)", s)
        s = _FRAC.sub(r"(\1)/(\2)", s)
        s = _SQRT.sub(r"sqrt(\1)", s)
        s = _OVERLINE.sub(r"cl(\1)", s)
    s = _SIMPLE_SCRIPT.sub(r"\1\2", s)
    for command, plain in _NAMED:
        s = re.sub(r"\\" + command + r"(?![a-z])", plain, s)
    s = re.sub(r"\\sqrt(?![a-z])", "sqrt", s)
    s = re.sub(r"infinity|infty", "inf", s).replace("_", "")      # "y_0" and "y0" are the same answer
    s = re.sub(r"\\[,;:! ]", "", s).replace("\\", "").replace("{", "").replace("}", "")
    s = re.sub(r"\s+(?:and|or)\s+|;", ",", s)
    s = re.sub(r"\s+", "", s)
    return s.strip(",.")


# ------------------------------------------------------------------ lists

def _split_top(s):
    """Split on commas that aren't inside brackets, so "[-2,1]" and "(1,2)" stay whole."""
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(s):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif ch == "," and depth <= 0:
            parts.append(s[start:i])
            start = i + 1
    parts.append(s[start:])
    return [p for p in parts if p]


def _items(normalised):
    """The separate answers in a normalised text; "+-x" stands for x and -x."""
    items = []
    for piece in _split_top(normalised):
        piece = _VAR_EQ.sub("", piece)
        if piece.startswith("+-") and len(piece) > 2:
            rest = piece[2:]
            items += [rest, f"-({rest})" if re.search(r"[+-]", rest) else "-" + rest]
        else:
            items.append(piece)
    return items


def _wrapped(s):
    """Is the whole text one bracketed group, like "(1,-3,4)"?"""
    if not (s.startswith("(") and s.endswith(")")):
        return False
    depth = 0
    for i, ch in enumerate(s):
        depth += ch == "("
        depth -= ch == ")"
        if depth == 0 and i < len(s) - 1:
            return False
    return True


# ------------------------------------------------------------------ evaluating expressions

class _NotANumber(Exception):
    pass


_FUNCTIONS = {"sqrt": None, "ln": None, "exp": None, "sin": None, "cos": None, "tan": None}
_CONSTANTS = {"pi": math.pi, "e": math.e, "gamma": 0.5772156649015329, "inf": math.inf}
_GREEK = ("alpha", "beta", "delta", "epsilon", "theta", "lambda", "mu", "phi", "sigma", "omega")
_NAMES = sorted([*_FUNCTIONS, *_CONSTANTS, *_GREEK], key=len, reverse=True)
_TOKEN = re.compile(r"\d+(?:\.\d+)?|[a-z]+|[-+*/^()!]")


def _tokens(text):
    """Numbers, operators, known names and single letters; None if the text has anything else."""
    raw = _TOKEN.findall(text)
    if not raw or "".join(raw) != text:
        return None
    out = []
    for tok in raw:
        if not tok[0].isalpha():
            out.append(tok)
            continue
        i = 0
        while i < len(tok):                 # "pir" is pi*r, "2alpha" is 2*alpha; unknown letters stand alone
            name = next((n for n in _NAMES if tok.startswith(n, i)), tok[i])
            out.append(name)
            i += len(name)
    return out


def _is_variable(tok):
    return tok[0].isalpha() and tok not in _FUNCTIONS and tok not in _CONSTANTS


class _Parser:
    """expr := term (+|- term)*; term := unary (*|/ unary | unary)*; power is right-associative."""

    def __init__(self, tokens, env):
        self.tokens, self.env, self.pos = tokens, env, 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self):
        tok = self.peek()
        self.pos += 1
        return tok

    def parse(self):
        value = self.expr()
        if self.peek() is not None:
            raise _NotANumber
        return value

    def expr(self):
        value = self.term()
        while self.peek() in ("+", "-"):
            value = value + self.term() if self.take() == "+" else value - self.term()
        return value

    def term(self):
        value = self.unary()
        while True:
            tok = self.peek()
            if tok in ("*", "/"):
                self.take()
                rhs = self.unary()
                if tok == "/":
                    if rhs == 0:
                        raise _NotANumber
                    value = value / rhs
                else:
                    value = value * rhs
            elif tok == "(" or (tok and tok[0].isalpha()):      # 2pi, 3(x+1), (1)(2), nr
                value = value * self.unary()
            else:
                return value

    def unary(self):
        tok = self.peek()
        if tok in ("-", "+"):
            self.take()
            value = self.unary()
            return -value if tok == "-" else value
        return self.power()

    def power(self):
        base = self.postfix()
        if self.peek() == "^":
            self.take()
            return _pow(base, self.unary())
        return base

    def postfix(self):
        value = self.atom()
        while self.peek() == "!":
            self.take()
            value = _factorial(value)
        return value

    def atom(self):
        tok = self.take()
        if tok is None:
            raise _NotANumber
        if tok[0].isdigit():
            return Fraction(tok)
        if tok == "(":
            value = self.expr()
            if self.take() != ")":
                raise _NotANumber
            return value
        if tok in _FUNCTIONS:
            return _apply(tok, self.postfix())              # sqrt2, sqrt(2), ln4, tan(alpha/2)
        if tok in _CONSTANTS:
            return _CONSTANTS[tok]
        if tok in self.env:
            return self.env[tok]
        raise _NotANumber


def _pow(base, exp):
    if isinstance(base, Fraction) and isinstance(exp, Fraction) and exp.denominator == 1:
        n = int(exp)
        size = max(base.numerator.bit_length(), base.denominator.bit_length()) * abs(n)
        if size <= _MAX_BITS:
            if base == 0 and n < 0:
                raise _NotANumber
            return base ** n
    try:
        result = float(base) ** float(exp)
    except (OverflowError, ZeroDivisionError, ValueError):
        raise _NotANumber
    if isinstance(result, complex):
        raise _NotANumber
    return result


def _factorial(value):
    """n! for a whole number; for any other value (a variable's test value) the gamma function."""
    if isinstance(value, Fraction) and value.denominator == 1 and 0 <= value <= _MAX_FACTORIAL:
        return Fraction(math.factorial(int(value)))
    if not -1 < float(value) <= 170:
        raise _NotANumber
    return math.gamma(float(value) + 1)


def _apply(name, value):
    if name == "sqrt":
        if value < 0:
            raise _NotANumber
        if isinstance(value, Fraction):
            top, bottom = math.isqrt(value.numerator), math.isqrt(value.denominator)
            if top * top == value.numerator and bottom * bottom == value.denominator:
                return Fraction(top, bottom)
        return math.sqrt(value)
    if name == "ln":
        if value <= 0:
            raise _NotANumber
        return math.log(value)
    return {"exp": math.exp, "sin": math.sin, "cos": math.cos, "tan": math.tan}[name](float(value))


def _value(tokens, env):
    try:
        return _Parser(tokens, env).parse()
    except (_NotANumber, OverflowError, ValueError, ZeroDivisionError, RecursionError):
        return None


def _close(x, y):
    if isinstance(x, Fraction) and isinstance(y, Fraction):
        return x == y
    try:
        return math.isclose(float(x), float(y), rel_tol=1e-9, abs_tol=1e-12)
    except OverflowError:
        return False


def _test_values(names, trial):
    return {n: Fraction(13 * i + 5 * trial * trial + 7 * trial + 3, 4 + i + trial) for i, n in enumerate(names)}


def _same_item(a, b):
    if a == b or a.replace("*", "") == b.replace("*", ""):
        return True
    ta, tb = _tokens(a), _tokens(b)
    if ta is None or tb is None:
        return False
    names = sorted({t for t in ta + tb if _is_variable(t)})
    for trial in range(_TRIALS if names else 1):
        env = _test_values(names, trial)
        x, y = _value(ta, env), _value(tb, env)
        if x is None or y is None or not _close(x, y):
            return False
    return True


# ------------------------------------------------------------------ public

def _same_items(a, b):
    left, right = _items(a), _items(b)
    if len(left) != len(right):
        return False
    unused = list(right)
    for item in left:
        hit = next((o for o in unused if _same_item(item, o)), None)
        if hit is None:
            return False
        unused.remove(hit)
    return True


def matches(response, accepted):
    """Do two answer texts say the same thing?"""
    a, b = normalise(response), normalise(accepted)
    if not a or not b:
        return False
    if a == b or _same_items(a, b):
        return True
    if _wrapped(b) and not _wrapped(a):         # "1,-3,4" for a key "(1,-3,4)"
        return _same_items(f"({a})", b)
    if _wrapped(a) and not _wrapped(b):
        return _same_items(a, f"({b})")
    return False


def grade(problem, response):
    """True/False for a typed answer, None when blank or unusable."""
    text = response[0] if isinstance(response, list) and response else response
    if not isinstance(text, str) or not text.strip():
        return None
    if len(text) > MAX_LEN:
        return None
    return any(matches(text, str(a)) for a in problem["answer"])
