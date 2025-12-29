from datetime import datetime, timezone, timedelta
from enum import Enum
import re

from pydantic import BaseModel, EmailStr, field_validator
from sqlmodel import SQLModel, Field, Relationship


# ===== ACCOUNT MODELS =====

class AccountBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    username: str = Field(unique=True, index=True, min_length=3, max_length=255)
    is_active: bool = True

    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        v = v.lower()

        if not re.match(r'^[a-z0-9]+$', v):
            raise ValueError('Username must contain only letters and numbers')

        reserved_usernames = {'me', 'admin', 'root', 'api', 'system'}
        if v.lower() in reserved_usernames:
            raise ValueError(f'Username "{v}" is reserved and cannot be used')
        return v


class AccountCreate(AccountBase):
    password: str = Field(min_length=8, max_length=128)


class AccountUpdateMe(SQLModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    username: str | None = Field(default=None, min_length=3, max_length=255)

    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        v = v.lower()

        if not re.match(r'^[a-z0-9]+$', v):
            raise ValueError('Username must contain only letters and numbers')

        reserved_usernames = {'me', 'admin', 'root', 'api', 'system'}
        if v.lower() in reserved_usernames:
            raise ValueError(f'Username "{v}" is reserved and cannot be used')
        return v


class AccountUpdatePassword(SQLModel):
    old_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class Account(AccountBase, table=True):
    __tablename__ = "accounts"

    id: int | None = Field(default=None, primary_key=True) # Auto-incrementing integer ID
    registered_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    hashed_password: str


class AccountPublic(AccountBase):
    id: int
    registered_at: datetime


class AccountMinimal(SQLModel):
    id: int
    username: str


# ===== PROFILE MODELS =====

class GenderEnum(str, Enum):
    MALE = "male"
    FEMALE = "female"
    NON_BINARY = "non_binary"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class ProfileBase(SQLModel):
    age: int | None = Field(default=None, ge=13, le=120)
    gender: GenderEnum | None = Field(default=None)
    zip_code: str | None = Field(default=None, max_length=10)
    city: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=100)
    bio: str | None = Field(default=None, max_length=500)


class Profile(ProfileBase, table=True):
    __tablename__ = "profiles"
    
    account_id: int = Field(foreign_key="accounts.id", primary_key=True, unique=True, index=True)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    
    account: Account = Relationship()


class ProfilePublic(ProfileBase):
    account_id: int
    account: AccountMinimal 


class ProfileUpdateMe(SQLModel):
    age: int | None = Field(default=None, ge=13, le=120)
    gender: GenderEnum | None = None
    zip_code: str | None = None
    city: str | None = None
    country: str | None = None
    bio: str | None = Field(default=None, max_length=500)
 

# ===== TOKEN MODELS =====

class AccessToken(BaseModel):
    access_token: str
    token_type: str = "bearer"


class Tokens(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer" # Pour l'access_token uniquement


class TokenPayload(SQLModel):
    sub: str | None = None


class RefreshTokenCreate(BaseModel):
    refresh_token: str
    account_id: int


class RefreshTokenDB(SQLModel, table=True):
    __tablename__ = "refresh_tokens"
    
    id: int | None = Field(default=None, primary_key=True)
    token: str = Field(unique=True, index=True)
    account_id: int = Field(foreign_key="accounts.id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    expired_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc) + timedelta(days=30))
    revoked: bool = Field(default=False)


# ===== MESSAGE MODELS =====

class MessageBase(SQLModel):
    content: str = Field(max_length=2000)


class Message(MessageBase, table=True):
    __tablename__ = "messages"
    
    id: int | None = Field(default=None, primary_key=True)
    from_id: int = Field(foreign_key="accounts.id")
    to_id: int = Field(foreign_key="accounts.id")
    sent_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    status: str = Field(default="sent")


class MessageCreate(MessageBase):
    to_id: int
