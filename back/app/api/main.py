from .routers import account
from .routers import login
from .routers import profile
from .routers import messages
from .routers import utils

from fastapi import APIRouter


api_router = APIRouter()


api_router.include_router(utils.router)
api_router.include_router(login.router)
api_router.include_router(account.router)
api_router.include_router(profile.router)
api_router.include_router(messages.router)
