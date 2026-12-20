import os
from datetime import datetime, timedelta
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

_ph = PasswordHasher()  # Argon2id (NFR-14)
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret")

COMMON_PASSWORDS = {"password", "password123", "12345678", "qwerty123", "iloveyou"}


def check_password_rules(pw: str):
    """SREE-1 / FR-02: at least 8 chars, refuse common passwords."""
    if len(pw) < 8:
        return "Password must be at least 8 characters."
    if pw.lower() in COMMON_PASSWORDS:
        return "This password is too common."
    return None


def hash_password(pw: str) -> str:
    return _ph.hash(pw)


def verify_password(pw: str, hashed: str) -> bool:
    try:
        return _ph.verify(hashed, pw)
    except VerifyMismatchError:
        return False


def make_token(user_id: int) -> str:
    exp = datetime.utcnow() + timedelta(hours=12)
    return jwt.encode({"sub": str(user_id), "exp": exp}, JWT_SECRET, algorithm="HS256")
