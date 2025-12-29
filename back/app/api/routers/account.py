from app.models import AccountPublic, AccountUpdateMe, AccountUpdatePassword
from app.api.dependencies import get_current_active_account
from app.api.dependencies import SessionDependency
from app.core import security
from app import crud

from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(
    prefix="/account",
    tags=["account"],
    responses={404: {"detail": "Not found"}},
)


@router.get("", response_model=AccountPublic)
def get_account(current_account: AccountPublic = Depends(get_current_active_account)) -> AccountPublic:
    return current_account


@router.patch("", response_model=AccountPublic)
def update_account(
    session: SessionDependency,
    account_in: AccountUpdateMe,
    current_account: AccountPublic = Depends(get_current_active_account), 
) -> AccountPublic:
    
    if account_in.email:
        existing_account = crud.get_account_by_email(session=session, email=account_in.email)
        if existing_account and existing_account.id != current_account.id:
            raise HTTPException(status_code=409, detail="Account with this email already exists")
        
    account_data = account_in.model_dump(exclude_unset=True)
    current_account = crud.update_account(session=session, account=current_account, account_data=account_data)
    return current_account


@router.post("/reset-password", response_model=dict)
def reset_password(
    session: SessionDependency, 
    reset_data: AccountUpdatePassword,
    current_account: AccountPublic = Depends(get_current_active_account)
) -> dict:
    account = crud.get_account_by_id(session=session, id=current_account.id)
    if not security.verify_password(plain_password=reset_data.old_password, hashed_password=account.hashed_password):
        raise HTTPException(status_code=400, detail="Old password is incorrect")

    crud.update_account(
        session=session, 
        account=account, 
        account_data={"hashed_password": security.get_password_hash(reset_data.new_password)}
    )
    crud.revoke_all_account_tokens(session=session, account_id=current_account.id)
    return {"detail": "Password updated successfully"}
