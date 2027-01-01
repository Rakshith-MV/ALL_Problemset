"""Sign up, log in (email+password or Google), log out, and the profile page."""

import re

from flask import (Blueprint, abort, current_app, flash, redirect, render_template, request,
                   session, url_for)
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from . import analytics, community, db, settings, subjects
from .db import get_db
from .models import User

bp = Blueprint("auth", __name__, url_prefix="/auth")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LEN = 8


def _safe_next(default):
    nxt = request.args.get("next") or request.form.get("next")
    return nxt if nxt and nxt.startswith("/") and not nxt.startswith("//") else default


def _find_user_by_email(conn, email):
    row = conn.execute("SELECT * FROM user WHERE email = ?", (email,)).fetchone()
    return db.decode("user", row)


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    email, name = "", ""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        name = request.form.get("name", "").strip()
        password = request.form.get("password", "")
        if not EMAIL_RE.match(email):
            error = "Enter a valid email address."
        elif len(password) < MIN_PASSWORD_LEN:
            error = f"Password must be at least {MIN_PASSWORD_LEN} characters."
        elif _find_user_by_email(get_db(), email):
            error = "An account with that email already exists."
        else:
            conn = get_db()
            user_id = db.insert(conn, "user", {
                "email": email, "name": name or None,
                "password_hash": generate_password_hash(password), "google_sub": None,
            })
            conn.commit()
            row = db.get(conn, "user", user_id)
            settings.adopt_session(conn, row)
            login_user(User(row))
            session["auth_via"] = "password"
            return redirect(_safe_next(url_for("main.browse")))
    return render_template("signup.html", error=error, email=email, name=name)


@bp.route("/login", methods=["GET", "POST"])
def login():
    error = None
    email = ""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conn = get_db()
        row = _find_user_by_email(conn, email)
        if row is None or not row["password_hash"]:
            error = ("This account uses Google sign-in instead of a password."
                     if row else "Email or password is incorrect.")
        elif not check_password_hash(row["password_hash"], password):
            error = "Email or password is incorrect."
        else:
            settings.adopt_session(conn, row)
            login_user(User(row))
            session["auth_via"] = "password"
            return redirect(_safe_next(url_for("main.browse")))
    return render_template("login.html", error=error, email=email)


@bp.post("/logout")
def logout():
    logout_user()
    return redirect(url_for("main.browse"))


@bp.get("/login/google")
def google_login():
    oauth = current_app.extensions.get("google_oauth")
    if oauth is None:
        abort(404)
    session["login_next"] = _safe_next("")
    return oauth.google.authorize_redirect(url_for("auth.google_callback", _external=True))


@bp.get("/login/google/callback")
def google_callback():
    oauth = current_app.extensions.get("google_oauth")
    if oauth is None:
        abort(404)
    token = oauth.google.authorize_access_token()
    profile = token.get("userinfo") or oauth.google.parse_id_token(token)
    sub, email = profile["sub"], profile.get("email", "").strip().lower()

    conn = get_db()
    created = False
    row = db.decode("user", conn.execute("SELECT * FROM user WHERE google_sub = ?", (sub,)).fetchone())
    if row is None:
        existing = _find_user_by_email(conn, email) if email else None
        if existing:
            db.update(conn, "user", existing["id"], {"google_sub": sub})
            row = db.get(conn, "user", existing["id"])
        else:
            user_id = db.insert(conn, "user", {
                "email": email, "name": (profile.get("name") or "").strip() or None,
                "password_hash": None, "google_sub": sub,
            })
            row = db.get(conn, "user", user_id)
            created = True
        conn.commit()
    settings.adopt_session(conn, row)
    login_user(User(row))
    session["auth_via"] = "google"
    nxt = session.pop("login_next", "") or url_for("main.browse")
    if created or not row["name"]:
        return redirect(url_for("auth.setup", next=nxt))
    return redirect(nxt)


@bp.route("/setup", methods=["GET", "POST"])
@login_required
def setup():
    """Finish an account after Google sign-up: a name and optional password."""
    nxt = _safe_next(url_for("main.browse"))
    has_password = bool(current_user.password_hash)
    error = None
    name = (current_user.name or "").strip()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        password = request.form.get("password", "")
        if not name:
            error = "Enter your name."
        elif password and len(password) < MIN_PASSWORD_LEN:
            error = f"Password must be at least {MIN_PASSWORD_LEN} characters."
        elif password and password != request.form.get("confirm", ""):
            error = "The two passwords don't match."
        else:
            values = {"name": name}
            if password:
                values["password_hash"] = generate_password_hash(password)
            conn = get_db()
            db.update(conn, "user", current_user.id, values)
            conn.commit()
            return redirect(nxt)
    return render_template("setup.html", error=error, name=name, next=nxt,
                           has_password=has_password, min_len=MIN_PASSWORD_LEN)


@bp.route("/password", methods=["GET", "POST"])
@login_required
def change_password():
    """Change the password (ask for current password unless signed in via Google)."""
    if not current_user.password_hash:
        return redirect(url_for("auth.setup", next=url_for("auth.profile")))
    need_current = session.get("auth_via") != "google"
    error = None
    if request.method == "POST":
        current = request.form.get("current", "")
        password = request.form.get("password", "")
        if need_current and not check_password_hash(current_user.password_hash, current):
            error = "Your current password is incorrect."
        elif len(password) < MIN_PASSWORD_LEN:
            error = f"Password must be at least {MIN_PASSWORD_LEN} characters."
        elif password != request.form.get("confirm", ""):
            error = "The two passwords don't match."
        else:
            conn = get_db()
            db.update(conn, "user", current_user.id, {"password_hash": generate_password_hash(password)})
            conn.commit()
            flash("Password changed.", "ok")
            return redirect(url_for("auth.profile"))
    return render_template("change_password.html", error=error, need_current=need_current,
                           google=current_app.extensions.get("google_oauth") is not None,
                           min_len=MIN_PASSWORD_LEN)


@bp.get("/profile")
@login_required
def profile():
    conn = get_db()
    subject = subjects.current_id()
    history = analytics.answer_history(conn, current_user.id)      # read once for everything below
    insights = analytics.topic_insights(conn, current_user.id, subject, history)
    weak, untouched = analytics.recommendations(conn, current_user.id, subject=subject, insights=insights)
    overall, areas = analytics.subject_progress(conn, current_user.id, subject, history)
    exams = analytics.exam_progress(conn, current_user.id, subject, history)
    advice = analytics.attempt_advice(conn, current_user.id, subject)
    posts = community.my_posts(conn, current_user.id)
    return render_template("profile.html", insights=insights, weak=weak, untouched=untouched,
                           overall=overall, subjects=areas, exams=exams, advice=advice, posts=posts,
                           timer_on=settings.question_timer() is not None)