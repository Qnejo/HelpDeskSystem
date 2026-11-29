from fastapi import APIRouter, Request

from app.core.templates import templates

router = APIRouter()


@router.get("/dashboard")
async def dashboard(request: Request):
    return templates.TemplateResponse(request, "dashboard/index.html", {"active_page": "dashboard"})
