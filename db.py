import sqlite3, hashlib, os
DB = "data/app.db"

def conn():
    return sqlite3.connect(DB, check_same_thread=False)

def _hash(pw, salt): return hashlib.sha256((salt + pw).encode()).hexdigest()

def init():
    c = conn()
    c.execute("""CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE,
                 salt TEXT, pw_hash TEXT, role TEXT CHECK(role IN ('student','admin')), full_name TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS predictions(id INTEGER PRIMARY KEY, user_id INTEGER, probability REAL,
                 placed INTEGER, salary_band TEXT, resume_score INTEGER, created TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    c.commit()
    if not c.execute("SELECT 1 FROM users WHERE username='admin'").fetchone():
        add_user("admin", "admin123", "admin", "Placement Officer")
        add_user("student", "student123", "student", "Demo Student")

def add_user(username, pw, role="student", name=""):
    salt = os.urandom(8).hex()
    try:
        c = conn()
        c.execute("INSERT INTO users(username,salt,pw_hash,role,full_name) VALUES(?,?,?,?,?)",
                  (username.strip().lower(), salt, _hash(pw, salt), role, name)); c.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def login(username, pw):
    r = conn().execute("SELECT id,salt,pw_hash,role,full_name FROM users WHERE username=?", (username.strip().lower(),)).fetchone()
    if r and _hash(pw, r[1]) == r[2]:
        return {"id": r[0], "role": r[3], "name": r[4] or username}
    return None

def save_prediction(uid, prob, placed, band, resume_score=None):
    c = conn()
    c.execute("INSERT INTO predictions(user_id,probability,placed,salary_band,resume_score) VALUES(?,?,?,?,?)",
              (uid, prob, int(placed), band, resume_score)); c.commit()

def history(uid):
    import pandas as pd
    return pd.read_sql("SELECT created,probability,placed,salary_band,resume_score FROM predictions WHERE user_id=? ORDER BY id DESC",
                       conn(), params=(uid,))
