# File: app/models/ods_lt.py
# Version: 1.0.0
# Last updated: 2026-03-08
# Description:
#   SQLAlchemy model mapping for ods.ods_lt.

from __future__ import annotations

from app.extensions import db


class OdsLt(db.Model):
    """Generic ODS landing-table row tied to an upload run."""

    __tablename__ = "ods_lt"
    __table_args__ = {"schema": "ods"}

    rec_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    run_id = db.Column(
        db.Integer,
        db.ForeignKey("ods.ods_load_runs.run_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    lt_key_001 = db.Column(db.String(250), nullable=True, index=True)
    lt_key_002 = db.Column(db.String(250), nullable=True, index=True)
    lt_key_003 = db.Column(db.String(250), nullable=True, index=True)
    ods_lt_ts = db.Column(
        db.TIMESTAMP,
        nullable=True,
        server_default=db.func.current_timestamp(),
    )

    load_run = db.relationship("OdsLoadRun", backref="landed_rows")

    def __repr__(self) -> str:
        return f"<OdsLt rec_id={self.rec_id} run_id={self.run_id}>"


for field_index in range(1, 71):
    setattr(
        OdsLt,
        f"lt_field_{field_index:03d}",
        db.Column(db.Text, nullable=True),
    )
