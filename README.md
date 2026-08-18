# 🛡️ AI-Based Insider Threat Detection and Smart Recovery System

> An intelligent Flask web application that authenticates employees, profiles every login session using **User Behavior Analytics (UBA)**, scores risk in real time using a deep learning model, and automatically responds — **allow / verify (OTP) / block** — based on that risk score. High-risk logins trigger an automated **Smart Recovery** workflow: session termination, account lockdown, evidence capture, admin alerting, forensic PDF report generation, and full audit logging.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [How the Risk Engine Works](#how-the-risk-engine-works)
- [Admin Feature Pages](#admin-feature-pages)
- [Running Tests](#running-tests)
- [Default Credentials](#default-credentials)
- [Production Notes](#production-notes)

---

## 🔍 Overview

Every login attempt is profiled against a range of behavioral and contextual signals — device, browser, IP, geolocation, login time, and request patterns. A **TensorFlow-based deep learning model** converts these signals into a **0–100 risk score**, and the system's response engine acts on that score automatically, without requiring manual intervention for routine logins.

---

## ✨ Key Features

### 🔐 Authentication & Access Control
- Secure registration, login, and OTP verification using **bcrypt** and **Flask-Login**
- Role-based access separating **employee** and **administrator** capabilities

### 🧠 Behavioral Intelligence
- **User Behavior Analytics (UBA):** captures IP address, browser, OS, device fingerprint, geolocation, login time, failed login attempts, and request frequency
- **Deep Learning Risk Model:** a TensorFlow model outputs a 0–100 risk score for every login, with an automatic rule-based fallback if no trained model is available

### ⚡ Automated Response

| Risk Level | Action |
|---|---|
| 🟢 Low | Session allowed |
| 🟡 Medium | OTP verification required |
| 🔴 High | Smart Recovery triggered |

### 🗺️ Monitoring & Visualization
- **Real-Time Threat Map** — Leaflet.js with a dark CARTO basemap, plotting login locations color-coded by risk level, auto-refreshing every 10 seconds
- **Live AI Analytics Dashboard** — risk distribution and risk trend charts that auto-refresh every 8 seconds with no page reload

### 💬 AI-Powered Insights
- **Admin AI Chatbot** — a natural-language interface (powered by the OpenAI API) grounded in live database context, allowing admins to ask questions about risk scores, blocked users, and incidents directly

### 🛠️ Administration
- **Admin Dashboard** — live login monitoring, employee management (block/unblock), audit logs, and forensic PDF report downloads

### 🗄️ Data Layer
- **SQLite** by default for zero-configuration setup, with optional **MySQL** support via `.env`

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | Bootstrap 5, Chart.js, Leaflet.js |
| AI / ML | TensorFlow / Keras |
| Database | SQLAlchemy (SQLite or MySQL) |
| Reporting | ReportLab |
| Conversational AI | OpenAI API |

---

## 🚀 Getting Started

### 1. Set Up a Virtual Environment

> ⚠️ Use **Python 3.12** for TensorFlow compatibility. Python 3.14 is not supported by the pinned TensorFlow build.

```bash
python -m venv .venv
.\.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with the following:

| Variable | Description |
|---|---|
| `SECRET_KEY` | Any random string |
| `DB_ENGINE` | `sqlite` (default, zero-config) or `mysql` (requires `DB_*` values + running `mysql -u root -p < database/schema.sql`) |
| Mail settings | Optional — if left blank, OTP codes and admin alerts are logged to `logs/app.log` instead of emailed |
| `OPENAI_API_KEY` | Optional — required only for the AI Chatbot. Get one at [platform.openai.com](https://platform.openai.com/). Without it, the chatbot shows a "not configured" message |

### 3. Seed a Default Admin and Demo Employee

```bash
python -m database.seed
```

This creates two accounts — see [Default Credentials](#default-credentials) below.

### 4. Generate Dataset & Train the AI Model *(optional, recommended)*

```bash
python -m ai.generate_dataset   # creates ai/dataset.csv (synthetic demo data)
python -m ai.train_model        # trains ai/model.keras, scaler.pkl, encoders.pkl
```

> If this step is skipped, `ai/risk_score.py` automatically falls back to a **rule-based heuristic scorer**, so the application remains fully functional.

### 5. Run the Application

```bash
python run.py
```

Visit **http://localhost:5000**

---

## ⚙️ How the Risk Engine Works

```
Login Attempt
     │
     ▼
┌─────────────────────────────────────┐
│  User Behavior Analytics (UBA)      │
│  IP · Browser · OS · Geo · Time ·   │
│  Failed Attempts · Request Rate     │
└─────────────────┬───────────────────┘
                  │
                  ▼
┌─────────────────────────────────────┐
│  Feature Engineering                │
│  Encode · Cyclical Hour · Scale     │
└─────────────────┬───────────────────┘
                  │
                  ▼
┌─────────────────────────────────────┐
│  TensorFlow Deep Learning Model     │
│  Threat Probability → 0–100 Score   │
└─────────────────┬───────────────────┘
                  │
          ┌───────┼───────┐
        Low     Medium   High
          │       │        │
        Allow   OTP    Smart Recovery:
                       • Terminate Session
                       • Lock Account
                       • Capture Evidence
                       • Notify Admin
                       • Generate Forensic PDF
                       • Log Audit Entry
```

1. **`security/activity_tracker.py`** — captures IP, browser, OS, device, geolocation (city/country + lat/lon via ip-api.com), login hour, request frequency, and prior failed attempts.
2. **`ai/feature_engineering.py`** — encodes categorical variables, cyclically encodes login hour, and scales numeric features.
3. **Deep Learning Inference** — the TensorFlow model outputs a threat probability, converted into a 0–100 risk score.
4. **Response Engine** — applies configurable thresholds (set in `.env`).

---

## 🖥️ Admin Feature Pages

| Page | URL | Description |
|---|---|---|
| Dashboard | `/admin/dashboard` | Stats and live login monitoring (8s polling) |
| Users | `/admin/users` | Block/unblock employees |
| Threat Map | `/ai/threat-map` | Real-time geographic map of login events |
| AI Analytics | `/ai/analytics` | Live-updating risk distribution and trend charts |
| Forensic Reports | `/reports/evidence` | Download forensic PDF reports |
| Audit Logs | `/admin/logs` | Full action history |

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

> Tests run against an **in-memory SQLite database** (`config.TestingConfig`) — no external database required.

---

## 🔑 Default Credentials

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `Admin@123` |
| Employee | `jdoe` | `Employee@123` |

> ⚠️ **Change these credentials before any real deployment.**

---

## 🏭 Production Notes

Serve with **Gunicorn** after setting `FLASK_ENV=production`:

```bash
gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app()"
```

- Replace **ip-api.com** (free tier, rate-limited) with a paid GeoIP provider for higher-volume deployments
- Move the in-memory request-frequency tracker (`security/activity_tracker.py`) to **Redis** for multi-worker setups
- Periodically **re-train** `ai/train_model.py` on real `login_activity` data instead of the bundled synthetic dataset

---

<div align="center">
  <sub>Built with ❤️ for cybersecurity research and education purposes.</sub>
</div>
