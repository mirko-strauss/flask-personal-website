"""Configuration, read from environment variables.

No secrets live in this file: the database URL and the session key
are set in the terminal (export PG_URI=... / export SECRET_KEY=...).
"""

import os


class BaseConfig:
    # PostgreSQL connection string (Neon)
    PG_URI = os.getenv("PG_URI")
    # Key used by Flask to sign the session cookie
    SECRET_KEY = os.getenv("SECRET_KEY")
