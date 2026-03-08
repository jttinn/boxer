# File: app/services/upload_service.py
# Version: 1.0.0
# Last updated: 2026-03-08
# Description:
#   Service logic for CSV uploads into ods.ods_lt with run logging in ods.ods_load_runs.

from __future__ import annotations

import csv
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from app.extensions import db
from app.models.ods_load_run import OdsLoadRun
from app.models.ods_lt import OdsLt


class UploadValidationError(Exception):
    """Raised for user-correctable upload input or CSV validation errors."""


class UploadProcessingError(Exception):
    """Raised for unexpected failures during upload processing."""


@dataclass(frozen=True)
class UploadResult:
    """Represents the successful result of an ODS CSV upload run."""

    run_id: int
    rows_loaded: int
    stored_file_name: str


def process_csv_upload(
    file_storage: FileStorage | None,
    config: Mapping[str, Any],
) -> UploadResult:
    """Validate, store, and load a CSV into ods_lt while logging ods_load_runs."""

    if file_storage is None or not file_storage.filename:
        raise UploadValidationError("Please select a CSV file before clicking UPLOAD.")

    original_name = secure_filename(file_storage.filename)
    if not original_name:
        raise UploadValidationError("Invalid file name. Please choose a valid CSV file.")

    allowed_extensions = {
        ext.lower() for ext in config.get("ALLOWED_UPLOAD_EXTENSIONS", {"csv"})
    }
    file_extension = Path(original_name).suffix.lower().lstrip(".")
    if file_extension not in allowed_extensions:
        raise UploadValidationError("Only .csv files are allowed.")

    upload_folder = str(config["UPLOAD_FOLDER"])
    os.makedirs(upload_folder, exist_ok=True)

    stored_name = _build_stored_file_name(original_name)
    stored_path = os.path.join(upload_folder, stored_name)
    file_storage.save(stored_path)

    status_in_progress = str(
        config.get("ODS_UPLOAD_STATUS_IN_PROGRESS", "UPLOAD_IN_PROGRESS")
    )
    status_success = str(config.get("ODS_UPLOAD_STATUS_SUCCESS", "UPLOAD_SUCCESS"))
    status_error = str(config.get("ODS_UPLOAD_STATUS_ERROR", "UPLOAD_ERROR"))
    max_columns = int(config.get("ODS_LT_MAX_COLUMNS", 73))

    run = OdsLoadRun(
        file_name=stored_name,
        rows_loaded=0,
        status=status_in_progress,
        file_type_token=None,
        canonical_header_count=None,
    )
    db.session.add(run)
    db.session.commit()

    try:
        rows, header_count = _parse_csv_rows(stored_path, max_columns=max_columns)

        landed_rows: list[OdsLt] = []
        for row in rows:
            landed_row = OdsLt(
                run_id=run.run_id,
                lt_key_001=row[0] if header_count >= 1 else None,
                lt_key_002=row[1] if header_count >= 2 else None,
                lt_key_003=row[2] if header_count >= 3 else None,
            )

            for index in range(4, header_count + 1):
                field_name = f"lt_field_{index - 3:03d}"
                setattr(landed_row, field_name, row[index - 1])

            landed_rows.append(landed_row)

        db.session.add_all(landed_rows)
        run.rows_loaded = len(landed_rows)
        run.status = status_success
        run.finish_upload_ts = datetime.utcnow()
        run.error_message = None
        db.session.commit()

        return UploadResult(
            run_id=run.run_id,
            rows_loaded=run.rows_loaded,
            stored_file_name=stored_name,
        )

    except UploadValidationError as exc:
        db.session.rollback()
        _mark_run_error(run_id=run.run_id, status_error=status_error, message=str(exc))
        raise
    except Exception as exc:
        db.session.rollback()
        internal_message = f"Unexpected upload processing error: {exc}"
        _mark_run_error(
            run_id=run.run_id,
            status_error=status_error,
            message=internal_message,
        )
        raise UploadProcessingError(
            "Upload failed due to an unexpected system error."
        ) from exc


def _build_stored_file_name(original_name: str) -> str:
    """Build UTC timestamped stored name: <stem>_<yymmddhhmmss>.csv."""

    stem = Path(original_name).stem
    timestamp = datetime.now(timezone.utc).strftime("%y%m%d%H%M%S")
    return f"{stem}_{timestamp}.csv"


def _parse_csv_rows(file_path: str, max_columns: int) -> tuple[list[list[str | None]], int]:
    """Parse and validate CSV rows according to agreed ODS upload rules."""

    with open(file_path, "r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.reader(csv_file)
        header = next(reader, None)

        if header is None or len(header) == 0 or _all_blank(header):
            raise UploadValidationError("CSV header row is required.")

        header_count = len(header)
        if header_count > max_columns:
            raise UploadValidationError(
                f"CSV has {header_count} columns; maximum allowed is {max_columns}."
            )

        parsed_rows: list[list[str | None]] = []

        for row_number, raw_row in enumerate(reader, start=2):
            if len(raw_row) == 0 or _all_blank(raw_row):
                continue

            if len(raw_row) > header_count:
                raise UploadValidationError(
                    "CSV row has more values than the header at "
                    f"line {row_number}."
                )

            normalized_row = list(raw_row)
            if len(normalized_row) < header_count:
                normalized_row.extend([""] * (header_count - len(normalized_row)))

            parsed_rows.append([_normalize_cell(value) for value in normalized_row])

    if not parsed_rows:
        raise UploadValidationError("No records found")

    return parsed_rows, header_count


def _normalize_cell(value: str) -> str | None:
    """Convert blank/whitespace-only values to NULL and trim outer whitespace."""

    trimmed = value.strip()
    return trimmed if trimmed else None


def _all_blank(values: list[str]) -> bool:
    """Return True when every value is blank/whitespace-only."""

    return all(str(value).strip() == "" for value in values)


def _mark_run_error(run_id: int, status_error: str, message: str) -> None:
    """Set final error status on the run in a post-rollback transaction."""

    try:
        run = db.session.get(OdsLoadRun, run_id)
        if run is None:
            return

        run.status = status_error
        run.finish_upload_ts = datetime.utcnow()
        run.error_message = message
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
