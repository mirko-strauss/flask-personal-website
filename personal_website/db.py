"""Database helper: opens a new PostgreSQL connection."""

import psycopg2
from .config import BaseConfig


def get_connection():
    # One short-lived connection per request; callers close it when done
    return psycopg2.connect(BaseConfig.PG_URI)
