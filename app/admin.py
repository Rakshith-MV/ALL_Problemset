"""Access to the Review screens: a session flag set by logging in with the admin token (views.review_login)."""

import functools

from flask import redirect, request, session, url_for


def admin_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("main.review_login", next=request.full_path))
        return view(*args, **kwargs)
    return wrapped
