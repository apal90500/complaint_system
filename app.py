from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"


# ---------------- DATABASE ----------------
def get_db():
    return sqlite3.connect("database.db")


def init_db():
    con = get_db()
    cur = con.cursor()

    # users table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    # complaints table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        complaint TEXT,
        status TEXT
    )
    """)

    con.commit()
    con.close()


# ---------------- ROUTES ----------------
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        con.commit()
        con.close()

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = cur.fetchone()
        con.close()

        if user:
            session["user"] = username
            return redirect("/add")
        else:
            return "Invalid Username or Password"

    return render_template("login.html")


@app.route("/add", methods=["GET", "POST"])
def add_complaint():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        complaint = request.form["complaint"]

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO complaints (username, complaint, status) VALUES (?, ?, ?)",
            (session["user"], complaint, "Pending")
        )
        con.commit()
        con.close()

        return redirect("/view")

    return render_template("add_complaint.html")


@app.route("/view")
def view_complaints():
    if "user" not in session:
        return redirect("/login")

    con = get_db()
    cur = con.cursor()
    cur.execute(
        "SELECT complaint, status FROM complaints WHERE username=?",
        (session["user"],)
    )
    complaints = cur.fetchall()
    con.close()

    return render_template("view_complaints.html", data=complaints)


@app.route("/admin")
def admin():
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM complaints")
    all_complaints = cur.fetchall()
    con.close()

    return render_template("admin.html", data=all_complaints)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- RUN ----------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)