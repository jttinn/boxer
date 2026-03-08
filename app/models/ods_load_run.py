# File: app/models/ods_load_run.py
# Version: 1.0.0
# Last updated: 2026-03-08
# Description:
#   SQLAlchemy model mapping for ods.ods_load_runs.

from __future__ import annotations

from app.extensions import db


class OdsLoadRun(db.Model):
    """Represents one upload run into the ODS landing table."""

    __tablename__ = "ods_load_runs"
    __table_args__ = {"schema": "ods"}

    run_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    file_name = db.Column(db.String(255), nullable=False)
    rows_loaded = db.Column(db.Integer, nullable=False, default=0)
    start_upload_ts = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp(),
    )
    finish_upload_ts = db.Column(db.DateTime, nullable=True)
    status = db.Column(
        db.String(20),
        nullable=False,
        default="UPLOAD_IN_PROGRESS",
    )
    error_message = db.Column(db.Text, nullable=True)
    file_type_token = db.Column(db.String(64), nullable=True)
    canonical_header_count = db.Column(db.Integer, nullable=True)

    def __repr__(self) -> str:
        return (
            f"<OdsLoadRun run_id={self.run_id} "
            f"status={self.status!r} rows_loaded={self.rows_loaded}>"
        )
