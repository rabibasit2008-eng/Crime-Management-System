# Crime Management System 🔍
**NUST SEECS — Database Systems Project**

A full-stack web application for managing crime cases, built with **Flask** and **MySQL**. Features a cinematic dark-themed UI and a normalized relational database (3NF schema).

---

## Features

- **7-Step Case Filing** — FIR → Victims → Witnesses → Suspects → Evidence → Arrests & Trials → Final Report
- **Person Lookup** — Search victims, witnesses, and suspects by ID from the live database
- **Criminal Record** — Full arrest → trial → conviction timeline per suspect
- **Persistent Storage** — All case data saved to MySQL via REST API
- **Print / Export** — Generate a printable investigation report

---

## Tech Stack

| Layer    | Technology              |
|----------|-------------------------|
| Backend  | Python 3, Flask         |
| Database | MySQL 8.0 (3NF schema)  |
| Frontend | HTML, CSS, JS (vanilla) |

---

## Project Structure

```
crime_project/
├── app.py                  # Flask backend with REST API
├── schema.sql              # MySQL schema (run this to set up the DB)
├── requirements.txt        # Python dependencies
├── database_schema.xlsx    # 3NF normalized schema diagram
├── .env.example            # Environment variable template
├── README.md
├── .gitignore
└── templates/
    └── index.html          # Frontend (HTML + CSS + JS)
```

---

## Setup & Run

### 1. Install MySQL
Download and install [MySQL Community Server](https://dev.mysql.com/downloads/mysql/).
Make sure the MySQL service is running.

### 2. Create the database
```bash
mysql -u root -p < schema.sql
```
This creates the `crime_db` database and all 8 tables with proper foreign keys.

### 3. Configure environment variables
```bash
cp .env.example .env
```
Edit `.env` with your MySQL credentials:
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password_here
DB_NAME=crime_db
```

### 4. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the app
```bash
python app.py
```
Then open [http://localhost:5000](http://localhost:5000) in your browser.

---

## Database Schema (3NF)

The database is fully normalized to **Third Normal Form (3NF)**. All 8 tables:

| Table              | Description                          |
|--------------------|--------------------------------------|
| `cases`            | Core case record with status         |
| `victims`          | Victim personal details              |
| `witnesses`        | Witness details + credibility        |
| `suspects`         | Suspect records                      |
| `evidence`         | Evidence items per case              |
| `arrests`          | Arrest records linked to suspects    |
| `trials`           | Court trial records                  |
| `criminal_records` | Final sentencing record              |

See `schema.sql` for the full schema and `database_schema.xlsx` for the 3NF diagram.

---

## API Endpoints

| Method | Endpoint                          | Description                        |
|--------|-----------------------------------|------------------------------------|
| GET    | `/`                               | Serve the web app                  |
| GET    | `/api/cases`                      | List all saved cases               |
| POST   | `/api/save-case`                  | Save a full case with all entities |
| GET    | `/api/lookup/<type>/<id>`         | Lookup victim / witness / suspect  |
| GET    | `/api/criminal-record/<suspect_id>` | Full arrest → trial → conviction |

---

## Team

NUST SEECS — Database Systems Course Project
