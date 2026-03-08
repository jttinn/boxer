# File: app/db_helpers.py
# Version: 1.0.0
# Last updated: 2026-02-13
# Description:
#   Database query helper utilities for the Boxer scaffold.
#   Wraps common SQLAlchemy patterns into simple function calls
#   so that application code can query with minimal boilerplate.

from __future__ import annotations

from typing import Any

from sqlalchemy import text

from app.extensions import db


# ---------------------------------------------------------------------------
# Generic CRUD helpers  (work with any model)
# ---------------------------------------------------------------------------

def get_all(model: type, order_by: str | None = None) -> list:
    """Return all rows for a model, optionally ordered."""
    query = db.session.query(model)
    if order_by and hasattr(model, order_by):
        query = query.order_by(getattr(model, order_by))
    return query.all()


def get_by_id(model: type, record_id: int) -> Any | None:
    """Return a single record by primary key, or None."""
    return db.session.get(model, record_id)


def create(model: type, **kwargs: Any) -> Any:
    """Create and flush a new record. Call commit() separately if needed."""
    instance = model(**kwargs)
    db.session.add(instance)
    db.session.flush()
    return instance


def update(instance: Any, **kwargs: Any) -> Any:
    """Update attributes on an existing instance. Call commit() separately."""
    for key, value in kwargs.items():
        if hasattr(instance, key):
            setattr(instance, key, value)
    db.session.flush()
    return instance


def delete(instance: Any) -> None:
    """Mark an instance for deletion. Call commit() separately."""
    db.session.delete(instance)
    db.session.flush()


def commit() -> None:
    """Commit the current session transaction."""
    db.session.commit()


def rollback() -> None:
    """Roll back the current session transaction."""
    db.session.rollback()


# ---------------------------------------------------------------------------
# Raw SQL helper  (for cases where ORM is overkill)
# ---------------------------------------------------------------------------

def raw_query(sql: str, params: dict | None = None) -> list[dict]:
    """Execute raw SQL and return results as a list of dicts.

    For SELECT statements, returns rows as dictionaries.
    For INSERT/UPDATE/DELETE, commits and returns an empty list.
    """
    result = db.session.execute(text(sql), params or {})
    if result.returns_rows:
        columns = list(result.keys())
        return [dict(zip(columns, row)) for row in result.fetchall()]
    db.session.commit()
    return []
