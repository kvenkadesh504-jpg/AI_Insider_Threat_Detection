import time
from flask import session
from flask_login import logout_user

_SESSION_START_KEY = "_session_start_ts"


def start_session_timer():
    session[_SESSION_START_KEY] = time.time()


def get_session_duration() -> int:
    start = session.get(_SESSION_START_KEY)
    return int(time.time() - start) if start else 0


def terminate_session():
    session.pop(_SESSION_START_KEY, None)
    logout_user()
    session.clear()
