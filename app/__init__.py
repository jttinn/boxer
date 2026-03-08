# File: app/__init__.py
# Version: 2.2.0
# Last updated: 2026-03-08
# Description:
#   Flask app factory for the Boxer scaffold.
#   Loads environment, applies config, ensures runtime upload directory,
#   initializes database extensions, and registers all blueprints.

from __future__ import annotations

import os
from importlib import import_module

from dotenv import load_dotenv
from flask import Flask


def create_app() -> Flask:
    load_dotenv()  # read .env into os.environ before Config reads them

    app = Flask(__name__)
    app.config.from_object("app.config.Config")
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Initialize extensions
    from app.extensions import db, migrate
    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so they are registered with SQLAlchemy metadata
    import_module("app.models")

    # Blueprint registration
    from app.routes.db_health import db_health_bp
    from app.routes.main import main_bp
    from app.routes.utilities import utilities_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(db_health_bp)
    app.register_blueprint(utilities_bp)

    return app
