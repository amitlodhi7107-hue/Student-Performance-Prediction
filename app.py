import os
import sqlite3
from functools import wraps
from pathlib import Path
from dotenv import load_dotenv

import joblib
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from sklearn.ensemble import RandomForestRegressor

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
DB_PATH = BASE_DIR / "students.db"
MODEL_PATH = BASE_DIR / "student_model.joblib"
DATA_PATH = BASE_DIR / "student_data.csv"

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-deployment")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

FEATURES = ["study_hours", "attendance", "previous_score", "assignments_completed"]

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_no TEXT NOT NULL UNIQUE,
                study_hours REAL NOT NULL,
                attendance REAL NOT NULL,
                previous_score REAL NOT NULL,
                assignments_completed REAL NOT NULL,
                predicted_score REAL NOT NULL,
                performance TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def ensure_dataset():
    if DATA_PATH.exists():
        return
    rng = np.random.default_rng(42)
    rows = []
    for i in range(1, 151):
        study = round(float(rng.uniform(0.5, 8)), 1)
        attendance = round(float(rng.uniform(45, 100)), 1)
        previous = round(float(rng.uniform(25, 95)), 1)
        assignments = round(float(rng.uniform(20, 100)), 1)
        score = 0.25 * study * 8 + 0.25 * attendance + 0.30 * previous + 0.20 * assignments
        score += float(rng.normal(0, 4))
        score = max(0, min(100, score))
        rows.append([study, attendance, previous, assignments, round(score, 1)])
    pd.DataFrame(rows, columns=FEATURES + ["final_score"]).to_csv(DATA_PATH, index=False)

def load_model():
    if MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    ensure_dataset()
    data = pd.read_csv(DATA_PATH)
    model = RandomForestRegressor(n_estimators=150, random_state=42)
    model.fit(data[FEATURES], data["final_score"])
    joblib.dump(model, MODEL_PATH)
    return model

init_db()
model = load_model()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        students = con.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
        total = con.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        avg = con.execute("SELECT AVG(predicted_score) FROM students").fetchone()[0]
    return render_template("dashboard.html", students=students, total=total,
                           avg=round(avg or 0, 1))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("home"))
        flash("Username ya password galat hai.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/add", methods=["POST"])
@login_required
def add_student():
    try:
        name = request.form["name"].strip()
        roll_no = request.form["roll_no"].strip()
        values = [float(request.form[k]) for k in FEATURES]
        if not name or not roll_no:
            raise ValueError("Name aur roll number zaroori hain.")
        study, attendance, previous, assignments = values
        if not (0 <= attendance <= 100 and 0 <= previous <= 100 and 0 <= assignments <= 100 and 0 <= study <= 24):
            raise ValueError("Values valid range mein enter karein.")
        predicted = float(model.predict(pd.DataFrame([values], columns=FEATURES))[0])
        predicted = max(0, min(100, predicted))
        label = "Excellent" if predicted >= 80 else "Good" if predicted >= 60 else "Needs Improvement"
        with sqlite3.connect(DB_PATH) as con:
            con.execute("""INSERT INTO students
                (name, roll_no, study_hours, attendance, previous_score,
                 assignments_completed, predicted_score, performance)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (name, roll_no, study, attendance, previous, assignments,
                 round(predicted, 1), label))
        flash(f"Prediction saved! Estimated score: {predicted:.1f}/100 ({label})")
    except sqlite3.IntegrityError:
        flash("Ye roll number pehle se maujood hai.")
    except (ValueError, KeyError) as exc:
        flash(f"Input error: {exc}")
    return redirect(url_for("home"))

@app.route("/delete/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    with sqlite3.connect(DB_PATH) as con:
        con.execute("DELETE FROM students WHERE id = ?", (student_id,))
    flash("Student record delete ho gaya.")
    return redirect(url_for("home"))

@app.route("/health")
def health():
    return jsonify({"status": "ok", "message": "Student Performance Prediction API is running"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)

