"""Small password-based account helpers for the prototype."""

import base64
import hashlib
import hmac
import re
import secrets
import sqlite3

from src.database import connect

HASH_NAME = "pbkdf2_sha256"
HASH_ITERATIONS = 600_000


def _hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, HASH_ITERATIONS)
    return "$".join(
        [HASH_NAME, str(HASH_ITERATIONS), base64.urlsafe_b64encode(salt).decode(),
         base64.urlsafe_b64encode(digest).decode()]
    )


def _verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, rounds, salt_text, expected_text = encoded.split("$", 3)
        if algorithm != HASH_NAME:
            return False
        salt = base64.urlsafe_b64decode(salt_text.encode())
        expected = base64.urlsafe_b64decode(expected_text.encode())
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(rounds))
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def register_user(name: str, email: str, password: str) -> tuple[bool, str]:
    name = name.strip()
    email = email.strip().lower()
    if not name:
        return False, "Please enter your name."
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        return False, "Enter a valid email address."
    if len(password) < 10:
        return False, "Use a password with at least 10 characters."
    if len(password) > 128:
        return False, "Password must be 128 characters or fewer."
    try:
        with connect() as conn:
            cursor = conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, _hash_password(password)),
            )
            user_id = cursor.lastrowid
    except sqlite3.IntegrityError as exc:
        if "users.email" in str(exc):
            return False, "An account with that email already exists. Please log in."
        raise
    return True, f"Account created for {name}."


def authenticate_user(email: str, password: str) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
    if row and _verify_password(password, row["password_hash"]):
        return {"id": row["id"], "name": row["name"], "email": row["email"], "guest": False}
    return None
