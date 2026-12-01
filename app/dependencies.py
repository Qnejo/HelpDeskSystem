from fastapi import Depends, Request, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User


def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get('user_id')
    if not user_id:
        return None
    return db.get(User, user_id)


def require_active_user(user: User = Depends(get_current_user)):
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Forbidden")
    return user


def require_authorization(user: User | None = Depends(require_active_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user


def require_admin(user: User | None = Depends(require_authorization)):
    if user.role.value != "ADMIN":
        raise HTTPException(status_code=403, detail="Forbidden")
    return user
