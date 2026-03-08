# File: app/models/__init__.py
# Version: 1.1.0
# Last updated: 2026-03-08
# Description:
#   Model package initializer.
#   Import all models here so they are registered with SQLAlchemy
#   when the package is imported by the app factory.

from app.models.ods_load_run import OdsLoadRun  # noqa: F401
from app.models.ods_lt import OdsLt  # noqa: F401
from app.models.sample import Sample  # noqa: F401

__all__ = ["Sample", "OdsLoadRun", "OdsLt"]
