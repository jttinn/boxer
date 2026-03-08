# ODS LT Upload Utility - Runbook

## Scope
This runbook covers Phase 1 of the Boxer Utilities upload feature:
- Upload a CSV file from UI
- Land records in `ods.ods_lt`
- Log run metadata in `ods.ods_load_runs`

## Prerequisites
- MySQL schema and tables exist:
  - `ods.ods_load_runs`
  - `ods.ods_lt`
- Boxer app is configured with DB credentials in `.env`.
- `C:/PythonScripts/boxer/uploads` exists (app also auto-creates this at startup).
- Dependencies are installed in `venv`.

## Start The App
From project root:

```powershell
.\venv\Scripts\python.exe run.py
```

Open:
- `http://127.0.0.1:5000/`

## Upload Flow (UI)
1. In left nav, go to `Utilities` -> `Upload File`.
2. Select a `.csv` file.
3. Click `UPLOAD`.
4. On success, the body shows:
- Status (`UPLOAD_SUCCESS`)
- Run ID
- Rows Loaded
- Stored File

## File Rules
- Only `.csv` files are accepted.
- Expected format: Excel `CSV UTF-8 (Comma delimited)`.
- Stored name format in `uploads`:
- `<original_stem>_<yymmddhhmmss>.csv` (UTC)

## CSV Validation Rules
- Header row is required.
- Header column count must be `<= 73`.
- Header-only file (no data rows) fails with `No records found`.
- Any data row with more values than header fails the entire upload.
- Short rows are padded with NULL values.
- Blank/whitespace values are stored as NULL.
- CSV headers are never mapped to table column names.

## Mapping Rules
By position:
- CSV col 1 -> `lt_key_001`
- CSV col 2 -> `lt_key_002`
- CSV col 3 -> `lt_key_003`
- CSV col 4+ -> `lt_field_001` onward

## Run Logging (`ods_load_runs`)
For each attempted CSV upload (after file save), a run row is created and updated:
- Initial status: `UPLOAD_IN_PROGRESS`
- Success status: `UPLOAD_SUCCESS`
- Error status: `UPLOAD_ERROR`
- `rows_loaded` updated on success
- `error_message` populated on failure

## Transaction Behavior
Load is all-or-nothing:
- On error, landed rows for the run are rolled back.
- Run log status is finalized to `UPLOAD_ERROR`.

## Quick SQL Checks
Use these queries after a run:

```sql
SELECT run_id, file_name, rows_loaded, status, start_upload_ts, finish_upload_ts
FROM ods.ods_load_runs
ORDER BY run_id DESC
LIMIT 20;
```

```sql
SELECT run_id, COUNT(*) AS row_count
FROM ods.ods_lt
GROUP BY run_id
ORDER BY run_id DESC
LIMIT 20;
```

## Manual Verification Script
A real-write validation script is provided:
- `C:/PythonScripts/boxer/utilities/manual_upload_test.py`

Run:

```powershell
.\venv\Scripts\python.exe utilities\manual_upload_test.py
```

Notes:
- Script writes test data to real ODS tables and `uploads`.
- Script cleans up created rows/files at the end.

## Common Errors And Meanings
- `Please select a CSV file before clicking UPLOAD.`
- No file was attached to the form.

- `Only .csv files are allowed.`
- Uploaded file extension is not `.csv`.

- `CSV header row is required.`
- File is empty or first row has no usable header values.

- `CSV has <n> columns; maximum allowed is 73.`
- Header width exceeds allowed limit.

- `No records found`
- CSV has header but no data rows.

- `CSV row has more values than the header at line <n>.`
- At least one row exceeds header width; upload fails entirely.

- `Upload failed due to an unexpected system error.`
- Non-validation failure occurred; check application logs and DB connectivity.

## Out Of Scope (Phase 1)
- Upload history page
- Header canonicalization/mapping logic
- File-type specific processing behavior
