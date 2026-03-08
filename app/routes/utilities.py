# File: app/routes/utilities.py
# Version: 1.0.0
# Last updated: 2026-03-08
# Description:
#   Utilities routes for file-upload workflows.

from __future__ import annotations

from flask import Blueprint, current_app, render_template, request, url_for

from app.services import (
    UploadProcessingError,
    UploadValidationError,
    process_csv_upload,
)

utilities_bp = Blueprint("utilities", __name__, url_prefix="/utilities")


@utilities_bp.route("/upload-file", methods=["GET", "POST"])
def upload_file():
    breadcrumbs = [
        {"label": "Home", "url": url_for("main.home")},
        {"label": "Utilities", "url": url_for("utilities.upload_file")},
        {"label": "Upload File", "url": url_for("utilities.upload_file")},
    ]

    if request.method == "GET":
        return render_template(
            "upload_file.html",
            page_title="Upload File",
            breadcrumbs=breadcrumbs,
            form_error=None,
        )

    file_storage = request.files.get("upload_file") or request.files.get("file")

    try:
        result = process_csv_upload(file_storage, current_app.config)
        return render_template(
            "upload_success.html",
            page_title="Upload Success",
            breadcrumbs=breadcrumbs,
            status=current_app.config.get("ODS_UPLOAD_STATUS_SUCCESS", "UPLOAD_SUCCESS"),
            run_id=result.run_id,
            rows_loaded=result.rows_loaded,
            stored_file_name=result.stored_file_name,
        )
    except UploadValidationError as exc:
        return render_template(
            "upload_file.html",
            page_title="Upload File",
            breadcrumbs=breadcrumbs,
            form_error=str(exc),
        )
    except UploadProcessingError as exc:
        return render_template(
            "upload_file.html",
            page_title="Upload File",
            breadcrumbs=breadcrumbs,
            form_error=str(exc),
        )
