from fastapi import FastAPI

from app.db import engine, Base
from app.routers import auth

Base.metadata.create_all(bind=engine)

app = FastAPI(title="HelpDesk")

app.include_router(auth.router)
