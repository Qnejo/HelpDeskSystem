from fastapi import APIRouter, Request, Depends
from pydantic import ValidationError
from sqlalchemy.orm import Session
from starlette.responses import RedirectResponse

from app.core.security import hash_password
from app.core.templates import templates
from app.db import get_db
from app.dependencies import require_authorization, require_admin
from app.models import User
from app.schemas import UserForm

router = APIRouter()


@router.get("/users")
async def users_list(request: Request, authed_user: User = Depends(require_authorization),
                     db: Session = Depends(get_db)):
    all_users = db.query(User).all()
    return templates.TemplateResponse(
        request, "users/index.html",
        {"authed_user": authed_user, "all_users": all_users, "active_page": "users"})


@router.get("/users/new")
async def create_user(request: Request, authed_user: User = Depends(require_admin)):
    return templates.TemplateResponse(
        request, "users/new.html",
        {"authed_user": authed_user, "active_page": "users"}
    )


@router.post("/users/new")
async def create_user(request: Request, authed_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    form = await request.form()

    try:
        data = UserForm(**form)
    except ValidationError as e:
        return templates.TemplateResponse(
            request, "users/new.html",
            {"authed_user": authed_user, "form": form,
             "active_page": "users", "errors": "error"}, status_code=400
        )

    if db.query(User).filter(User.email == data.email).first():
        return templates.TemplateResponse(
            request, "users/new.html",
            {"authed_user": authed_user, "form": form,
             "active_page": "users", "errors": {"email": "This email is already in use"}}, status_code=400
        )

    db_user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=data.role,
        is_active=data.is_active
    )
    db.add(db_user)
    db.commit()

    return RedirectResponse(url="/users", status_code=303)
