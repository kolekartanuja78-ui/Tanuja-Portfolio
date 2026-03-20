"""
Tanuja Kolekar - Portfolio Backend
Flask application with:
  - Contact form (POST /api/contact)
  - Visitor counter (GET/POST /api/visitors)
  - Message inbox (GET /api/messages) [admin-protected]
  - Admin dashboard (GET /admin)
  - SQLite database (auto-created)
"""

from flask import Flask, request, jsonify, render_template, send_from_directory, redirect, url_for, session
from flask_cors import CORS
import sqlite3
import os
import re
from datetime import datetime
from functools import wraps

# ─── App Setup ────────────────────────────────────────────────────────────────

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "tanuja_portfolio_secret_2026"   # Change in production!
CORS(app)

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "portfolio.db")
ADMIN_PASSWORD = "admin2026"  # Change before deploying!

# ─── Database ─────────────────────────────────────────────────────────────────

def get_db():
    """Open a SQLite connection with row_factory so results are dict-like."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't already exist."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT    NOT NULL,
            email     TEXT    NOT NULL,
            subject   TEXT,
            message   TEXT    NOT NULL,
            ip        TEXT,
            created_at TEXT   NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS visitors (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            ip        TEXT,
            user_agent TEXT,
            page      TEXT    DEFAULT '/',
            visited_at TEXT   NOT NULL
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Database initialised at", DB_PATH)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def is_valid_email(email: str) -> bool:
    return bool(re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", email))


def require_admin(f):
    """Decorator – redirects to /admin/login if not logged in."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated


def get_visitor_count():
    conn = get_db()
    count = conn.execute("SELECT COUNT(*) FROM visitors").fetchone()[0]
    conn.close()
    return count


def get_message_count():
    conn = get_db()
    count = conn.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
    conn.close()
    return count


# ─── Portfolio Routes ──────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main portfolio page and log the visit."""
    ip = request.remote_addr
    ua = request.user_agent.string
    conn = get_db()
    conn.execute(
        "INSERT INTO visitors (ip, user_agent, page, visited_at) VALUES (?,?,?,?)",
        (ip, ua, "/", datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()
    return render_template("index.html")


# ─── API Routes ───────────────────────────────────────────────────────────────

@app.route("/api/contact", methods=["POST"])
def contact():
    """
    Receive contact form submission.
    Expected JSON body: { name, email, subject, message }
    """
    data = request.get_json(silent=True) or request.form

    name    = (data.get("name") or "").strip()
    email   = (data.get("email") or "").strip()
    subject = (data.get("subject") or "").strip()
    message = (data.get("message") or "").strip()

    # ── Validation
    errors = {}
    if not name or len(name) < 2:
        errors["name"] = "Name must be at least 2 characters."
    if not email or not is_valid_email(email):
        errors["email"] = "Please enter a valid email address."
    if not message or len(message) < 10:
        errors["message"] = "Message must be at least 10 characters."

    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    # ── Save to DB
    ip = request.remote_addr
    conn = get_db()
    conn.execute(
        "INSERT INTO contacts (name, email, subject, message, ip, created_at) VALUES (?,?,?,?,?,?)",
        (name, email, subject, message, ip, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()

    print(f"[CONTACT] New message from {name} <{email}> — {subject}")
    return jsonify({"success": True, "message": f"Thanks {name}! I'll get back to you soon."}), 201


@app.route("/api/visitors", methods=["GET"])
def visitor_stats():
    """Return total unique visitor count and today's count."""
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) FROM visitors").fetchone()[0]
    today = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE visited_at LIKE ?",
        (datetime.utcnow().strftime("%Y-%m-%d") + "%",)
    ).fetchone()[0]
    conn.close()
    return jsonify({"total": total, "today": today})


# ─── Admin Routes ─────────────────────────────────────────────────────────────

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        pwd = request.form.get("password", "")
        if pwd == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        error = "Incorrect password."

    # Minimal inline login page (same dark theme)
    return f"""<!DOCTYPE html>
<html><head><title>Admin Login</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono&display=swap" rel="stylesheet">
<style>
  body{{background:#040a0f;color:#e2f0f5;font-family:'Space Mono',monospace;
       display:flex;align-items:center;justify-content:center;min-height:100vh;}}
  .box{{background:#0a1a22;border:1px solid rgba(0,255,231,.15);padding:40px 48px;text-align:center;}}
  h2{{color:#00ffe7;margin-bottom:24px;font-size:1.1rem;letter-spacing:.1em;}}
  input{{background:#040a0f;border:1px solid rgba(0,255,231,.2);color:#e2f0f5;
         padding:12px 18px;font-family:inherit;font-size:.85rem;width:100%;margin-bottom:16px;}}
  button{{background:#00ffe7;color:#040a0f;border:none;padding:12px 32px;
          font-family:inherit;font-size:.85rem;letter-spacing:.1em;cursor:pointer;width:100%;}}
  .err{{color:#ff3e6c;font-size:.75rem;margin-bottom:12px;}}
</style></head><body>
<div class="box">
  <h2>ADMIN LOGIN</h2>
  {"<p class='err'>"+error+"</p>" if error else ""}
  <form method="POST">
    <input type="password" name="password" placeholder="Enter admin password" autofocus>
    <button type="submit">ACCESS DASHBOARD</button>
  </form>
</div></body></html>"""


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("admin_login"))


@app.route("/admin")
@require_admin
def admin_dashboard():
    """Admin dashboard — shows visitor stats and all contact messages."""
    conn = get_db()
    messages = conn.execute(
        "SELECT * FROM contacts ORDER BY created_at DESC"
    ).fetchall()
    total_visitors = conn.execute("SELECT COUNT(*) FROM visitors").fetchone()[0]
    today_visitors = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE visited_at LIKE ?",
        (datetime.utcnow().strftime("%Y-%m-%d") + "%",)
    ).fetchone()[0]
    conn.close()

    rows_html = ""
    for m in messages:
        rows_html += f"""
        <tr>
          <td>#{m['id']}</td>
          <td>{m['name']}</td>
          <td><a href="mailto:{m['email']}" style="color:#00ffe7">{m['email']}</a></td>
          <td>{m['subject'] or '—'}</td>
          <td style="max-width:300px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{m['message']}</td>
          <td>{m['created_at'][:16]}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html><head><title>Admin Dashboard — Tanuja Portfolio</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@700;800&display=swap" rel="stylesheet">
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:#040a0f;color:#e2f0f5;font-family:'Syne',sans-serif;padding:40px;}}
  header{{display:flex;justify-content:space-between;align-items:center;margin-bottom:40px;}}
  header h1{{font-size:1.8rem;font-weight:800;}}
  header h1 span{{color:#00ffe7;}}
  a.logout{{font-family:'Space Mono',monospace;font-size:.72rem;color:#ff3e6c;text-decoration:none;
             border:1px solid rgba(255,62,108,.3);padding:8px 20px;}}
  .stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:40px;}}
  .stat{{background:#0a1a22;border:1px solid rgba(0,255,231,.12);padding:24px;}}
  .stat-n{{font-size:2rem;font-weight:800;color:#00ffe7;}}
  .stat-l{{font-family:'Space Mono',monospace;font-size:.65rem;color:#4a7a8a;letter-spacing:.1em;text-transform:uppercase;margin-top:4px;}}
  h2{{font-size:1.2rem;font-weight:700;margin-bottom:20px;color:#e2f0f5;}}
  table{{width:100%;border-collapse:collapse;font-family:'Space Mono',monospace;font-size:.75rem;}}
  th{{background:#071218;color:#4a7a8a;letter-spacing:.1em;text-transform:uppercase;
      padding:12px 16px;text-align:left;border-bottom:1px solid rgba(0,255,231,.1);}}
  td{{padding:14px 16px;border-bottom:1px solid rgba(0,255,231,.06);color:rgba(226,240,245,.75);vertical-align:top;}}
  tr:hover td{{background:rgba(0,255,231,.03);}}
  .empty{{text-align:center;padding:60px;font-family:'Space Mono',monospace;color:#4a7a8a;font-size:.8rem;}}
</style></head>
<body>
<header>
  <h1>Admin <span>Dashboard</span></h1>
  <a class="logout" href="/admin/logout">LOGOUT</a>
</header>
<div class="stats">
  <div class="stat"><div class="stat-n">{total_visitors}</div><div class="stat-l">Total Visitors</div></div>
  <div class="stat"><div class="stat-n">{today_visitors}</div><div class="stat-l">Visitors Today</div></div>
  <div class="stat"><div class="stat-n">{len(messages)}</div><div class="stat-l">Messages</div></div>
  <div class="stat"><div class="stat-n">{'Active' if len(messages) > 0 else 'Quiet'}</div><div class="stat-l">Status</div></div>
</div>
<h2>Contact Messages</h2>
{"<table><thead><tr><th>#</th><th>Name</th><th>Email</th><th>Subject</th><th>Message</th><th>Received</th></tr></thead><tbody>" + rows_html + "</tbody></table>"
 if messages else "<div class='empty'>No messages yet. Share your portfolio link!</div>"}
</body></html>"""


@app.route("/api/messages", methods=["GET"])
@require_admin
def api_messages():
    """JSON endpoint — returns all contact messages (admin only)."""
    conn = get_db()
    rows = conn.execute("SELECT * FROM contacts ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    print("=" * 50)
    print("  Tanuja Kolekar — Portfolio Backend")
    print("  Running at http://127.0.0.1:5000")
    print("  Admin panel: http://127.0.0.1:5000/admin")
    print("=" * 50)
    app.run(debug=True, host="0.0.0.0", port=5000)