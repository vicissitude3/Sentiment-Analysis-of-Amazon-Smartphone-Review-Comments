import base64
import hashlib
import hmac
import secrets
from datetime import UTC, datetime

from app.core.config import settings


PBKDF2_ITERATIONS = 120_000


def hash_password(password: str, salt: str | None = None) -> str:
    password_salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        password_salt.encode("utf-8"),
        PBKDF2_ITERATIONS,
    )
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${password_salt}${base64.b64encode(digest).decode('utf-8')}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations, salt, digest = stored_hash.split("$", 3)
    except ValueError:
        return False

    if algorithm != "pbkdf2_sha256":
        return False

    expected_hash = hash_password(password, salt=salt)
    expected_parts = expected_hash.split("$", 3)
    if len(expected_parts) != 4:
        return False

    _, expected_iterations, expected_salt, expected_digest = expected_parts
    if expected_iterations != iterations or expected_salt != salt:
        return False
    return hmac.compare_digest(expected_digest, digest)


def generate_access_token(user_id: int, username: str) -> str:
    issued_at = int(datetime.now(UTC).timestamp())
    payload = f"{user_id}:{username}:{issued_at}"
    signature = hmac.new(
        settings.app_secret_key.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    token = f"{payload}:{signature}"
    return base64.urlsafe_b64encode(token.encode("utf-8")).decode("utf-8")


def decode_access_token(token: str) -> tuple[int, str] | None:
    try:
        raw_token = base64.urlsafe_b64decode(token.encode("utf-8")).decode("utf-8")
        user_id, username, issued_at, signature = raw_token.split(":", 3)
    except Exception:
        return None

    payload = f"{user_id}:{username}:{issued_at}"
    expected_signature = hmac.new(
        settings.app_secret_key.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(signature, expected_signature):
        return None

    try:
        return int(user_id), username
    except ValueError:
        return None
