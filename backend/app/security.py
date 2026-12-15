"""Password checks, JWT tokens and the current-doctor dependency."""

from datetime import UTC, datetime, timedelta
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Doctor

JWT_ALGORITHM = "HS256"

# Checked when the username does not exist, so both failure paths take
# about the same time and do not reveal which part was wrong.
_DUMMY_HASH = bcrypt.hashpw(b"not-a-real-password", bcrypt.gensalt(rounds=12))

# auto_error=False: get_current_doctor raises its own 401 messages.
_bearer = HTTPBearer(auto_error=False)


def verify_password(password: str, password_hash: str | None) -> bool:
    """Check a password against a bcrypt hash. Pass None for an unknown user."""
    raw = password.encode("utf-8")
    # bcrypt raises on inputs over 72 bytes; treat them as a wrong password.
    if password_hash is None or len(raw) > 72:
        bcrypt.checkpw(b"x", _DUMMY_HASH)  # same cost as a real check
        return False
    return bcrypt.checkpw(raw, password_hash.encode("utf-8"))


def create_access_token(doctor: Doctor) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(doctor.id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=JWT_ALGORITHM)


def _unauthorized(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_doctor(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    db: Annotated[Session, Depends(get_db)],
) -> Doctor:
    """Resolve the doctor from `Authorization: Bearer <token>`, or 401."""
    if credentials is None:  # header missing or not a Bearer token
        raise _unauthorized("Not authenticated. Please log in.")
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt_secret,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
        doctor_id = int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise _unauthorized("Your session has expired. Please log in again.") from None
    except (jwt.InvalidTokenError, ValueError):
        raise _unauthorized("Invalid authentication token. Please log in again.") from None

    doctor = db.get(Doctor, doctor_id)
    if doctor is None:
        raise _unauthorized("Invalid authentication token. Please log in again.")
    return doctor


CurrentDoctor = Annotated[Doctor, Depends(get_current_doctor)]
