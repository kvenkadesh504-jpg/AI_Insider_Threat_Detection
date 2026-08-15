import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logging(app):
    os.makedirs(app.config["LOG_DIR"], exist_ok=True)
    formatter = logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")

    app_handler = RotatingFileHandler(
        os.path.join(app.config["LOG_DIR"], "app.log"), maxBytes=2_000_000, backupCount=5
    )
    app_handler.setFormatter(formatter)
    app_handler.setLevel(logging.INFO)
    app.logger.addHandler(app_handler)
    app.logger.setLevel(logging.INFO)

    attack_logger = logging.getLogger("attack")
    attack_handler = RotatingFileHandler(
        os.path.join(app.config["LOG_DIR"], "attack.log"), maxBytes=2_000_000, backupCount=5
    )
    attack_handler.setFormatter(formatter)
    attack_logger.addHandler(attack_handler)
    attack_logger.setLevel(logging.WARNING)

    audit_logger = logging.getLogger("audit")
    audit_handler = RotatingFileHandler(
        os.path.join(app.config["LOG_DIR"], "audit.log"), maxBytes=2_000_000, backupCount=5
    )
    audit_handler.setFormatter(formatter)
    audit_logger.addHandler(audit_handler)
    audit_logger.setLevel(logging.INFO)

    return app
