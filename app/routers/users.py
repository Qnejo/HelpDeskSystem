from fastapi import APIRouter, Request, Depends
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.flash import redirect_with_flash
from app.core.forms import FormView, parse_form, render_form_error, form_errors
from app.core.security import hash_password
from app.core.templates import templates, render
from app.db import get_db
from app.dependencies import require_authorization, require_admin
from app.models import User
from app.schemas import UserForm

router = APIRouter()


@router.get("/users")
async def users_list(request: Request, authed_user: User = Depends(require_authorization),
                     db: Session = Depends(get_db)):
    all_users = db.query(User).all()
    return render(request, "users/index.html", authed_user,
                  {"all_users": all_users, "active_page": "users"})


@router.get("/users/new")
async def create_user_page(request: Request, authed_user: User = Depends(require_admin)):
    return render(request, "users/new.html", authed_user, {"active_page": "users", "form": FormView({})})


@router.post("/users/new")
async def create_user(request: Request, authed_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    form_dict = await parse_form(request, checkboxes=("is_active",))

    try:
        data = UserForm(**form_dict)
    except ValidationError as e:
        return render_form_error(
            request, templates, "users/new.html", authed_user, form_dict, form_errors(e), active_page="users")

    if db.query(User).filter(User.email == data.email).first():
        return render_form_error(
            request, templates, "users/new.html", authed_user,
            form_dict, {"email": "Этот email уже занят"}, active_page="users",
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

    return redirect_with_flash(request, "/users",
                               f"Пользователь {data.first_name} {data.last_name} ({data.email}) успешно создан.")
