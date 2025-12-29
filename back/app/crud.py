from datetime import datetime

from app.models import Account, AccountCreate, RefreshTokenDB, Profile, Message
from app.core.security import verify_password, get_password_hash

from sqlmodel import Session, select
from sqlalchemy.orm import selectinload


#==== ACCOUNT CRUD =====

def get_account_by_email(session: Session, email: str) -> Account | None:
    statement = select(Account).where(Account.email == email)
    session_account = session.exec(statement).first()
    return session_account


def get_account_by_username(session: Session, username: str) -> Account | None:
    statement = select(Account).where(Account.username == username)
    session_account = session.exec(statement).first()
    return session_account


def get_account_by_id(session: Session, id: int) -> Account | None:
    statement = select(Account).where(Account.id == id)
    session_account = session.exec(statement).first()
    return session_account


def create_account(session: Session, account_create: AccountCreate) -> Account | None:
    account = Account.model_validate(account_create, update={"hashed_password": get_password_hash(account_create.password)})
    session.add(account)
    session.commit()
    session.refresh(account)

    profile = Profile(account_id=account.id)
    session.add(profile)
    session.commit()
    session.refresh(profile)
    return account


def update_account(session: Session, account: Account, account_data: dict) -> Account:
    account.sqlmodel_update(account_data)
    session.add(account)
    session.commit()
    session.refresh(account)
    return account


def authenticate_account(session: Session, email: str, password: str) -> Account | bool:
    db_account = get_account_by_email(session=session, email=email)
    if not db_account:
        return False
    if not verify_password(password, db_account.hashed_password):
        return False
    return db_account


# ===== PROFILE CRUD =====

def get_profile_by_account_id(session: Session, account_id: int) -> Profile | None:
    statement = select(Profile).where(Profile.account_id == account_id).options(
        selectinload(Profile.account)  # ← Charge account immédiatement
    )
    return session.exec(statement).first()


def get_profile_by_username(session: Session, username: str) -> Profile | None:
    statement = select(Profile).join(Account).where(Account.username == username).options(
        selectinload(Profile.account)  # ← Charge account immédiatement
    )
    return session.exec(statement).first()


def update_profile(session: Session, profile: Profile, profile_data: dict) -> Profile:
    profile.sqlmodel_update(profile_data)
    session.add(profile)
    session.commit()
    session.refresh(profile)
    return profile


# ===== REFRESH TOKEN CRUD =====

def store_refresh_token(session: Session, token: str, account_id: int, expire_at: datetime) -> RefreshTokenDB:
    db_token = RefreshTokenDB(token=token, account_id=account_id, expired_at=expire_at)
    session.add(db_token)
    session.commit()
    session.refresh(db_token)
    return db_token


def get_refresh_token(session: Session, token: str) -> RefreshTokenDB | None:
    statement = select(RefreshTokenDB).where(
        RefreshTokenDB.token == token,
        RefreshTokenDB.revoked == False
    )
    return session.exec(statement).first()


def revoke_all_account_tokens(session: Session, account_id: int) -> int:
    statement = select(RefreshTokenDB).where(
        RefreshTokenDB.account_id == account_id,
        RefreshTokenDB.revoked == False
    )
    tokens = session.exec(statement).all()
    for token in tokens:
        token.revoked = True
        session.add(token)
    session.commit()
    return len(tokens)


# ===== MESSAGE CRUD =====

def get_message_by_id(session: Session, message_id: int) -> Message | None:
    statement = select(Message).where(Message.id == message_id)
    return session.exec(statement).first()


def get_messages_between_accounts(session: Session, from_id: int, to_id: int) -> list[Message]:
    statement = select(Message).where(
        ((Message.from_id == from_id) & (Message.to_id == to_id)) |
        ((Message.from_id == to_id) & (Message.to_id == from_id))
    ).order_by(Message.sent_at)  # Optionnel : tri chronologique
    return session.exec(statement).all()


def create_message(session: Session, message: Message) -> Message:
    session.add(message)
    session.commit()
    session.refresh(message)
    return message


def delete_message(session: Session, message_id: int) -> bool:
    statement = select(Message).where(Message.id == message_id)
    message = session.exec(statement).first()
    if message:
        if message.status != "deleted":
            message.sqlmodel_update({"status": "deleted", "content": "message deleted"})
            session.add(message)
            session.commit()
            return True
    return False
