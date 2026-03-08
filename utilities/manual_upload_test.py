# File: utilities/manual_upload_test.py
# Version: 1.2.0
# Last updated: 2026-03-08
# Description:
#   Manual verification script for ODS upload scenarios using Flask test client.
#   This script writes to real ODS tables/uploads and then cleans up created rows/files.

from __future__ import annotations

import os
import sys
import time
from io import BytesIO
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import create_app
from app.extensions import db
from app.models.ods_load_run import OdsLoadRun
from app.models.ods_lt import OdsLt


def _build_csv(headers: list[str], rows: list[list[str]]) -> bytes:
    lines = [",".join(headers)]
    for row in rows:
        lines.append(",".join(row))
    return ("\n".join(lines) + "\n").encode("utf-8")


def _post_upload(client, filename: str | None, payload: bytes | None):
    if filename is None:
        data = {}
    else:
        data = {"upload_file": (BytesIO(payload or b""), filename)}

    return client.post(
        "/utilities/upload-file",
        data=data,
        content_type="multipart/form-data",
    )


def _latest_run_for_stem(stem: str) -> OdsLoadRun | None:
    return (
        db.session.query(OdsLoadRun)
        .filter(OdsLoadRun.file_name.like(f"{stem}_%.csv"))
        .order_by(OdsLoadRun.run_id.desc())
        .first()
    )


def _assert(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _cleanup(upload_folder: str, run_ids: list[int], file_names: set[str]) -> None:
    if run_ids:
        (
            db.session.query(OdsLoadRun)
            .filter(OdsLoadRun.run_id.in_(run_ids))
            .delete(synchronize_session=False)
        )
        db.session.commit()

    for file_name in sorted(file_names):
        file_path = os.path.join(upload_folder, file_name)
        if os.path.exists(file_path):
            os.remove(file_path)


def run_manual_checks() -> None:
    app = create_app()

    prefix = f"manual_{int(time.time())}"
    scenarios: list[tuple[str, bool, str]] = []
    created_run_ids: list[int] = []
    created_file_names: set[str] = set()

    with app.app_context():
        upload_folder = str(app.config["UPLOAD_FOLDER"])
        with app.test_client() as client:
            try:
                # 1) Missing file
                try:
                    response = _post_upload(client, None, None)
                    body = response.get_data(as_text=True)
                    _assert(response.status_code == 200, "missing-file: expected 200")
                    _assert(
                        "Please select a CSV file before clicking UPLOAD." in body,
                        "missing-file: expected validation message",
                    )
                    scenarios.append(("missing_file", True, "ok"))
                except Exception as exc:
                    scenarios.append(("missing_file", False, str(exc)))

                # 2) Wrong extension
                wrong_stem = f"{prefix}_wrongext"
                try:
                    response = _post_upload(client, f"{wrong_stem}.txt", b"hello")
                    body = response.get_data(as_text=True)
                    _assert(response.status_code == 200, "wrong-ext: expected 200")
                    _assert("Only .csv files are allowed." in body, "wrong-ext: expected message")
                    run = _latest_run_for_stem(wrong_stem)
                    _assert(run is None, "wrong-ext: run row should not be created")
                    scenarios.append(("wrong_extension", True, "ok"))
                except Exception as exc:
                    scenarios.append(("wrong_extension", False, str(exc)))

                # 3) Header > 73
                too_wide_stem = f"{prefix}_too_wide"
                too_wide_headers = [f"h{i:03d}" for i in range(1, 75)]
                too_wide_csv = _build_csv(too_wide_headers, [["x"] * 74])
                try:
                    response = _post_upload(client, f"{too_wide_stem}.csv", too_wide_csv)
                    body = response.get_data(as_text=True)
                    _assert(response.status_code == 200, "too-wide: expected 200")
                    _assert("maximum allowed is 73" in body, "too-wide: expected message")
                    run = _latest_run_for_stem(too_wide_stem)
                    _assert(run is not None, "too-wide: expected run row")
                    created_run_ids.append(run.run_id)
                    created_file_names.add(run.file_name)
                    _assert(run.status == "UPLOAD_ERROR", "too-wide: expected UPLOAD_ERROR")
                    lt_count = db.session.query(OdsLt).filter_by(run_id=run.run_id).count()
                    _assert(lt_count == 0, "too-wide: expected zero landed rows")
                    scenarios.append(("header_gt_73", True, "ok"))
                except Exception as exc:
                    scenarios.append(("header_gt_73", False, str(exc)))

                # 4) Header only (no data rows)
                header_only_stem = f"{prefix}_header_only"
                header_only_csv = _build_csv(["a", "b", "c"], [])
                try:
                    response = _post_upload(client, f"{header_only_stem}.csv", header_only_csv)
                    body = response.get_data(as_text=True)
                    _assert(response.status_code == 200, "header-only: expected 200")
                    _assert("No records found" in body, "header-only: expected message")
                    run = _latest_run_for_stem(header_only_stem)
                    _assert(run is not None, "header-only: expected run row")
                    created_run_ids.append(run.run_id)
                    created_file_names.add(run.file_name)
                    _assert(run.status == "UPLOAD_ERROR", "header-only: expected UPLOAD_ERROR")
                    lt_count = db.session.query(OdsLt).filter_by(run_id=run.run_id).count()
                    _assert(lt_count == 0, "header-only: expected zero landed rows")
                    scenarios.append(("header_only", True, "ok"))
                except Exception as exc:
                    scenarios.append(("header_only", False, str(exc)))

                # 5) Row wider than header (rollback)
                wider_row_stem = f"{prefix}_wider_row"
                wider_row_csv = b"a,b,c\n1,2,3,4\n"
                try:
                    response = _post_upload(client, f"{wider_row_stem}.csv", wider_row_csv)
                    body = response.get_data(as_text=True)
                    _assert(response.status_code == 200, "wider-row: expected 200")
                    _assert("more values than the header" in body, "wider-row: expected message")
                    run = _latest_run_for_stem(wider_row_stem)
                    _assert(run is not None, "wider-row: expected run row")
                    created_run_ids.append(run.run_id)
                    created_file_names.add(run.file_name)
                    _assert(run.status == "UPLOAD_ERROR", "wider-row: expected UPLOAD_ERROR")
                    lt_count = db.session.query(OdsLt).filter_by(run_id=run.run_id).count()
                    _assert(lt_count == 0, "wider-row: expected zero landed rows")
                    scenarios.append(("row_wider_than_header", True, "ok"))
                except Exception as exc:
                    scenarios.append(("row_wider_than_header", False, str(exc)))

                # 6) Successful load
                success_stem = f"{prefix}_success"
                success_csv = _build_csv(
                    ["k1", "k2", "k3", "v1", "v2"],
                    [
                        ["AAPL", "2026-03-08", "1", "10", "x"],
                        ["MSFT", "2026-03-08", "2", "20", ""],
                    ],
                )
                try:
                    response = _post_upload(client, f"{success_stem}.csv", success_csv)
                    body = response.get_data(as_text=True)
                    _assert(response.status_code == 200, "success: expected 200")
                    _assert("Upload Complete" in body, "success: expected success page")
                    run = _latest_run_for_stem(success_stem)
                    _assert(run is not None, "success: expected run row")
                    created_run_ids.append(run.run_id)
                    created_file_names.add(run.file_name)
                    _assert(run.status == "UPLOAD_SUCCESS", "success: expected UPLOAD_SUCCESS")
                    _assert(run.rows_loaded == 2, "success: expected rows_loaded=2")
                    lt_count = db.session.query(OdsLt).filter_by(run_id=run.run_id).count()
                    _assert(lt_count == 2, "success: expected 2 landed rows")
                    scenarios.append(("success_load", True, "ok"))
                except Exception as exc:
                    scenarios.append(("success_load", False, str(exc)))

            finally:
                _cleanup(upload_folder, created_run_ids, created_file_names)

    print("Manual upload checks:")
    failed = 0
    for name, passed, detail in scenarios:
        status = "PASS" if passed else "FAIL"
        print(f"- {name}: {status} ({detail})")
        if not passed:
            failed += 1

    print(f"Cleanup removed run_ids={created_run_ids} files={sorted(created_file_names)}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    run_manual_checks()
