import re

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_.]{3,30}$")


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email or ""))


def is_valid_username(username: str) -> bool:
    return bool(USERNAME_REGEX.match(username or ""))


def is_strong_password(password: str) -> bool:
    if not password or len(password) < 8:
        return False
    checks = [
        re.search(r"[A-Z]", password),
        re.search(r"[a-z]", password),
        re.search(r"\d", password),
        re.search(r"[^\w\s]", password),
    ]
    return all(checks)


def password_strength_message() -> str:
    return "Password must be 8+ characters and include upper, lower, digit and symbol."
