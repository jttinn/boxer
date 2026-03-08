# ODS LT Upload Utility - Phase 1 Requirements

## Purpose
Provide a generic CSV upload utility in Boxer that lands data into `ods_lt` and logs each upload run in `ods_load_runs`.

## Target Tables
- `ods_load_runs`
- `ods_lt`

## Core Flow
1. User opens Utilities -> Upload File screen.
2. User selects a CSV file and clicks `UPLOAD`.
3. App validates file and CSV structure.
4. App copies file into `boxer/uploads` using UTC timestamped filename.
5. App creates a run log row in `ods_load_runs`.
6. App loads CSV data into `ods_lt` under the generated `run_id`.
7. App updates run status to `UPLOAD_SUCCESS` or `UPLOAD_ERROR`.
8. App shows either success page or user-friendly error message.

## Upload/File Rules
- Accepted file type: `.csv` only.
- Required file format: Excel `CSV UTF-8 (Comma delimited)`.
- If upload is attempted with no file selected, show validation error.
- Non-CSV files must be rejected.
- No upload size limit is enforced in Phase 1.
- CSV parser behavior must respect quoted fields so commas inside quoted values do not split columns.
  - Example row segment: `"$1,234.56","Smith, James Jones"` is parsed as 2 fields.

## Stored Filename Rule
- Save uploaded file in `boxer/uploads`.
- Stored filename format:
  - `<original_name_without_ext>_<yymmddhhmmss>.csv`
- Timestamp must use UTC.
- Example:
  - user uploads `prices.csv`
  - stored file: `prices_260307162633.csv`

## CSV Structural Rules
- Header row is mandatory.
- Maximum header column count is 73.
- If header columns > 73, fail upload.
- If CSV has header but zero data rows, fail upload with: `No records found`.
- If any data row has more values than header count, fail entire upload.
- If a data row has fewer values than header count, missing values are loaded as NULL.
- Duplicate rows are allowed.

## Column Mapping to `ods_lt`
- Mapping is by position only.
- CSV column 1 -> `lt_key_001`
- CSV column 2 -> `lt_key_002`
- CSV column 3 -> `lt_key_003`
- CSV column 4+ -> `lt_field_001` onward
- `lt_key_001..003` may be NULL.
- CSV headers are not mapped to `ods_lt` column names.

## Run Logging (`ods_load_runs`)
- `run_id` is auto-increment and is the foreign key in `ods_lt`.
- `file_name` stores the base stored filename (no path).
- Status lifecycle:
  - start: `UPLOAD_IN_PROGRESS`
  - success: `UPLOAD_SUCCESS`
  - failure: `UPLOAD_ERROR`
- `rows_loaded` stores number of inserted records.
- `start_upload_ts` and `finish_upload_ts` are populated per run.
- `error_message` stores failure reason when status is `UPLOAD_ERROR`.
- `file_type_token` and `canonical_header_count` remain NULL for Phase 1.

## Transaction Behavior
- Upload load is all-or-nothing.
- On any processing error, rollback landed `ods_lt` rows for the run and mark run as `UPLOAD_ERROR`.

## UI Requirements
- Add `Upload File` under Utilities in left navigation.
- Upload form is rendered within existing app shell body (header/sidebar remain visible).
- Breadcrumb must reflect current body view.
- On success, render a dedicated success view in the body showing:
  - status
  - `run_id`
  - number of rows loaded
- On error, render a user-friendly message in the upload flow.

## Out of Scope (Phase 1)
- Upload history page
- Header canonicalization/mapping logic
- File-type specific processing behavior
