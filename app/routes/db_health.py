# File: app/routes/db_health.py
# Version: 1.0.0
# Last updated: 2026-02-13
# Description:
#   Database health-check route for the Boxer scaffold.
#   Validates connectivity and shows connection metadata.

from __future__ import annotations

from flask import Blueprint, render_template, url_for
from sqlalchemy import text

from app.extensions import db

db_health_bp = Blueprint("db_health", __name__, url_prefix="/db")


@db_health_bp.route("/health")
def health():
    breadcrumbs = [
        {"label": "Home", "url": url_for("main.home")},
        {"label": "DB Health", "url": url_for("db_health.health")},
    ]

    status = {
        "connected": False,
        "server_version": None,
        "database": None,
        "error": None,
    }

    try:
        result = db.session.execute(text("SELECT VERSION()"))
        status["server_version"] = result.scalar()
        status["connected"] = True

        result = db.session.execute(text("SELECT DATABASE()"))
        status["database"] = result.scalar()
    except Exception as exc:
        status["error"] = str(exc)

    return render_template(
        "db_health.html",
        page_title="DB Health",
        breadcrumbs=breadcrumbs,
        status=status,
    )
