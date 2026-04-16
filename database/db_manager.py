"""
database/db_manager.py
"""
import sqlite3
import hashlib
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "db.sqlite")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def create_tables():
    conn = get_connection()
    cur  = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS researchers (
        id            TEXT PRIMARY KEY,
        name          TEXT NOT NULL DEFAULT '',
        email         TEXT DEFAULT '',
        password_hash TEXT NOT NULL,
        role          TEXT DEFAULT 'researcher',
        created_at    TEXT
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        fetus_id            TEXT PRIMARY KEY,
        researcher_id       TEXT,
        father_name         TEXT,
        mother_name         TEXT,
        mother_age          INTEGER,
        father_age          INTEGER DEFAULT 0,
        pregnancy_week      INTEGER,
        sickle_cell_father  INTEGER DEFAULT 0,
        sickle_cell_mother  INTEGER DEFAULT 0,
        lactose_intolerance INTEGER DEFAULT 0,
        vitamin_deficiency  INTEGER DEFAULT 0,
        known_snp_mutation  INTEGER DEFAULT 0,
        created_at          TEXT,
        FOREIGN KEY (researcher_id) REFERENCES researchers(id)
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id                INTEGER PRIMARY KEY AUTOINCREMENT,
        fetus_id          TEXT,
        researcher_id     TEXT,
        sickle_cell_risk  TEXT,
        sickle_cell_pct   REAL,
        lactose_risk      TEXT,
        lactose_pct       REAL,
        vitamin_risk      TEXT,
        vitamin_pct       REAL,
        eye_color         TEXT,
        hair_color        TEXT,
        skin_pigmentation TEXT,
        best_model        TEXT,
        snp_features      TEXT,
        overall_risk      TEXT,
        created_at        TEXT,
        FOREIGN KEY (fetus_id) REFERENCES patients(fetus_id)
    )""")

    conn.commit()
    conn.close()


def seed_researchers():
    conn = get_connection()
    cur  = conn.cursor()
    defaults = [
        ("RES001", "Dr. Alice Smith",   "alice@genomics.lab"),
        ("RES002", "Dr. Raj Patel",     "raj@genomics.lab"),
        ("RES003", "Dr. Maria Johnson", "maria@genomics.lab"),
    ]
    for rid, name, email in defaults:
        cur.execute(
            "INSERT OR IGNORE INTO researchers "
            "(id,name,email,password_hash,role,created_at) VALUES (?,?,?,?,?,?)",
            (rid, name, email, hash_password("genomics123"),
             "researcher", datetime.utcnow().isoformat())
        )
    conn.commit()
    conn.close()


def init_database():
    create_tables()
    seed_researchers()


def validate_login(user_id: str, password: str):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute(
        "SELECT * FROM researchers WHERE id=? AND password_hash=?",
        (user_id.strip().upper(), hash_password(password))
    )
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def create_researcher(name: str, email: str, password: str):
    conn = get_connection()
    cur  = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM researchers")
    count  = cur.fetchone()[0]
    new_id = f"RES{count + 1:03d}"

    cur.execute("SELECT id FROM researchers WHERE email=?", (email.strip().lower(),))
    if cur.fetchone():
        conn.close()
        return False, "An account with this email already exists."

    try:
        cur.execute(
            "INSERT INTO researchers (id,name,email,password_hash,role,created_at) "
            "VALUES (?,?,?,?,?,?)",
            (new_id, name.strip(), email.strip().lower(),
             hash_password(password), "researcher",
             datetime.utcnow().isoformat())
        )
        conn.commit()
        conn.close()
        return True, new_id
    except sqlite3.IntegrityError as e:
        conn.close()
        return False, str(e)


def researcher_exists(researcher_id: str) -> bool:
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("SELECT 1 FROM researchers WHERE id=?", (researcher_id,))
    r    = cur.fetchone()
    conn.close()
    return r is not None


def save_patient(fetus_id, researcher_id, father_name, mother_name,
                 mother_age, father_age, pregnancy_week,
                 sickle_father, sickle_mother,
                 lactose, vitamin, known_snp):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO patients
        (fetus_id, researcher_id, father_name, mother_name,
         mother_age, father_age, pregnancy_week,
         sickle_cell_father, sickle_cell_mother,
         lactose_intolerance, vitamin_deficiency, known_snp_mutation, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (fetus_id, researcher_id, father_name, mother_name,
          mother_age, father_age, pregnancy_week,
          int(sickle_father), int(sickle_mother),
          int(lactose), int(vitamin), int(known_snp),
          datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def get_patients(researcher_id: str):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        SELECT p.*, pr.sickle_cell_risk, pr.sickle_cell_pct,
               pr.lactose_risk, pr.lactose_pct,
               pr.vitamin_risk, pr.vitamin_pct,
               pr.eye_color, pr.hair_color, pr.skin_pigmentation,
               pr.best_model, pr.overall_risk, pr.created_at as pred_date
        FROM patients p
        LEFT JOIN predictions pr ON p.fetus_id = pr.fetus_id
        WHERE p.researcher_id = ?
        ORDER BY p.created_at DESC
    """, (researcher_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_patient_count(researcher_id: str) -> int:
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM patients WHERE researcher_id=?", (researcher_id,))
    c    = cur.fetchone()[0]
    conn.close()
    return c


def get_prediction_count(researcher_id: str) -> int:
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM predictions WHERE researcher_id=?", (researcher_id,))
    c    = cur.fetchone()[0]
    conn.close()
    return c


def save_prediction(fetus_id, researcher_id,
                    sickle_risk, sickle_pct,
                    lactose_risk, lactose_pct,
                    vitamin_risk, vitamin_pct,
                    eye_color, hair_color, skin,
                    best_model, snp_features: dict,
                    overall_risk: str):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        INSERT INTO predictions
        (fetus_id, researcher_id,
         sickle_cell_risk, sickle_cell_pct,
         lactose_risk, lactose_pct,
         vitamin_risk, vitamin_pct,
         eye_color, hair_color, skin_pigmentation,
         best_model, snp_features, overall_risk, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (fetus_id, researcher_id,
          sickle_risk, float(sickle_pct),
          lactose_risk, float(lactose_pct),
          vitamin_risk, float(vitamin_pct),
          eye_color, hair_color, skin,
          best_model, json.dumps(snp_features),
          overall_risk, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def get_risk_distribution(researcher_id: str) -> dict:
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        SELECT overall_risk, COUNT(*) as cnt
        FROM predictions
        WHERE researcher_id=?
        GROUP BY overall_risk
    """, (researcher_id,))
    rows = cur.fetchall()
    conn.close()
    dist = {"Low": 0, "Moderate": 0, "High": 0}
    for r in rows:
        if r["overall_risk"] in dist:
            dist[r["overall_risk"]] = r["cnt"]
    return dist


if __name__ == "__main__":
    init_database()
    print("Database initialized.")
