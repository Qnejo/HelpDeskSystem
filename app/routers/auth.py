from fastapi import APIRouter, Request

from app.core.templates import templates

router = APIRouter()


@router.get("/login")
async def login(request: Request):
    return templates.TemplateResponse(request, "auth/login.html")
