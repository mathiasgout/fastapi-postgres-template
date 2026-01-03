from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(
    prefix="/utils",
    tags=["utils"],
    responses={404: {"detail": "Not found"}},
)


@router.get("/healthcheck")
def healthcheck():
    return {"status": "ok"}
