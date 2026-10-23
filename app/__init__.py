"""GS Practice: Flask app for the problem bank, practice, mocks and review, across subjects.

Run:   .venv/Scripts/python run.py            (http://127.0.0.1:8000)
Sync:  .venv/Scripts/flask --app app sync     (normally automatic, see papers.py)
"""

import os
import re
import secrets
import time
from datetime import timedelta
from pathlib import Path

import click
from flask import Flask, g, session
from flask_login import LoginManager
from markupsafe import Markup, escape

from . import db
from .papers import PaperSync

ROOT = Path(__file__).resolve().parent.parent

LETTERS = "abcdefgh"
DIFFICULTY = ["", "Easy", "Medium", "Hard"]
TYPE_NAMES = {"MCQ": "Multiple choice", "MSQ": "Multiple select", "NAT": "Numerical", "TF": "True/False",
              "SA": "Short answer"}
STATUS_LABEL = {"needs_review": "Needs review", "draft": "Draft", "published": "Published"}

# Same split as the old React <Tex> component: $$display$$ first, then $inline$.
MATH_RE = re.compile(r"\$\$([\s\S]+?)\$\$|\$([^$]+?)\$")


def _text_html(s):
    s = str(escape(s))
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return s.replace("\n", "<br>")


def tex(src):
    """Text with $...$ / $$...$$ -> HTML; maths left in .math spans for KaTeX in the browser."""
    if not src:
        return Markup("")
    out, last = [], 0
    for m in MATH_RE.finditer(src):
        out.append(_text_html(src[last:m.start()]))
        display = m.group(1) is not None
        body = m.group(1) if display else m.group(2)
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
    if problem["type"] == "TF":
        return "True" if items[0] == 0 else "False"
    return ", ".join(f"({LETTERS[i]})" for i in items)


def source_label(problem):
    s = problem["source"]
    return f"{s['exam']} {s['year']} · {s['section']}{s['number']}"


def localtime(ts):
    return time.strftime("%d %b %Y, %H:%M", time.localtime(ts)) if ts else ""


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
        MAX_CONTENT_LENGTH=2 * 1024 * 1024,        # paper uploads
        PERMANENT_SESSION_LIFETIME=timedelta(days=365),
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_HTTPONLY=True,
        GOOGLE_CLIENT_ID=os.environ.get("GOOGLE_CLIENT_ID"),
        GOOGLE_CLIENT_SECRET=os.environ.get("GOOGLE_CLIENT_SECRET"),
    )
    if not os.environ.get("SECRET_KEY") and test_config is None:
        # A random key logs everyone out on restart; keep a stable one in data/.
        key_file = ROOT / "data" / ".secret_key"
        if not key_file.exists():
            key_file.write_text(secrets.token_hex(32))
        app.config["SECRET_KEY"] = key_file.read_text().strip()
    if test_config:
        app.config.update(test_config)

    sync = PaperSync(app.config["PAPERS_DIR"], app.config["SUBJECTS_FILE"], app.config["SYNC_INTERVAL"])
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

    @app.before_request
    def before():
        if "cid" not in session:
            session["cid"] = secrets.token_hex(12)
            session.permanent = True
        g.cid = session["cid"]
        sync.maybe_sync(db.get_db())

    app.add_template_filter(tex)
    app.add_template_filter(duration)
    app.add_template_filter(localtime)
    app.add_template_filter(filesize)
    app.add_template_global(answer_text)
    app.add_template_global(source_label)
    app.jinja_env.globals.update(LETTERS=LETTERS, DIFFICULTY=DIFFICULTY,
                                 TYPE_NAMES=TYPE_NAMES, STATUS_LABEL=STATUS_LABEL,
                                 google_oauth_enabled=app.extensions["google_oauth"] is not None)

    from .views import bp
    app.register_blueprint(bp)

    from .auth import bp as auth_bp
    app.register_blueprint(auth_bp)

    from .notes import bp as notes_bp
    app.register_blueprint(notes_bp)

    from .bookmarks import bp as bookmarks_bp
    app.register_blueprint(bookmarks_bp)

    from .community import bp as community_bp
    app.register_blueprint(community_bp)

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
        click.echo("Upload it to the website's data folder as papers.db.")

    return app
