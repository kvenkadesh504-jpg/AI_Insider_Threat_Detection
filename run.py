"""
Entry point for running the app in development.
    python run.py
For production, use gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app()"
"""
from app import create_app
from database.db import db, ensure_schema

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        ensure_schema(db.engine)
        db.create_all()
    app.run(host="0.0.0.0", port=5000, debug=True)
