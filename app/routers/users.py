from fastapi import APIRouter, Request, Depends
from pydantic import ValidationError
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.flash import redirect_with_flash
from app.core.forms import FormView, parse_form, render_form_error, form_errors
from app.core.security import hash_password
from app.core.templates import templates, render
from app.db import get_db
from app.dependencies import require_authorization, require_admin
from app.models import User
from app.schemas.user import UserCreate, UserUpdate, PasswordChange

router = APIRouter()


@router.get("/users")
async def users_list(request: Request, authed_user: User = Depends(require_authorization),
                     db: Session = Depends(get_db)):
    all_users = db.query(User).order_by(User.id).all()
    return render(request, "users/index.html", authed_user,
                  {"all_users": all_users, "active_page": "users"})


@router.get("/users/new")
async def create_user_page(request: Request, authed_user: User = Depends(require_admin)):
    return render(request, "users/edit.html",
                  authed_user, {"active_page": "users", "user": {}})


@router.get("/users/{user_id:int}/edit")
async def edit_user_page(
        request: Request, user_id: int, authed_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    edit_user = db.query(User).filter(User.id == user_id).first()
    return render(request, "users/edit.html",
                  authed_user, {"active_page": "users", "user": edit_user})


@router.get("/users/{user_id:int}/detail")
async def user_detail_page(request: Request, user_id: int, authed_user: User = Depends(require_authorization),
                           db: Session = Depends(get_db)):
    current_user = db.query(User).filter(User.id == user_id).first()
    return render(request, "users/detail.html", authed_user,
                  {"active_page": "users", "user": current_user, "user_id": user_id})


@router.post("/users/new")
async def create_user(request: Request, authed_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    form_dict = await parse_form(request, checkboxes=("is_active",))

    try:
        data = UserCreate(**form_dict)
    except ValidationError as e:
        return render_form_error(
            request, templates, "users/edit.html", authed_user, form_dict, form_errors(e), active_page="users",
            user=form_dict)

    if db.query(User).filter(func.lower(User.email) == data.email.lower()).first():
        return render_form_error(
            request, templates, "users/edit.html", authed_user,
            form_dict, {"email": "Этот email уже занят"}, active_page="users", user=FormView({}))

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
                               f"Пользователь {data.first_name} {data.last_name} ({data.email}) успешно добавлен.")


@router.post("/users/{user_id:int}/edit")
async def edit_user(request: Request, user_id: int, authed_user: User = Depends(require_admin),
                    db: Session = Depends(get_db)):
    form_dict = await parse_form(request, checkboxes=("is_active",))

    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        return redirect_with_flash(request, "/users", "Пользователь не найден", "danger")

    if db_user.role and db_user.role.value == "ADMIN":
        form_dict["role"] = db_user.role.value
        form_dict["is_active"] = db_user.is_active

    try:
        data = UserUpdate(**form_dict)
    except ValidationError as e:
        return render_form_error(
            request, templates, "users/edit.html", authed_user, form_dict, form_errors(e), active_page="users",
            user=db_user)

    existing_user = db.query(User).filter(
        User.email == data.email,
        User.id != user_id
    ).first()

    if existing_user:
        return render_form_error(
            request=request,
            templates=templates,
            template="users/edit.html",
            authed_user=authed_user,
            form_dict=form_dict,
            errors={"email": f"Почта {existing_user.email} уже занята"},
            active_page="users",
            user=db_user,
        )

    print(data.is_active)
    print(db_user.is_active)

    db_user.first_name = data.first_name
    db_user.last_name = data.last_name
    db_user.email = data.email
    db_user.role = data.role
    db_user.is_active = data.is_active

    print(db_user.is_active)

    db.commit()
    db.refresh(db_user)

    return redirect_with_flash(request, f"/users/{user_id}/detail",
                               f"Пользователь {data.first_name} {data.last_name} ({data.email}) успешно обновлен.")


@router.post("/users/{user_id:int}/delete")
async def _delete_user(request: Request, user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()

    if db_user is None:
        return redirect_with_flash(
            request, "/users", "Пользователь не найден"
        )

    db.delete(db_user)
    db.commit()

    return redirect_with_flash(
        request, "/users", "Пользователь успешно удалён"
    )


@router.get("/users/{user_id:int}/change-available")
async def change_available_user(request: Request, user_id: int, authed_user: User = Depends(require_admin),
                                db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if user.is_active:
        user.is_active = False
    else:
        user.is_active = True
    db.commit()
    db.refresh(user)
    return redirect_with_flash(request, f"/users/{user_id}/detail", f"Статус пользователя успешно обновлен.")


@router.post("/users/{user_id:int}/change-password")
async def change_password(request: Request, user_id: int, authed_user: User = Depends(require_admin),
                          db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        return redirect_with_flash(request, "/users", "Пользователь не найден", "danger")

    form_dict = await parse_form(request)

    try:
        data = PasswordChange(**form_dict)
    except ValidationError as e:
        return render_form_error(
            request=request,
            templates=templates,
            template="users/detail.html",
            authed_user=authed_user,
            form_dict=form_dict,
            errors=form_errors(e),
            active_page="users",
            user=db_user,
            open_password_modal=True,
        )

    db_user.password_hash = hash_password(data.new_password)
    db.commit()

    return redirect_with_flash(request, f"/users/{user_id}/detail", "Пароль изменён")
