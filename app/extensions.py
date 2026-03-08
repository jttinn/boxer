# File: app/extensions.py
# Version: 1.0.0
# Last updated: 2026-02-13
# Description:
#   Centralized Flask extension instances.
#   Import db (and migrate) from here in models and app factory.

from __future__ import annotations

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()
