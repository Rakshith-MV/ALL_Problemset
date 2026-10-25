"""Typeset the questions' maths ahead of time, so pages arrive ready to read.

When the papers are synced, every formula in the questions that isn't typeset yet is run through the
bundled KaTeX (app/static/katex) with Node, and the HTML is kept in papers.math_html. The `tex`
template filter then sends that HTML instead of a bare .math span, and the browser only loads KaTeX
for what is left: text typed by students (notebook, community answers) and the Review preview.

Node is optional. Without it nothing is pre-rendered and the browser typesets everything, as before.
export-web copies the table, so a site built from an exported papers.db gets the typeset maths
even where Node isn't installed.
"""

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

KATEX_JS = Path(__file__).resolve().parent / "static" / "katex" / "katex.min.js"

# Same split as the browser (static/js/common.js): $$display$$ first, then $inline$.
MATH_RE = re.compile(r"\$\$([\s\S]+?)\$\$|\$([^$]+?)\$")

# Options match common.js renderMath, so a pre-rendered formula looks the same as one typeset in the browser.
NODE_SCRIPT = r"""
const katex = require(process.argv[1]);
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => { input += chunk; });
process.stdin.on("end", () => {
  const out = JSON.parse(input).map(([tex, display]) => {
    try {
      return katex.renderToString(tex, { displayMode: display, throwOnError: false, output: "html" });
    } catch (e) {
      return null;
    }
  });
  process.stdout.write(JSON.stringify(out));
});
"""


def key(body, display):
    return hashlib.sha1(f"{int(bool(display))}\0{body}".encode("utf-8")).hexdigest()


def formulas(text):
    for m in MATH_RE.finditer(text or ""):
        display = m.group(1) is not None
        yield (m.group(1) if display else m.group(2)), display


def _question_texts(conn):
    for row in conn.execute("SELECT statement_latex, options, solution_latex, hint_latex FROM papers.problem "
                            "WHERE paper_id IN (SELECT id FROM papers.paper WHERE active = 1)"):
        yield row["statement_latex"]
        yield from json.loads(row["options"] or "[]")
        yield row["solution_latex"]
        yield row["hint_latex"]


def render(items, timeout=300):
    """[(tex, display)] -> [html or None], or None when Node isn't available."""
    if not items:
        return []
    node = shutil.which("node")
    if not node:
        return None
    proc = subprocess.run([node, "-e", NODE_SCRIPT, str(KATEX_JS)], input=json.dumps(items),
                          capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError(f"KaTeX via Node failed: {proc.stderr.strip()[:500]}")
    return json.loads(proc.stdout)


def render_missing(conn):
    """Typeset the questions' formulas that aren't stored yet and drop ones no question uses any more.
    Returns how many were added, or None if Node isn't available (then nothing changes)."""
    wanted = {}
    for text in _question_texts(conn):
        for body, display in formulas(text):
            wanted.setdefault(key(body, display), (body, display))
    have = {r[0] for r in conn.execute("SELECT key FROM papers.math_html")}
    todo = [(k, v) for k, v in wanted.items() if k not in have]
    if todo:
        html = render([list(v) for _, v in todo])
        if html is None:
            return None
        conn.executemany("INSERT OR REPLACE INTO papers.math_html (key, html) VALUES (?, ?)",
                         [(k, h) for (k, _), h in zip(todo, html) if h])
    stale = have - wanted.keys()
    if stale:
        conn.executemany("DELETE FROM papers.math_html WHERE key = ?", [(k,) for k in stale])
    conn.commit()
    return len(todo)
