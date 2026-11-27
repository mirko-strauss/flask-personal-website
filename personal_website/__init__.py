"""Application factory for the personal website.

`create_app()` builds the Flask app, registers all blueprints
(home, auth, admin) and makes the owner's name and e-mail
available to every template.
"""

from flask import Flask
from .routes import admin_bp, auth_bp, home_bp
from .config import BaseConfig
from .db import get_connection


def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # Signs the session cookie. Comes from the SECRET_KEY environment
    # variable, so it never ends up in the source code.
    app.secret_key = BaseConfig.SECRET_KEY

    # Each blueprint is one area of the site with its own URL prefix
    app.register_blueprint(admin_bp)  # /admin/...  (protected)
    app.register_blueprint(auth_bp)  # /auth/...   (login / logout)
    app.register_blueprint(home_bp)  # /           (public homepage)

    # Context processor: injects name + e-mail into EVERY template,
    # so the header and footer show them on all pages, not only on "/".
    @app.context_processor
    def inject_personal_info():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT full_name, email FROM personal_info LIMIT 1")
        row = cur.fetchone()
        cur.close()
        conn.close()
        # No profile saved yet -> fall back to empty strings
        if row is None:
            return {"name": "", "email": ""}
        return {"name": row[0], "email": row[1]}

    return app
