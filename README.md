# AI-Based Insider Threat Detection and Smart Recovery System Using Deep Learning

A Flask web app that authenticates employees, profiles each login with User
Behavior Analytics (UBA), scores risk with a TensorFlow model, and responds
automatically — allow / OTP / block — based on that score. High-risk logins
trigger **Smart Recovery**: session termination, account lock, evidence
capture, admin alert, forensic PDF report, and audit logging.

## Features
- Authentication (register/login/OTP) with bcrypt + Flask-Login
- User Behavior Analytics: IP, browser, OS, device, geolocation, login time,
  failed attempts, request frequency
- TensorFlow deep learning risk model (0–100 risk score) with a rule-based
  fallback if no model is trained yet
- Intelligent Response Engine: Low → allow, Medium → OTP, High → Smart Recovery
- **Real-time Threat Map** (Leaflet + dark CARTO basemap) plotting login
  locations, colored by risk level, auto-refreshing every 10s
- **Live AI Analytics charts** (risk distribution + risk trend) that
  auto-refresh every 8s without reloading the page
- **AI Chatbot** (Admin-only): ask natural-language questions about risk
  scores, blocked users, and incidents — answered by a real LLM (OpenAI)
  grounded in live database context
- Admin Dashboard: live login monitoring, employee management (block/unblock),
  audit logs, forensic PDF report downloads
- SQLite by default (zero-config) — MySQL optional via `.env`

## Tech Stack
Python / Flask · Bootstrap 5 · Chart.js · Leaflet.js · TensorFlow/Keras ·
SQLAlchemy (SQLite or MySQL) · ReportLab · OpenAI API

## Setup

### 1. Virtual environment
Use Python 3.12 for TensorFlow compatibility. Python 3.14 is not supported by the pinned TensorFlow build.
```bash
python -m venv .venv
.\.venv\Scripts\activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
```
Edit `.env`:
- `SECRET_KEY` — set to any random string
- `DB_ENGINE=sqlite` (default, zero-config) or `mysql` (fill in `DB_*` values
  and run `mysql -u root -p < database/schema.sql` first)
- Mail settings are optional — if left blank, OTP codes and admin alerts are
  logged to `logs/app.log` instead of emailed
- `OPENAI_API_KEY` — required only if you want the AI Chatbot to work; get
  one from https://platform.openai.com. Without it, the chatbot page still
  loads but returns a clear "not configured" message instead of crashing

### 3. Seed a default admin + demo employee
```bash
python -m database.seed
```
Creates: `admin / Admin@123` and `jdoe / Employee@123`

### 4. Generate dataset & train the AI model (optional but recommended)
```bash
python -m ai.generate_dataset   # creates ai/dataset.csv (synthetic demo data)
python -m ai.train_model        # trains ai/model.keras, scaler.pkl, encoders.pkl
```
If skipped, `ai/risk_score.py` automatically falls back to a rule-based
heuristic scorer so the app still works.

### 5. Run
```bash
python run.py
```
Visit http://localhost:5000

## How the Risk Engine Works
1. **UBA** (`security/activity_tracker.py`) captures IP, browser, OS, device,
   geolocation (city/country + lat/lon via ip-api.com), login hour, request
   frequency, and prior failed attempts.
2. **Feature Engineering** (`ai/feature_engineering.py`) encodes categoricals,
   cyclically encodes login hour, and scales numeric features.
3. **TensorFlow model** outputs a threat probability → converted to a 0–100
   risk score.
4. **Response Engine** (thresholds in `.env`):
   - Low → allow
   - Medium → OTP email verification (`security/otp.py`)
   - High → **Smart Recovery** (`security/recovery.py`): terminate session →
     lock account → save evidence → notify admin → generate forensic PDF →
     restore system state → audit log entry

## Admin-only Feature Pages
| Page | URL | Description |
|---|---|---|
| Dashboard | `/admin/dashboard` | Stats + live login monitoring (8s polling) |
| Users | `/admin/users` | Block/unblock employees |
| Threat Map | `/ai/threat-map` | Real-time geographic map of login events |
| AI Analytics | `/ai/analytics` | Live-updating risk distribution + trend charts |
| AI Chatbot | `/chatbot/` | Ask questions about system security state |
| Reports | `/reports/evidence` | Download forensic PDF reports |
| Audit Logs | `/admin/logs` | Full action history |

## Running Tests
```bash
pytest tests/ -v
```
Uses an in-memory SQLite DB (`config.TestingConfig`) — no external DB needed.

## Default Login Credentials (after seeding)
| Role | Username | Password |
|---|---|---|
| Admin | admin | Admin@123 |
| Employee | jdoe | Employee@123 |

**Change these before any real deployment.**

## Production Notes
- Set `FLASK_ENV=production`, run behind gunicorn:
  `gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app()"`
- Replace ip-api.com (free, rate-limited) with a paid GeoIP provider for
  higher volume
- Move the in-memory request-frequency tracker
  (`security/activity_tracker.py`) to Redis for multi-worker deployments
- Re-train `ai/train_model.py` periodically on real `login_activity` data
  instead of the bundled synthetic dataset
