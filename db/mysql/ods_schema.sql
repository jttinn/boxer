/* 
File: db/mysql/ods_schema.sql
Version: 1.0.0
Last updated: 2026-03-07
Description:
    Defines ODS-level tables for file upload tracking and generic landing
    storage, including:
      - ods_load_runs: one row per file upload
      - ods_lt: generic landing table for uploaded records
*/

-- ------------------------------------------------------------
-- Ensure ODS schema exists (safe if already created)
-- ------------------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `ods`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `ods`;

-- ============================================================
-- Drop existing tables in dependency order
-- ============================================================

-- Child table first (references ods_load_runs)
DROP TABLE IF EXISTS `ods_lt`;

-- Parent table
DROP TABLE IF EXISTS `ods_load_runs`;

-- ============================================================
-- Table: ods_load_runs
--   One record per file upload into ODS.
--   Tracks timing, row counts, status, and any error message.
-- ============================================================
CREATE TABLE `ods_load_runs` (
   `run_id` int NOT NULL AUTO_INCREMENT,
   `file_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
   `rows_loaded` int NOT NULL DEFAULT '0',
   `start_upload_ts` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
   `finish_upload_ts` datetime DEFAULT NULL,
   `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'UPLOAD_IN_PROGRESS',
   `error_message` text COLLATE utf8mb4_unicode_ci,
   `file_type_token` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
   `canonical_header_count` int DEFAULT NULL,
   PRIMARY KEY (`run_id`),
   KEY `idx_ods_load_runs_start_ts` (`start_upload_ts`),
   KEY `idx_ods_load_runs_status` (`status`),
   KEY `idx_ods_load_runs_file_name` (`file_name`)
 ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- Table: ods_lt
--   Generic ODS landing table for CSV-style uploads.
--   Each row belongs to a load run (run_id).
--   CSV columns are mapped sequentially into lt_key_001, lt_key_002, lt_key_003, lt_field_001..070.
-- ============================================================
CREATE TABLE `ods_lt` (
    `rec_id`        INT NOT NULL AUTO_INCREMENT,
    `run_id`        INT NOT NULL,
    `lt_key_001`    VARCHAR(250),
    `lt_key_002`    VARCHAR(250),
    `lt_key_003`    VARCHAR(250),
    `lt_field_001`  TEXT,
    `lt_field_002`  TEXT,
    `lt_field_003`  TEXT,
    `lt_field_004`  TEXT,
    `lt_field_005`  TEXT,
    `lt_field_006`  TEXT,
    `lt_field_007`  TEXT,
    `lt_field_008`  TEXT,
    `lt_field_009`  TEXT,
    `lt_field_010`  TEXT,
    `lt_field_011`  TEXT,
    `lt_field_012`  TEXT,
    `lt_field_013`  TEXT,
    `lt_field_014`  TEXT,
    `lt_field_015`  TEXT,
    `lt_field_016`  TEXT,
    `lt_field_017`  TEXT,
    `lt_field_018`  TEXT,
    `lt_field_019`  TEXT,
    `lt_field_020`  TEXT,
    `lt_field_021`  TEXT,
    `lt_field_022`  TEXT,
    `lt_field_023`  TEXT,
    `lt_field_024`  TEXT,
    `lt_field_025`  TEXT,
    `lt_field_026`  TEXT,
    `lt_field_027`  TEXT,
    `lt_field_028`  TEXT,
    `lt_field_029`  TEXT,
    `lt_field_030`  TEXT,
    `lt_field_031`  TEXT,
    `lt_field_032`  TEXT,
    `lt_field_033`  TEXT,
    `lt_field_034`  TEXT,
    `lt_field_035`  TEXT,
    `lt_field_036`  TEXT,
    `lt_field_037`  TEXT,
    `lt_field_038`  TEXT,
    `lt_field_039`  TEXT,
    `lt_field_040`  TEXT,
    `lt_field_041`  TEXT,
    `lt_field_042`  TEXT,
    `lt_field_043`  TEXT,
    `lt_field_044`  TEXT,
    `lt_field_045`  TEXT,
    `lt_field_046`  TEXT,
    `lt_field_047`  TEXT,
    `lt_field_048`  TEXT,
    `lt_field_049`  TEXT,
    `lt_field_050`  TEXT,
    `lt_field_051`  TEXT,
    `lt_field_052`  TEXT,
    `lt_field_053`  TEXT,
    `lt_field_054`  TEXT,
    `lt_field_055`  TEXT,
    `lt_field_056`  TEXT,
    `lt_field_057`  TEXT,
    `lt_field_058`  TEXT,
    `lt_field_059`  TEXT,
    `lt_field_060`  TEXT,
    `lt_field_061`  TEXT,
    `lt_field_062`  TEXT,
    `lt_field_063`  TEXT,
    `lt_field_064`  TEXT,
    `lt_field_065`  TEXT,
    `lt_field_066`  TEXT,
    `lt_field_067`  TEXT,
    `lt_field_068`  TEXT,
    `lt_field_069`  TEXT,
    `lt_field_070`  TEXT,

    `ods_lt_ts`     TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT `PK_ods_lt`
        PRIMARY KEY (`rec_id`),

    KEY `ods_lt_idx0` (`run_id`),
    KEY `ods_lt_idx1` (`lt_key_001`),
    KEY `ods_lt_idx2` (`lt_key_002`),
    KEY `ods_lt_idx3` (`lt_key_003`),

    CONSTRAINT `ods_lt_ibfk_1`
        FOREIGN KEY (`run_id`)
        REFERENCES `ods_load_runs` (`run_id`)
        ON DELETE CASCADE
        ON UPDATE RESTRICT
) ENGINE=InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci;