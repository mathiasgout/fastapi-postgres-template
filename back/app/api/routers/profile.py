from app.models import ProfilePublic, ProfileUpdateMe
from app.api.dependencies import get_current_profile, SessionDependency, require_auth
from app import crud

from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(
    prefix="/profile",
    tags=["profile"],
    responses={404: {"detail": "Not found"}},
)


@router.get("/me", response_model=ProfilePublic)
def get_profile_me(current_profile: ProfilePublic = Depends(get_current_profile)) -> ProfilePublic:
    return current_profile


@router.patch("/me", response_model=ProfilePublic)
def update_profile_me(
    session: SessionDependency, 
    profile_in: ProfileUpdateMe, 
    current_profile: ProfilePublic = Depends(get_current_profile)
) -> ProfilePublic:
    profile_data = profile_in.model_dump(exclude_unset=True)
    current_profile = crud.update_profile(session=session, profile=current_profile, profile_data=profile_data)
    return current_profile


@router.get("/{username}", response_model=ProfilePublic)
def get_profile_by_username(
    session: SessionDependency, 
    username: str, 
    _authenticated = Depends(require_auth) # To allow only authenticated users
) -> ProfilePublic:
    profile = crud.get_profile_by_username(session=session, username=username)
    if profile is None:
        raise HTTPException(status_code=404, detail="User profile not found")
    return profile
