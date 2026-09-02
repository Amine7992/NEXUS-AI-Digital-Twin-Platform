"""Password hashing and JWT issuance/verification.

The JWT secret (`SECRET_KEY`) is also shared with the frontend's Next.js
middleware (as `AUTH_SECRET`) so protected routes can be gated at the edge
without a round trip to this API — see frontend/middleware.ts. Keep the two
values identical.
"""
import uuid
from datetime import UTC, datetime, timedelta

import bcrypt
from jose import JWTError, jwt

from app.core.config import get_settings
from app.models.user import UserRole

settings = get_settings()

# passlib (the traditional choice here) is unmaintained and incompatible
# with bcrypt>=4.1's stricter API, so we call the actively-maintained
# `bcrypt` package directly instead of going through it.
_BCRYPT_MAX_BYTES = 72


def hash_password(password: str) -> str:
    truncated = password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
    return bcrypt.hashpw(truncated, bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    truncated = plain_password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
    return bcrypt.checkpw(truncated, hashed_password.encode("utf-8"))


def create_access_token(*, user_id: uuid.UUID, organization_id: uuid.UUID, role: UserRole) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": str(user_id),
        "org": str(organization_id),
        "role": role.value,
        "exp": expire,
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError:
        return None
