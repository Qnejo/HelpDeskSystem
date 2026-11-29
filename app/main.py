from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from starlette.staticfiles import StaticFiles

from app.config import settings
from app.db import engine, Base
from app.routers import auth, dashboard, root, users

Base.metadata.create_all(bind=engine)

app = FastAPI(title="HelpDesk")
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie=settings.SESSION_COOKIE_NAME,
    max_age=int(settings.SESSION_COOKIE_AGE),
    https_only=False,
    same_site="lax",
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")


# Обработчик исключений с кодом 401 unauthorized
@app.exception_handler(401)
async def auth_redirect(request: Request, exc):
    return RedirectResponse("/login", status_code=303)


app.include_router(root.router)
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(users.router)
