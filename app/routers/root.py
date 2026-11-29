from fastapi import APIRouter, Depends
from fastapi.responses import RedirectResponse

from app.dependencies import get_current_user
from app.models import User

router = APIRouter()


@router.get("/")
def root(authed_user: User | None = Depends(get_current_user)):
    if authed_user:
        return RedirectResponse("/dashboard", status_code=303)
    return RedirectResponse("/login", status_code=303)
