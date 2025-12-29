from app.core.config import settings
from app.models import TokenPayload
from fastapi import HTTPException, status

from typing import Any
import uuid
from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError
from pwdlib import PasswordHash


password_hash = PasswordHash.recommended()


def create_access_token(subject: str | Any) -> str:
    to_encode = {"exp": datetime.now(timezone.utc) + timedelta(seconds=settings.ACCESS_EXPIRE), "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, settings.ACCESS_SECRET, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token() -> str:
    refresh_token = uuid.uuid4().hex
    return refresh_token


def verify_access_token(access_token: str) -> int:
    try:
        payload =  jwt.decode(access_token, settings.ACCESS_SECRET, algorithms=[settings.ALGORITHM])
        token_data = TokenPayload(**payload)
        return int(token_data.sub)
    except (InvalidTokenError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return password_hash.hash(password)
