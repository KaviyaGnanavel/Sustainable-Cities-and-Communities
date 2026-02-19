from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "supersecretkey"

DATABASE = "complaints.db"

# -----------------------------
# DATABASE CONNECTION
# -----------------------------
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# -----------------------------
# CREATE TABLE
# -----------------------------
def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            issue TEXT,
            description TEXT,
            is_seen INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

create_table()

# -----------------------------
# HOME PAGE
# -----------------------------
@app.route('/')
def home():
    return render_template("index.html")

# -----------------------------
# SUBMIT COMPLAINT
# -----------------------------
@app.route('/submit', methods=['POST'])
def submit():
    name = request.form.get('name')
    email = request.form.get('email')
    issue = request.form.get('issue')
    description = request.form.get('description')

    if not name or not email or not issue or not description:
        return "Form data missing!"

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO complaints (name, email, issue, description) VALUES (?, ?, ?, ?)",
        (name, email, issue, description)
    )
    conn.commit()
    conn.close()

    return redirect(url_for('home'))
# -----------------------------
# ADMIN LOGIN
# -----------------------------
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "admin123":
            session['admin'] = True
            return redirect(url_for('dashboard'))
        else:
            return "Invalid Credentials"

    return render_template("admin_login.html")

# -----------------------------
# ADMIN DASHBOARD
# -----------------------------
@app.route('/dashboard')
def dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()

    complaints = conn.execute("SELECT * FROM complaints").fetchall()
    unseen_count = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE is_seen = 0"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        complaints=complaints,
        unseen_count=unseen_count
    )

# -----------------------------
# MARK AS SEEN
# -----------------------------
@app.route('/mark_seen/<int:id>')
def mark_seen(id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    conn.execute("UPDATE complaints SET is_seen = 1 WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for('dashboard'))

# -----------------------------
# LOGOUT
# -----------------------------
@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('home'))

# -----------------------------
# RUN APP
# -----------------------------
if __name__ == '__main__':

    app.run(debug=True)
import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
