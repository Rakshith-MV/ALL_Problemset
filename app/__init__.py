"""GS Practice: Flask app for the problem bank, practice, mocks and review, across subjects.

Run:   .venv/Scripts/python flask_app.py      (http://127.0.0.1:8000)
Sync:  .venv/Scripts/flask --app app sync     (normally automatic, see papers.py)
"""

import datetime
import os
import re
import secrets
import sqlite3
import time
from datetime import timedelta
from pathlib import Path

import click
from flask import Flask, g, has_app_context, session
from flask_login import LoginManager
from markupsafe import Markup, escape

from . import cache, db
from .mathrender import MATH_RE, key as math_key
from .papers import PaperSync

ROOT = Path(__file__).resolve().parent.parent

LETTERS = "abcdefgh"
DIFFICULTY = ["", "Easy", "Medium", "Hard"]
TYPE_NAMES = {"MCQ": "Multiple choice", "MSQ": "Multiple select", "NAT": "Numerical", "TF": "True/False",
              "SA": "Short answer"}
STATUS_LABEL = {"needs_review": "Needs review", "draft": "Draft", "published": "Published"}

# MATH_RE (the $$display$$ / $inline$ split) is shared with the pre-renderer, app/mathrender.py.


def _text_html(s):
    s = str(escape(s))
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return s.replace("\n", "<br>")


def _typeset():
    """This request's map of pre-rendered formulas (app/mathrender.py), or {} outside a request."""
    if not has_app_context():
        return {}
    if "math_html" not in g:
        conn = db.get_db()
        try:
            g.math_html = cache.memo(conn, "math_html",
                                     lambda: dict(conn.execute("SELECT key, html FROM papers.math_html")))
        except sqlite3.OperationalError:
            g.math_html = {}
    return g.math_html


def tex(src):
    """Text with $...$ / $$...$$ -> HTML. Formulas typeset when the papers were synced come out ready;
    the rest are left in .math spans for KaTeX in the browser (static/js/common.js)."""
    if not src:
        return Markup("")
    typeset = _typeset()
    out, last = [], 0
    for m in MATH_RE.finditer(src):
        out.append(_text_html(src[last:m.start()]))
        display = m.group(1) is not None
        body = m.group(1) if display else m.group(2)
        html = typeset.get(math_key(body, display))
        if html:
            out.append(f'<span class="math" data-display="{int(display)}" data-rendered="1">{html}</span>')
        else:
            out.append(f'<span class="math" data-display="{int(display)}">{escape(body)}</span>')
        last = m.end()
    out.append(_text_html(src[last:]))
    return Markup("".join(out))


def duration(sec):
    sec = max(0, round(sec or 0))
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def answer_text(problem, answer, key=False):
    """An answer as text. key=True is for the correct answer: a NAT with a tolerance shows
    the whole accepted range ("0.55 to 0.59"), not just its middle."""
    if answer is None or answer == [] or answer == "":
        return "—"
    if problem["type"] == "SA":
        # The key is typeset ($maths$); a student's own text is shown as typed.
        text = str(answer[0] if isinstance(answer, list) else answer)
        return tex(text) if key else text
    if problem["type"] == "NAT":
        value = answer[0] if isinstance(answer, list) else answer
        tol = problem.get("tolerance")
        if key and tol and isinstance(value, (int, float)):
            return f"{value - tol:g} to {value + tol:g}"
        return f"{value:g}" if isinstance(value, float) else str(value)
    items = answer if isinstance(answer, list) else [answer]
    if not all(isinstance(i, int) and 0 <= i < len(LETTERS) for i in items):
        return ", ".join(str(i) for i in items)
    if problem["type"] == "TF":
        return "True" if items[0] == 0 else "False"
    return ", ".join(f"({LETTERS[i]})" for i in items)


def source_label(problem):
    s = problem["source"]
    return f"{s['exam']} {s['year']} · {s['section']}{s['number']}"


def localtime(ts):
    return time.strftime("%d %b %Y, %H:%M", time.localtime(ts)) if ts else ""


IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30), "IST")


def ist(stamp, fmt="%d %b %Y, %H:%M IST"):
    """A UTC 'YYYY-MM-DD HH:MM:SS' stamp from SQLite, shown in Indian Standard Time."""
    if not stamp:
        return ""
    t = datetime.datetime.strptime(stamp[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=datetime.timezone.utc)
    return t.astimezone(IST).strftime(fmt)


def filesize(n):
    n = n or 0
    for unit in ("bytes", "KB", "MB"):
        if n < 1024 or unit == "MB":
            return f"{n:.0f} {unit}" if unit == "bytes" else f"{n:.1f} {unit}"
        n /= 1024


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(16),
        ADMIN_TOKEN=os.environ.get("ADMIN_TOKEN", "dev"),
        DATABASE=str(ROOT / "data" / "app.db"),    # accounts, attempts, notebooks, bookmarks, threads
        PAPERS_DATABASE=None,                      # papers, topics, questions; default: papers.db beside DATABASE
        PAPERS_DIR=str(ROOT / "data" / "papers"),
        SUBJECTS_FILE=str(ROOT / "data" / "subjects.yaml"),   # subjects and their topic trees
        BLUEPRINT_DIR=str(ROOT / "data" / "blueprints"),
        NOTES_DIR=str(ROOT / "data" / "notes"),    # notebook images, one folder per user
        SYNC_INTERVAL=1.0,
        PRERENDER_MATH=True,                       # typeset the questions' maths at sync time (needs Node)
        MAX_CONTENT_LENGTH=2 * 1024 * 1024,        # paper uploads
        PERMANENT_SESSION_LIFETIME=timedelta(days=365),
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_HTTPONLY=True,
        GOOGLE_CLIENT_ID=os.environ.get("GOOGLE_CLIENT_ID"),
        GOOGLE_CLIENT_SECRET=os.environ.get("GOOGLE_CLIENT_SECRET"),
        # Static files are linked with ?v=<modified time> (see static_version below), so browsers may
        # keep them for a year: an edited file gets a new URL.
        SEND_FILE_MAX_AGE_DEFAULT=365 * 24 * 3600,
    )
    if not os.environ.get("SECRET_KEY") and test_config is None:
        # A random key logs everyone out on restart; keep a stable one in data/.
        key_file = ROOT / "data" / ".secret_key"
        if not key_file.exists():
            key_file.write_text(secrets.token_hex(32))
        app.config["SECRET_KEY"] = key_file.read_text().strip()
    if os.environ.get("BEHIND_PROXY"):
        from werkzeug.middleware.proxy_fix import ProxyFix
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
        app.config["SESSION_COOKIE_SECURE"] = True
        app.config["REMEMBER_COOKIE_SECURE"] = True
    if test_config:
        app.config.update(test_config)

    sync = PaperSync(app.config["PAPERS_DIR"], app.config["SUBJECTS_FILE"], app.config["SYNC_INTERVAL"],
                     app.config["PRERENDER_MATH"])
    app.extensions["paper_sync"] = sync

    app.teardown_appcontext(db.close_db)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        from .models import User
        row = db.get(db.get_db(), "user", int(user_id))
        return User(row) if row else None

    if app.config["GOOGLE_CLIENT_ID"] and app.config["GOOGLE_CLIENT_SECRET"]:
        from authlib.integrations.flask_client import OAuth
        oauth = OAuth(app)
        oauth.register(
            name="google",
            client_id=app.config["GOOGLE_CLIENT_ID"],
            client_secret=app.config["GOOGLE_CLIENT_SECRET"],
            server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
            client_kwargs={"scope": "openid email profile"},
        )
        app.extensions["google_oauth"] = oauth
    else:
        app.extensions["google_oauth"] = None

    from . import compress
    compress.init_app(app)

    @app.before_request
    def before():
        if "cid" not in session:
            session["cid"] = secrets.token_hex(12)
            session.permanent = True
        g.cid = session["cid"]
        sync.maybe_sync(db.get_db())

    @app.url_defaults
    def static_version(endpoint, values):
        """Add ?v=<modified time> to static URLs, so a long browser cache never serves a stale file."""
        if endpoint == "static" and "filename" in values and "v" not in values:
            try:
                values["v"] = int(os.stat(Path(app.static_folder) / values["filename"]).st_mtime)
            except OSError:
                pass

    app.add_template_filter(tex)
    app.add_template_filter(duration)
    app.add_template_filter(localtime)
    app.add_template_filter(ist)
    app.add_template_filter(filesize)
    app.add_template_global(answer_text)
    app.add_template_global(source_label)
    app.jinja_env.globals.update(LETTERS=LETTERS, DIFFICULTY=DIFFICULTY,
                                 TYPE_NAMES=TYPE_NAMES, STATUS_LABEL=STATUS_LABEL)

    @app.context_processor
    def google_oauth_flag():
        return {"google_oauth_enabled": app.extensions.get("google_oauth") is not None}

    from .views import bp
    app.register_blueprint(bp)

    from .auth import bp as auth_bp
    app.register_blueprint(auth_bp)

    from .notes import bp as notes_bp
    app.register_blueprint(notes_bp)

    from .bookmarks import bp as bookmarks_bp
    app.register_blueprint(bookmarks_bp)

    from .community import bp as community_bp, header_state
    app.register_blueprint(community_bp)
    app.context_processor(header_state)

    from .reports import bp as reports_bp
    app.register_blueprint(reports_bp)

    from . import sitestats
    app.register_blueprint(sitestats.bp)
    app.after_request(sitestats.track)

    from . import settings
    app.register_blueprint(settings.bp)
    app.context_processor(lambda: {"settings": settings.current()})

    from . import subjects
    app.register_blueprint(subjects.bp)
    app.context_processor(subjects.template_context)

    @app.cli.command("sync")
    @click.option("--reset", is_flag=True, help="Delete the database first (also deletes attempts and mocks).")
    def sync_command(reset):
        """Import data/papers/*.md into the database now."""
        papers_db = app.config["PAPERS_DATABASE"] or db.default_papers_path(app.config["DATABASE"])
        if reset:
            for f in (Path(app.config["DATABASE"]), Path(papers_db)):
                if f.exists():
                    f.unlink()
        conn = db.connect(app.config["DATABASE"], app.config["PAPERS_DATABASE"])
        sync.maybe_sync(conn, force=True)
        for f in sync.report["files"]:
            if f["ok"]:
                click.echo(f"ok    {f['file']}: {f['questions']} questions "
                           f"(new {f['inserted']}, updated {f['refreshed']}, kept edits {f['kept_edits']}, "
                           f"hidden {f['hidden']})")
                for w in f["warnings"]:
                    click.echo(f"      warning: {w}")
            else:
                click.echo(f"ERROR {f['file']}: {f['error']}")
        counts = dict(conn.execute("SELECT status, COUNT(*) FROM problem GROUP BY status").fetchall())
        click.echo(f"problems by status: {counts}")
        math = sync.report.get("math")
        click.echo("maths typeset ahead: Node not found, the browser will typeset it" if math is None
                   else f"maths typeset ahead: {math}" + (" new formulas" if isinstance(math, int) else ""))
        conn.close()

    @app.cli.command("export-web")
    @click.option("--out", type=click.Path(dir_okay=False), default=None,
                  help="Where to write it (default: papers_web.db beside papers.db).")
    def export_web_command(out):
        """Write papers_web.db: just the published questions, for the website."""
        from .papers import export_web
        papers_db = Path(app.config["PAPERS_DATABASE"] or db.default_papers_path(app.config["DATABASE"]))
        db.connect(app.config["DATABASE"], app.config["PAPERS_DATABASE"]).close()      # migrate an old app.db first
        target = Path(out) if out else papers_db.with_name("papers_web.db")
        counts = export_web(papers_db, target)
        click.echo(f"wrote {target}: {counts['problems']} questions in {counts['papers']} papers, "
                   f"{counts['topics']} topics ({counts['left_out']} not published, left out)")
        click.echo(f"typeset formulas included: {counts['math']}")
        click.echo("Upload it to the website's data folder as papers.db.")

    @app.cli.command("compact-notes")
    def compact_notes_command():
        """Store every sketch in the compact form (app/notes.py pack_sketch). Safe to run again."""
        import json
        from . import notes
        conn = db.connect(app.config["DATABASE"], app.config["PAPERS_DATABASE"])
        before = conn.execute("SELECT COALESCE(SUM(LENGTH(sketch)), 0) FROM note_page").fetchone()[0]
        changed = 0
        for row in conn.execute("SELECT id, sketch FROM note_page WHERE sketch LIKE '%\"p\":%'").fetchall():
            sketch = notes.unpack_sketch(json.loads(row["sketch"]))
            packed = notes.pack_sketch({**sketch, "strokes": [s for s in sketch.get("strokes") or [] if s.get("p")]})
            conn.execute("UPDATE note_page SET sketch = ? WHERE id = ?",
                         (json.dumps(packed, separators=(",", ":")), row["id"]))
            changed += 1
        conn.commit()
        after = conn.execute("SELECT COALESCE(SUM(LENGTH(sketch)), 0) FROM note_page").fetchone()[0]
        click.echo(f"compacted {changed} pages: sketches {before / 1e6:.1f} MB -> {after / 1e6:.1f} MB")
        conn.close()

    @app.cli.command("ratings")
    def ratings_command():
        """Rebuild the live difficulty ratings (app/rating.py) from all answers so far."""
        from . import analytics, rating
        conn = db.connect(app.config["DATABASE"], app.config["PAPERS_DATABASE"])
        counts = rating.rebuild(conn, analytics._time_budgets(conn))
        click.echo(f"counted {counts['answers']} first answers from {counts['students']} students "
                   f"on {counts['questions']} questions")
        click.echo(f"questions with enough answers ({rating.MIN_ANSWERS}+) for a measured difficulty: "
                   f"{counts['measured']}")
        conn.close()

    @app.cli.command("stats")
    @click.option("--days", type=int, default=30, help="How many days back (0: all time).")
    def stats_command(days):
        """Print the headline numbers from Review > Site stats."""
        from . import sitestats
        conn = db.connect(app.config["DATABASE"], app.config["PAPERS_DATABASE"])
        s = sitestats.compute(conn, days or None)
        t, u, p = s["traffic"], s["users"], s["practice"]
        click.echo(f"last {days} days" if days else "all time")
        a = s["active"]
        click.echo(f"active people: today {a['dau']}, 7 days {a['wau']}, 30 days {a['mau']}")
        click.echo(f"people {t['people']}, browsers {t['visitors']} (returning {t['returning']}, logged in {t['members']}), "
                   f"visits {t['visits']}, page views {t['pages']}, time on site {duration(t['active_sec'])}")
        click.echo(f"users {u['total']} (new {u['new']}; Google {u['google']}, password {u['password']})")
        click.echo(f"answers {p['answers']} by {p['people']} people, mocks finished {p['mocks_finished']} "
                   f"of {p['mocks_started']}")
        for r in s["pages"]:
            click.echo(f"  {r['views']:>6}  {r['page']}")
        conn.close()

    return app
