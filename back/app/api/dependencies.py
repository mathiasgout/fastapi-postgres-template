from app.core.security import verify_access_token
from app import crud
from app.models import Account, Profile
from app.core.database import engine

from typing import Annotated

from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from sqlmodel import Session


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_session():
    with Session(engine) as session:
        yield session


def get_current_account(session: Session = Depends(get_session), access_token: str = Depends(oauth2_scheme)):
    account_id = verify_access_token(access_token)
    account = crud.get_account_by_id(session=session, id=account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    if not account.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive account")
    return account


def get_current_active_account(current_account: Account = Depends(get_current_account)):
    if not current_account.is_active:
        raise HTTPException(status_code=400, detail="Inactive account")
    return current_account


def get_current_profile(session: Session = Depends(get_session), access_token: str = Depends(oauth2_scheme)) -> Profile:
    account_id = verify_access_token(access_token)
    profile = crud.get_profile_by_account_id(session=session, account_id=account_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="User profile not found. Please create your profile first."
        )
    return profile


def require_auth(access_token: str = Depends(oauth2_scheme)) -> None:
    verify_access_token(access_token)


SessionDependency = Annotated[Session, Depends(get_session)]
