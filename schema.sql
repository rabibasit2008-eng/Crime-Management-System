-- ============================================================
-- Crime Management System — MySQL Schema
-- NUST SEECS | CS-220 Database Systems | Spring 2026
-- ============================================================

CREATE DATABASE IF NOT EXISTS crime_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE crime_db;

-- ── CASES ─────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS cases (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    fir_id       VARCHAR(50),
    crime_id     VARCHAR(50),
    case_id      VARCHAR(50),
    crime_type   VARCHAR(100),
    crime_date   DATE,
    crime_time   TIME,
    crime_city   VARCHAR(100),
    crime_location VARCHAR(255),
    crime_desc   TEXT,
    case_status  VARCHAR(50)  DEFAULT 'Open',
    fir_desc     TEXT,
    fir_officer  VARCHAR(50),
    fir_date     DATETIME,
    created_at   DATETIME     DEFAULT CURRENT_TIMESTAMP
);

-- ── VICTIMS ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS victims (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    case_db_id   INT,
    name         VARCHAR(200),
    dob          DATE,
    cnic         VARCHAR(20),
    gender       VARCHAR(20),
    FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
);

-- ── WITNESSES ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS witnesses (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    case_db_id   INT,
    name         VARCHAR(200),
    dob          DATE,
    cnic         VARCHAR(20),
    gender       VARCHAR(20),
    credibility  VARCHAR(20),
    FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
);

-- ── SUSPECTS ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS suspects (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    case_db_id   INT,
    name         VARCHAR(200),
    dob          DATE,
    cnic         VARCHAR(20),
    gender       VARCHAR(20),
    status       VARCHAR(50),
    FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
);

-- ── EVIDENCE ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS evidence (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    case_db_id   INT,
    item_type    VARCHAR(100),
    description  TEXT,
    location     VARCHAR(255),
    collected_on DATE,
    officer_id   VARCHAR(50),
    FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
);

-- ── ARRESTS ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS arrests (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    suspect_db_id   INT,
    case_db_id      INT,
    arrested_on     DATETIME,
    location        VARCHAR(255),
    city            VARCHAR(100),
    officer_id      VARCHAR(50),
    FOREIGN KEY (suspect_db_id) REFERENCES suspects(id) ON DELETE CASCADE,
    FOREIGN KEY (case_db_id)    REFERENCES cases(id)   ON DELETE CASCADE
);

-- ── TRIALS ────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS trials (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    arrest_db_id    INT,
    case_db_id      INT,
    court_name      VARCHAR(200),
    judge           VARCHAR(200),
    hearing_date    DATE,
    verdict         VARCHAR(50),
    FOREIGN KEY (arrest_db_id) REFERENCES arrests(id) ON DELETE CASCADE,
    FOREIGN KEY (case_db_id)   REFERENCES cases(id)   ON DELETE CASCADE
);

-- ── CRIMINAL RECORDS ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS criminal_records (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    trial_db_id     INT,
    suspect_db_id   INT,
    sentence        TEXT,
    FOREIGN KEY (trial_db_id)   REFERENCES trials(id)   ON DELETE CASCADE,
    FOREIGN KEY (suspect_db_id) REFERENCES suspects(id) ON DELETE CASCADE
);
