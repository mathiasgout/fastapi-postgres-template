from app.models import Tokens, AccessToken, AccountPublic, AccountCreate, RefreshTokenCreate
from app import crud
from app.core.security import create_access_token, create_refresh_token
from app.api.dependencies import SessionDependency
from app.core.config import settings

from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm


router = APIRouter(
    tags=["login"],
    responses={404: {"detail": "Not found"}},
)


@router.post("/login", response_model=Tokens)
def login(session: SessionDependency, form_data: OAuth2PasswordRequestForm = Depends()) -> Tokens:

    account = crud.authenticate_account(session=session, email=form_data.username, password=form_data.password)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(subject=account.id)
    refresh_token = create_refresh_token()

    refresh_token_db = crud.get_refresh_token(session=session, token=refresh_token)
    if not refresh_token_db:
        crud.store_refresh_token(
            session=session, 
            token=refresh_token, 
            account_id=account.id, 
            expire_at=datetime.now(tz=timezone.utc) + timedelta(seconds=settings.REFRESH_EXPIRE))

    return Tokens(access_token=access_token, refresh_token=refresh_token)


@router.post("/token/refresh", response_model=AccessToken)
def refresh_token(session: SessionDependency, refresh_token_create: RefreshTokenCreate) -> AccessToken:
    db_refresh_token = crud.get_refresh_token(session=session, token=refresh_token_create.refresh_token)
    
    if not db_refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if db_refresh_token.account_id != refresh_token_create.account_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if db_refresh_token.expired_at.replace(tzinfo=timezone.utc) < datetime.now(tz=timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(subject=db_refresh_token.account_id)
    return AccessToken(access_token=access_token)


@router.post("/signup", response_model=AccountPublic)
def signup(session: SessionDependency, account_create: AccountCreate) -> AccountPublic:
    
    account = crud.get_account_by_email(session=session, email=account_create.email)
    if account:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists",
        )

    account = crud.get_account_by_username(session=session, username=account_create.username)
    if account:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists",
        )
    
    account = crud.create_account(session=session, account_create=account_create)
    return account
