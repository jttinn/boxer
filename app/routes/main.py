# File: app/routes/main.py
# Version: 1.1.0
# Last updated: 2026-02-10
# Description:
#   Generic routes for the scaffold UI.
#   Contains no game logic; safe foundation for future Boxer modules.

from __future__ import annotations

from flask import Blueprint, render_template, url_for

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    breadcrumbs = [
        {"label": "Home", "url": url_for("main.home")},
    ]
    return render_template(
        "home.html",
        page_title="Home",
        breadcrumbs=breadcrumbs,
    )


@main_bp.route("/table-demo")
def table_demo():
    breadcrumbs = [
        {"label": "Home", "url": url_for("main.home")},
        {"label": "Table Demo", "url": url_for("main.table_demo")},
    ]

    # Deterministic sample data for UI behavior validation
    rows = [
        {"name": "Alpha", "wins": 12, "losses": 2, "rating": 96.4},
        {"name": "Bravo", "wins": 8, "losses": 5, "rating": 84.7},
        {"name": "Charlie", "wins": 15, "losses": 1, "rating": 98.1},
        {"name": "Delta", "wins": 10, "losses": 4, "rating": 89.2},
        {"name": "Echo", "wins": 6, "losses": 7, "rating": 75.9},
    ]

    return render_template(
        "table_demo.html",
        page_title="Table Demo",
        breadcrumbs=breadcrumbs,
        rows=rows,
    )
