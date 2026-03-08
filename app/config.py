# File: app/config.py
# Version: 1.1.0
# Last updated: 2026-03-08
# Description:
#   Application configuration for the Boxer scaffold.
#   Reads DB connection parts from environment variables,
#   assembles SQLALCHEMY_DATABASE_URI, and defines upload settings.

from __future__ import annotations

import os


class Config:
    """Base configuration."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "noneofyerbeezwax")

    # Individual DB connection parts -- override via .env or env vars
    DB_USER = os.environ.get("DB_USER", "odsdev")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "xyzzy7")
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_NAME = os.environ.get("DB_NAME", "stockman")

    # Assembled URI using mysql-connector-python dialect
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}"
        f"@{DB_HOST}/{DB_NAME}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File upload configuration
    PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    UPLOAD_FOLDER = os.path.join(PROJECT_ROOT, "uploads")
    ALLOWED_UPLOAD_EXTENSIONS = {"csv"}

    # ODS LT upload rules
    ODS_LT_MAX_COLUMNS = 73
    ODS_UPLOAD_STATUS_IN_PROGRESS = "UPLOAD_IN_PROGRESS"
    ODS_UPLOAD_STATUS_SUCCESS = "UPLOAD_SUCCESS"
    ODS_UPLOAD_STATUS_ERROR = "UPLOAD_ERROR"
