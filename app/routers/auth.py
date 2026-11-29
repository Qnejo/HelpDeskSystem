from fastapi import APIRouter, Request, Form, Depends
from pydantic import ValidationError
from sqlalchemy.orm import Session
from starlette.responses import RedirectResponse

from app.core.security import verify_password
from app.core.templates import templates
from app.db import get_db
from app.models import User
from app.schemas import UserLogin

router = APIRouter()


@router.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse(request, "auth/login.html")


@router.post("/login")
def login_submit(
        request: Request,
        email: str | None = Form(None),
        password: str | None = Form(None),
        db: Session = Depends(get_db)
):
    print("LOGIN_SUBMIT CALLED", email)
    try:
        data = UserLogin(email=email, password=password)
    except ValidationError:
        return templates.TemplateResponse(
            request, "auth/login.html", {"error": "Incorrect email or password [1]"}, status_code=400)

    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(data.password, user.password_hash):
        return templates.TemplateResponse(
            request, "auth/login.html", {"error": "Incorrect email or password [2]"}, status_code=400)

    if not user.is_active:
        return templates.TemplateResponse(
            request, "auth/login.html", {"error": "User is blocked"}, status_code=403)

    request.session["user_id"] = user.id
    return RedirectResponse("/", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)
