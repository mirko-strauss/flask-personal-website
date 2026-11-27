"""Authentication: login, logout and the `login_required` decorator.

Passwords are never stored in plain text. The database holds a
scrypt hash, and werkzeug compares the entered password against it.
After a successful login the user id is stored in the signed session
cookie; `login_required` checks for it on every protected page.
"""

import functools

from flask import (
    Blueprint,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

# Compares a plain password with the stored hash
from werkzeug.security import check_password_hash

from personal_website.db import get_connection

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# One route for both: GET shows the form, POST processes it
@auth_bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        # Look up the user by e-mail (parameterised query -> no SQL injection)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        # Validate: does the user exist, and does the password match the hash?
        error = None
        if user is None:
            error = "Incorrect email."
        elif not check_password_hash(user[2], password):
            error = "Incorrect password."

        if error is None:
            # Start a fresh session and remember who is logged in
            session.clear()
            session["user_id"] = user[0]
            return redirect(url_for("admin.admin"))
        # Store the error so the template can show it (flash message)
        flash(error)
    return render_template("auth/login.html")


def login_required(view):
    """Decorator that protects a route.

    Without a user_id in the session the visitor is redirected to the
    login page; otherwise the original view runs normally.
    """

    @functools.wraps(view)
    def wrapped_view(**kwargs):
        user_id = session.get("user_id")
        if user_id is None:
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped_view


@auth_bp.route("/logout")
def logout():
    # Remove everything from the session -> user is logged out
    session.clear()
    return redirect(url_for("home.home"))
