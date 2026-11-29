from fastapi import FastAPI
from starlette.staticfiles import StaticFiles

from app.db import engine, Base
from app.routers import auth, dashboard

Base.metadata.create_all(bind=engine)

app = FastAPI(title="HelpDesk")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(dashboard.router)
