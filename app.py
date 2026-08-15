import os
from flask import Flask, render_template

from config import config_map
from database.db import db, bcrypt, login_manager, ensure_schema
from utils.logger import setup_logging


def create_app(env: str = None):
    env = env or os.getenv("FLASK_ENV", "development")
    app = Flask(__name__)
    app.config.from_object(config_map.get(env, config_map["default"]))

    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    setup_logging(app)

    with app.app_context():
        ensure_schema(db.engine)

    from routes.auth import auth_bp
    from routes.employee import employee_bp
    from routes.admin import admin_bp
    from routes.ai import ai_bp
    from routes.reports import reports_bp
    from routes.api import api_bp
    from routes.chatbot import chatbot_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(employee_bp, url_prefix="/employee")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(ai_bp, url_prefix="/ai")
    app.register_blueprint(reports_bp, url_prefix="/reports")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(chatbot_bp, url_prefix="/chatbot")

    from database.models import User  # noqa: F401

    @app.after_request
    def bypass_tunnel_reminder(response):
        response.headers["Bypass-Tunnel-Reminder"] = "true"
        response.headers["bypass-tunnel-reminder"] = "true"
        return response

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
