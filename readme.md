# Tanuja Kolekar — Portfolio Website
### Flask (Python) + SQLite Backend

---

## Project Structure

```
portfolio/
├── app.py                  # Flask backend (all routes + DB logic)
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── data/
│   └── portfolio.db        # SQLite DB (auto-created on first run)
└── templates/
    └── index.html          # Portfolio frontend (served by Flask)
```

---

## Features

| Feature | Description |
|---|---|
| Portfolio Page | Served at `/` with visitor logging |
| Contact Form | POST `/api/contact` — validates & saves to SQLite |
| Visitor Counter | GET `/api/visitors` — live count shown on page |
| Admin Dashboard | `/admin` — view all messages & stats (password protected) |
| Admin API | GET `/api/messages` — JSON list of all messages |

---

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the server
```bash
python app.py
```

The server starts at **http://127.0.0.1:5000**

### 3. Open your portfolio
- Portfolio → http://127.0.0.1:5000
- Admin panel → http://127.0.0.1:5000/admin
  - Default password: `admin2026`

---

## API Reference

### POST /api/contact
Submit a contact form message.

**Request body (JSON):**
```json
{
  "name": "Priya Sharma",
  "email": "priya@example.com",
  "subject": "Collaboration idea",
  "message": "Hi Tanuja, I loved your project!"
}
```

**Response (success):**
```json
{ "success": true, "message": "Thanks Priya! I'll get back to you soon." }
```

**Response (validation error):**
```json
{ "success": false, "errors": { "email": "Please enter a valid email address." } }
```

---

### GET /api/visitors
Returns visitor count stats.

```json
{ "total": 142, "today": 8 }
```

---

## Before Deploying

1. Change `app.secret_key` in `app.py` to a long random string
2. Change `ADMIN_PASSWORD` to a strong password
3. Set `debug=False` in `app.run()`
4. Consider using environment variables for secrets:
   ```python
   import os
   ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "changeme")
   app.secret_key  = os.environ.get("SECRET_KEY", "changeme")
   ```

---

Built with ❤️ by **Tanuja Kolekar** · 2026