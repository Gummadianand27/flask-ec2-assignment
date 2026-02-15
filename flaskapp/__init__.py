import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, send_file, abort

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "users.db")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR

def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            firstname TEXT,
            lastname TEXT,
            email TEXT,
            address TEXT,
            file_path TEXT,
            word_count INTEGER
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return redirect(url_for("register"))

# 4a: Registration page
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                  (username, password))
        conn.commit()
        conn.close()

        return redirect(url_for("details", username=username))
    return render_template("register.html")

# 4b: User details
@app.route("/details/<username>", methods=["GET", "POST"])
def details(username):
    if request.method == "POST":
        firstname = request.form["firstname"]
        lastname = request.form["lastname"]
        email = request.form["email"]
        address = request.form["address"]

        conn = get_db()
        c = conn.cursor()
        c.execute("""
            UPDATE users
            SET firstname=?, lastname=?, email=?, address=?
            WHERE username=?
        """, (firstname, lastname, email, address, username))
        conn.commit()
        conn.close()

        return redirect(url_for("display", username=username))
    return render_template("details.html", username=username)

# 4c: Display page
@app.route("/display/<username>")
def display(username):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=?", (username,))
    user = c.fetchone()
    conn.close()
    return render_template("display.html", user=user)

# 4d: Re-login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?",
                  (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            return redirect(url_for("display", username=username))
    return render_template("login.html")

# 4e: Upload file
@app.route("/upload/<username>", methods=["POST"])
def upload(username):
    file = request.files["file"]
    path = os.path.join(UPLOAD_DIR, f"{username}_Limerick.txt")
    file.save(path)

    with open(path, "r") as f:
        wc = len(f.read().split())

    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE users SET file_path=?, word_count=? WHERE username=?",
              (path, wc, username))
    conn.commit()
    conn.close()

    return redirect(url_for("display", username=username))

@app.route("/download/<username>")
def download(username):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT file_path FROM users WHERE username=?", (username,))
    row = c.fetchone()
    conn.close()
    return send_file(row["file_path"], as_attachment=True)
