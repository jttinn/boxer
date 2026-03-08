# File: app/models/sample.py
# Version: 1.0.0
# Last updated: 2026-02-13
# Description:
#   Sample model demonstrating SQLAlchemy model conventions.
#   Provides a reusable pattern for future Boxer domain models.

from __future__ import annotations

from app.extensions import db


class Sample(db.Model):
    """Minimal sample record to verify DB connectivity and model patterns."""

    __tablename__ = "sample"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(120), nullable=False)
    value = db.Column(db.Float, nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.now(),
    )

    def __repr__(self) -> str:
        return f"<Sample id={self.id} name={self.name!r}>"

    def to_dict(self) -> dict:
        """Serialize to a plain dictionary for templates or JSON responses."""
        return {
            "id": self.id,
            "name": self.name,
            "value": self.value,
            "created_at": (
                self.created_at.isoformat() if self.created_at else None
            ),
        }
