"""Settings: how each person likes the site to look and behave.

Logged-in users keep their settings on their `user` row (JSON), so they follow them
to any device. Visitors who aren't logged in keep them in their session cookie, and
those carry over when they sign up or log in to an account that has none yet.
"""

from urllib.parse import urlsplit

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from flask_login import current_user

from . import db
from .db import get_db
from .subjects import SUBJECT_ID_RE

bp = Blueprint("settings", __name__)

# Each setting: its allowed values, in the order the Settings page lists them.
CHOICES = {
    "theme": {
        "system": "Match my device",
        "light": "Light",
        "dark": "Dark",
    },
    "notebook_mode": {
        "write": "Text",
        "sketch": "Sketch pad",
    },
    "running_mode": {
        "write": "Text",
        "sketch": "Sketch pad",
    },
    "notebook_open": {
        "remember": "Remember how I left it",
        "open": "Always open",
        "closed": "Always closed",
    },
    "sketch_lines": {               # pixels between the ruled lines on the sketch pad
        "none": "None",
        "20": "Close",
        "24": "Normal",
        "32": "Wide",
        "40": "Wider",
    },
    "timer": {
        "off": "Off",
        "on": "On",
    },
}
# time_limit is a number of minutes (0 = no limit), not one of a fixed list of choices; subject
# is the id of the subject being practised (None until chosen; see app/subjects.py).
DEFAULTS = {"theme": "system", "notebook_mode": "write", "running_mode": "write",
            "notebook_open": "remember", "sketch_lines": "24",
            "timer": "off", "time_limit": 0, "subject": None}
MAX_TIME_LIMIT = 180
TIMER_KEYS = ("timer", "time_limit")        # only for logged-in users


def _minutes(value):
    try:
        return min(max(int(float(value)), 0), MAX_TIME_LIMIT)
    except (TypeError, ValueError, OverflowError):
        return DEFAULTS["time_limit"]


def clean(raw):
    """Keep only known settings with allowed values; fill the rest from DEFAULTS."""
    raw = raw if isinstance(raw, dict) else {}
    out = {k: raw[k] if raw.get(k) in CHOICES[k] else DEFAULTS[k] for k in CHOICES}
    out["time_limit"] = _minutes(raw.get("time_limit"))
    subject = raw.get("subject")
    out["subject"] = subject if isinstance(subject, str) and SUBJECT_ID_RE.match(subject) else None
    return out


def question_timer():
    """The Solve-page timer for this visitor: None when off (or logged out), else {"limit": seconds}."""
    if not current_user.is_authenticated:
        return None
    s = current()
    return {"limit": s["time_limit"] * 60} if s["timer"] == "on" else None


def current():
    """This visitor's settings (cached for the request)."""
    if "settings" not in g:
        saved = None
        if current_user.is_authenticated:
            row = db.get(get_db(), "user", current_user.id)
            saved = row and row.get("settings")
        g.settings = clean(saved or session.get("settings"))
    return g.settings


def save(values):
    values = clean(values)
    if not current_user.is_authenticated:
        values.update({k: DEFAULTS[k] for k in TIMER_KEYS})     # timing needs an account
    if current_user.is_authenticated:
        conn = get_db()
        db.update(conn, "user", current_user.id, {"settings": values})
        conn.commit()
    session["settings"] = values     # this browser keeps the latest choice after logging out too
    g.settings = values
    return values


def adopt_session(conn, user_row):
    """On signup/login: an account with no settings takes the ones chosen while logged out."""
    if user_row and not user_row.get("settings") and session.get("settings"):
        db.update(conn, "user", user_row["id"], {"settings": clean(session["settings"])})
        conn.commit()


def _back_url():
    """Where the Back link on Settings goes: the page you opened Settings from (kept across saves)."""
    ref = urlsplit(request.referrer or "")
    if ref.netloc == request.host and ref.path != url_for("settings.page"):
        session["settings_back"] = ref.path + (f"?{ref.query}" if ref.query else "")
    return session.get("settings_back") or url_for("main.home")


@bp.route("/settings", methods=["GET", "POST"])
def page():
    if request.method == "POST":
        form = {k: request.form.get(k) for k in DEFAULTS}
        form["subject"] = current()["subject"]          # chosen on the Subjects page, not here
        if current_user.is_authenticated and not request.form.get("timer"):
            form.update({k: current()[k] for k in TIMER_KEYS})      # a form without the timer section
        save(form)
        flash("Settings saved.", "ok")
        return redirect(url_for("settings.page"))
    return render_template("settings.html", s=current(), choices=CHOICES, max_time_limit=MAX_TIME_LIMIT,
                           back=_back_url())
