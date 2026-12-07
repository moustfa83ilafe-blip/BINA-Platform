from datetime import datetime, timedelta, timezone
from typing import Any
import jwt
from pwdlib import PasswordHash
from app.config import settings
_password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    if len(password) < 10: raise ValueError("Password must contain at least 10 characters")
    return _password_hash.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    try: return _password_hash.verify(password, password_hash)
    except Exception: return False

def create_access_token(subject: str, organization_id: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {"sub": subject, "org": organization_id, "role": role, "exp": now + timedelta(minutes=settings.access_token_expire_minutes), "iat": now}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

def decode_access_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm], options={"require": ["exp", "sub", "org", "role"]})
