from flask import Flask, render_template, request, jsonify
import mysql.connector
import os

app = Flask(__name__)

# ── DB CONFIG ─────────────────────────────────────────────────────────────────
# Edit these values to match your MySQL setup
DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "localhost"),
    "port":     int(os.getenv("DB_PORT", 3306)),
    "user":     os.getenv("DB_USER",     "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME",     "crime_db"),
}

def get_db():
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn

def init_db():
    # Connect without specifying DB first, to create it if needed
    cfg = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = mysql.connector.connect(**cfg)
    c = conn.cursor()
    c.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    conn.database = DB_CONFIG["database"]

    statements = [
        """CREATE TABLE IF NOT EXISTS cases (
            id INT AUTO_INCREMENT PRIMARY KEY,
            fir_id VARCHAR(50),
            crime_id VARCHAR(50),
            case_id VARCHAR(50),
            crime_type VARCHAR(100),
            crime_date DATE,
            crime_time TIME,
            crime_city VARCHAR(100),
            crime_location VARCHAR(255),
            crime_desc TEXT,
            case_status VARCHAR(50) DEFAULT 'Open',
            fir_desc TEXT,
            fir_officer VARCHAR(50),
            fir_date DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS victims (
            id INT AUTO_INCREMENT PRIMARY KEY,
            case_db_id INT,
            name VARCHAR(200),
            dob DATE,
            cnic VARCHAR(20),
            gender VARCHAR(20),
            FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
        )""",
        """CREATE TABLE IF NOT EXISTS witnesses (
            id INT AUTO_INCREMENT PRIMARY KEY,
            case_db_id INT,
            name VARCHAR(200),
            dob DATE,
            cnic VARCHAR(20),
            gender VARCHAR(20),
            credibility VARCHAR(20),
            FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
        )""",
        """CREATE TABLE IF NOT EXISTS suspects (
            id INT AUTO_INCREMENT PRIMARY KEY,
            case_db_id INT,
            name VARCHAR(200),
            dob DATE,
            cnic VARCHAR(20),
            gender VARCHAR(20),
            status VARCHAR(50),
            FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
        )""",
        """CREATE TABLE IF NOT EXISTS evidence (
            id INT AUTO_INCREMENT PRIMARY KEY,
            case_db_id INT,
            item_type VARCHAR(100),
            description TEXT,
            location VARCHAR(255),
            collected_on DATE,
            officer_id VARCHAR(50),
            FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
        )""",
        """CREATE TABLE IF NOT EXISTS arrests (
            id INT AUTO_INCREMENT PRIMARY KEY,
            suspect_db_id INT,
            case_db_id INT,
            arrested_on DATETIME,
            location VARCHAR(255),
            city VARCHAR(100),
            officer_id VARCHAR(50),
            FOREIGN KEY (suspect_db_id) REFERENCES suspects(id) ON DELETE CASCADE,
            FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
        )""",
        """CREATE TABLE IF NOT EXISTS trials (
            id INT AUTO_INCREMENT PRIMARY KEY,
            arrest_db_id INT,
            case_db_id INT,
            court_name VARCHAR(200),
            judge VARCHAR(200),
            hearing_date DATE,
            verdict VARCHAR(50),
            FOREIGN KEY (arrest_db_id) REFERENCES arrests(id) ON DELETE CASCADE,
            FOREIGN KEY (case_db_id) REFERENCES cases(id) ON DELETE CASCADE
        )""",
        """CREATE TABLE IF NOT EXISTS criminal_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            trial_db_id INT,
            suspect_db_id INT,
            sentence TEXT,
            FOREIGN KEY (trial_db_id) REFERENCES trials(id) ON DELETE CASCADE,
            FOREIGN KEY (suspect_db_id) REFERENCES suspects(id) ON DELETE CASCADE
        )""",
    ]

    for stmt in statements:
        c.execute(stmt)

    conn.commit()
    c.close()
    conn.close()
    print("Database initialized successfully.")

# ── HELPER ────────────────────────────────────────────────────────────────────
def or_none(val):
    """Return None for empty strings so MySQL stores NULL."""
    if val == "" or val is None:
        return None
    return val

# ── ROUTES ────────────────────────────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/cases", methods=["GET"])
def get_cases():
    conn = get_db()
    c = conn.cursor(dictionary=True)
    c.execute("SELECT id, case_id, crime_type, crime_city, case_status, created_at FROM cases ORDER BY created_at DESC")
    cases = c.fetchall()
    c.close()
    conn.close()
    # Convert datetime to string for JSON
    for case in cases:
        if case.get("created_at"):
            case["created_at"] = str(case["created_at"])
    return jsonify(cases)

@app.route("/api/save-case", methods=["POST"])
def save_case():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    conn = get_db()
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO cases (fir_id, crime_id, case_id, crime_type, crime_date, crime_time,
                crime_city, crime_location, crime_desc, case_status, fir_desc, fir_officer, fir_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            or_none(data.get("firId")),
            or_none(data.get("crimeId")),
            or_none(data.get("caseId")),
            or_none(data.get("crimeType")),
            or_none(data.get("crimeDate")),
            or_none(data.get("crimeTime")),
            or_none(data.get("crimeCity")),
            or_none(data.get("crimeLocation")),
            or_none(data.get("crimeDesc")),
            data.get("caseStatus", "Open"),
            or_none(data.get("firDesc")),
            or_none(data.get("firOfficer")),
            or_none(data.get("firDate")),
        ))
        case_db_id = c.lastrowid

        for v in data.get("victims", []):
            c.execute(
                "INSERT INTO victims (case_db_id, name, dob, cnic, gender) VALUES (%s, %s, %s, %s, %s)",
                (case_db_id, or_none(v.get("name")), or_none(v.get("dob")), or_none(v.get("cnic")), or_none(v.get("gender")))
            )

        for w in data.get("witnesses", []):
            c.execute(
                "INSERT INTO witnesses (case_db_id, name, dob, cnic, gender, credibility) VALUES (%s, %s, %s, %s, %s, %s)",
                (case_db_id, or_none(w.get("name")), or_none(w.get("dob")), or_none(w.get("cnic")), or_none(w.get("gender")), or_none(w.get("credibility")))
            )

        suspect_db_ids = []
        for s in data.get("suspects", []):
            c.execute(
                "INSERT INTO suspects (case_db_id, name, dob, cnic, gender, status) VALUES (%s, %s, %s, %s, %s, %s)",
                (case_db_id, or_none(s.get("name")), or_none(s.get("dob")), or_none(s.get("cnic")), or_none(s.get("gender")), or_none(s.get("status")))
            )
            suspect_db_ids.append(c.lastrowid)

        for e in data.get("evidence", []):
            c.execute(
                "INSERT INTO evidence (case_db_id, item_type, description, location, collected_on, officer_id) VALUES (%s, %s, %s, %s, %s, %s)",
                (case_db_id, or_none(e.get("type")), or_none(e.get("description")), or_none(e.get("location")), or_none(e.get("collectedOn")), or_none(e.get("officerId")))
            )

        for i, arrest in enumerate(data.get("arrests", [])):
            if not arrest.get("made"):
                continue
            suspect_db_id = suspect_db_ids[i] if i < len(suspect_db_ids) else None
            c.execute(
                "INSERT INTO arrests (suspect_db_id, case_db_id, arrested_on, location, city, officer_id) VALUES (%s, %s, %s, %s, %s, %s)",
                (suspect_db_id, case_db_id, or_none(arrest.get("arrestedOn")), or_none(arrest.get("location")), or_none(arrest.get("city")), or_none(arrest.get("officerId")))
            )
            arrest_db_id = c.lastrowid

            trial = arrest.get("trial")
            if trial:
                c.execute(
                    "INSERT INTO trials (arrest_db_id, case_db_id, court_name, judge, hearing_date, verdict) VALUES (%s, %s, %s, %s, %s, %s)",
                    (arrest_db_id, case_db_id, or_none(trial.get("court")), or_none(trial.get("judge")), or_none(trial.get("hearingDate")), or_none(trial.get("verdict")))
                )
                trial_db_id = c.lastrowid

                if trial.get("verdict") == "Guilty" and trial.get("sentence"):
                    c.execute(
                        "INSERT INTO criminal_records (trial_db_id, suspect_db_id, sentence) VALUES (%s, %s, %s)",
                        (trial_db_id, suspect_db_id, trial.get("sentence"))
                    )

        conn.commit()
        return jsonify({"success": True, "case_db_id": case_db_id})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        c.close()
        conn.close()

@app.route("/api/lookup/<person_type>/<int:person_id>", methods=["GET"])
def lookup_person(person_type, person_id):
    conn = get_db()
    c = conn.cursor(dictionary=True)
    try:
        if person_type == "victim":
            c.execute(
                "SELECT v.*, ca.case_id FROM victims v JOIN cases ca ON v.case_db_id = ca.id WHERE v.id = %s",
                (person_id,)
            )
            row = c.fetchone()
        elif person_type == "witness":
            c.execute(
                "SELECT w.*, ca.case_id FROM witnesses w JOIN cases ca ON w.case_db_id = ca.id WHERE w.id = %s",
                (person_id,)
            )
            row = c.fetchone()
        elif person_type == "suspect":
            c.execute(
                "SELECT s.*, ca.case_id FROM suspects s JOIN cases ca ON s.case_db_id = ca.id WHERE s.id = %s",
                (person_id,)
            )
            row = c.fetchone()
            if not row:
                return jsonify({"found": False}), 404
            # Stringify dates
            for k in ["dob"]:
                if row.get(k): row[k] = str(row[k])
            c.execute("SELECT * FROM arrests WHERE suspect_db_id = %s ORDER BY id DESC LIMIT 1", (person_id,))
            arrest = c.fetchone()
            if arrest:
                for k in ["arrested_on"]:
                    if arrest.get(k): arrest[k] = str(arrest[k])
            row["arrest"] = arrest
            trial = None
            if arrest:
                c.execute("SELECT * FROM trials WHERE arrest_db_id = %s ORDER BY id DESC LIMIT 1", (arrest["id"],))
                trial = c.fetchone()
                if trial:
                    for k in ["hearing_date"]:
                        if trial.get(k): trial[k] = str(trial[k])
            row["trial"] = trial
            return jsonify({"found": True, "data": row})
        else:
            return jsonify({"error": "Invalid type"}), 400

        if not row:
            return jsonify({"found": False}), 404
        for k in ["dob"]:
            if row.get(k): row[k] = str(row[k])
        return jsonify({"found": True, "data": row})
    finally:
        c.close()
        conn.close()

@app.route("/api/criminal-record/<int:suspect_id>", methods=["GET"])
def criminal_record(suspect_id):
    conn = get_db()
    c = conn.cursor(dictionary=True)
    try:
        c.execute(
            "SELECT s.*, ca.case_id FROM suspects s JOIN cases ca ON s.case_db_id = ca.id WHERE s.id = %s",
            (suspect_id,)
        )
        suspect = c.fetchone()
        if not suspect:
            return jsonify({"found": False}), 404
        if suspect.get("dob"): suspect["dob"] = str(suspect["dob"])

        c.execute("SELECT * FROM arrests WHERE suspect_db_id = %s ORDER BY id DESC LIMIT 1", (suspect_id,))
        arrest = c.fetchone()
        if arrest and arrest.get("arrested_on"):
            arrest["arrested_on"] = str(arrest["arrested_on"])

        trial = None
        record = None
        if arrest:
            c.execute("SELECT * FROM trials WHERE arrest_db_id = %s ORDER BY id DESC LIMIT 1", (arrest["id"],))
            trial = c.fetchone()
            if trial:
                if trial.get("hearing_date"): trial["hearing_date"] = str(trial["hearing_date"])
                c.execute("SELECT * FROM criminal_records WHERE trial_db_id = %s LIMIT 1", (trial["id"],))
                record = c.fetchone()

        return jsonify({
            "found": True,
            "suspect": suspect,
            "arrest": arrest,
            "trial": trial,
            "criminal_record": record
        })
    finally:
        c.close()
        conn.close()

if __name__ == "__main__":
    init_db()
    app.run(debug=False)
